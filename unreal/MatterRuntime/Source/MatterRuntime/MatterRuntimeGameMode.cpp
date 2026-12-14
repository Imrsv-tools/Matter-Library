#include "MatterRuntimeGameMode.h"

#include "Components/DirectionalLightComponent.h"
#include "Components/SceneCaptureComponent2D.h"
#include "Components/SkyLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "DeviceProfiles/DeviceProfile.h"
#include "DeviceProfiles/DeviceProfileManager.h"
#include "Dom/JsonObject.h"
#include "Engine/DirectionalLight.h"
#include "Engine/SceneCapture2D.h"
#include "Engine/SkyLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/Texture2D.h"
#include "Engine/Texture2DArray.h"
#include "Engine/TextureLODSettings.h"
#include "Engine/TextureRenderTarget2D.h"
#include "GroomAsset.h"
#include "GroomComponent.h"
#include "HairAttributes.h"
#include "HairDescription.h"
#include "HAL/FileManager.h"
#include "ImageCore.h"
#include "ImageUtils.h"
#include "Kismet/KismetRenderingLibrary.h"
#include "Math/Float16Color.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "MaterialShared.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"
#include "MeshDescription.h"
#include "RenderingThread.h"
#include "RHIGlobals.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "ShaderCompiler.h"
#include "StaticMeshAttributes.h"
#include "TextureResource.h"

DEFINE_LOG_CATEGORY_STATIC(LogMatter, Log, All);

namespace
{
	FVector Vec(const TSharedPtr<FJsonObject>& Obj, const FString& Key, const FVector& Default = FVector::ZeroVector)
	{
		const TArray<TSharedPtr<FJsonValue>>* A = nullptr;
		if (!Obj->TryGetArrayField(Key, A) || A->Num() < 3)
		{
			return Default;
		}
		return FVector((*A)[0]->AsNumber(), (*A)[1]->AsNumber(), (*A)[2]->AsNumber());
	}

	FLinearColor Colour(const TArray<TSharedPtr<FJsonValue>>& A)
	{
		const double R = A.Num() > 0 ? A[0]->AsNumber() : 0.0;
		const double G = A.Num() > 1 ? A[1]->AsNumber() : R;
		const double B = A.Num() > 2 ? A[2]->AsNumber() : R;
		const double W = A.Num() > 3 ? A[3]->AsNumber() : 1.0;
		return FLinearColor(R, G, B, W);
	}

	float SrgbToLinear(float V)
	{
		return V <= 0.04045f ? V / 12.92f : FMath::Pow((V + 0.055f) / 1.055f, 2.4f);
	}

	// A picture file as linear float: the stored values as they are (an 8-bit file loads tagged
	// sRGB), and a colour picture's sRGB encoding decoded here, on the CPU
	bool LoadLinear(const FString& File, bool bSRGB, FImage& Lin)
	{
		FImage Raw;
		if (!FImageUtils::LoadImage(*File, Raw))
		{
			return false;
		}
		if (ERawImageFormat::GetFormatNeedsGammaSpace(Raw.Format))
		{
			Raw.GammaSpace = EGammaSpace::Linear;
		}
		Raw.CopyTo(Lin, ERawImageFormat::RGBA32F, EGammaSpace::Linear);
		if (bSRGB)
		{
			for (FLinearColor& P : Lin.AsRGBA32F())
			{
				P.R = SrgbToLinear(P.R);
				P.G = SrgbToLinear(P.G);
				P.B = SrgbToLinear(P.B);
			}
		}
		return true;
	}

	// The mip chain as half floats: 2x2 box averages IN LINEAR (a 1 cm grain at a distance must
	// average, not alias), down to 1x1; an odd edge repeats its last texel.
	TArray<TArray<FFloat16Color>> MipChain(const FImage& Lin)
	{
		int32 W = Lin.SizeX, H = Lin.SizeY;
		TArray<FLinearColor> Level(Lin.AsRGBA32F().GetData(), W * H);
		TArray<TArray<FFloat16Color>> Chain;
		for (;;)
		{
			TArray<FFloat16Color>& Out = Chain.AddDefaulted_GetRef();
			Out.SetNumUninitialized(W * H);
			for (int32 k = 0; k < W * H; ++k)
			{
				Out[k] = FFloat16Color(Level[k]);
			}
			if (W == 1 && H == 1)
			{
				return Chain;
			}
			const int32 NW = FMath::Max(1, W / 2), NH = FMath::Max(1, H / 2);
			TArray<FLinearColor> Next;
			Next.SetNumUninitialized(NW * NH);
			for (int32 y = 0; y < NH; ++y)
			{
				const int32 Y0 = FMath::Min(2 * y, H - 1), Y1 = FMath::Min(2 * y + 1, H - 1);
				for (int32 x = 0; x < NW; ++x)
				{
					const int32 X0 = FMath::Min(2 * x, W - 1), X1 = FMath::Min(2 * x + 1, W - 1);
					Next[y * NW + x] = (Level[Y0 * W + X0] + Level[Y0 * W + X1] + Level[Y1 * W + X0] + Level[Y1 * W + X1]) * 0.25f;
				}
			}
			Level = MoveTemp(Next);
			W = NW;
			H = NH;
		}
	}

	// One mip of a transient texture: its bulk data replaced by Bytes
	void FillMip(FTexture2DMipMap& Mip, const void* Bytes, int64 Size)
	{
		Mip.BulkData.Lock(LOCK_READ_WRITE);
		FMemory::Memcpy(Mip.BulkData.Realloc(Size), Bytes, Size);
		Mip.BulkData.Unlock();
	}
}

void AMatterRuntimeGameMode::Note(const FString& Line, bool bError)
{
	// A Shipping build compiles UE_LOG out (UR-F8), so the app keeps its own record beside its
	// pictures: <out_dir>/matter_runtime.log, appended line by line so a crash leaves it readable.
	if (bError)
	{
		UE_LOG(LogMatter, Error, TEXT("%s"), *Line);
	}
	else
	{
		UE_LOG(LogMatter, Display, TEXT("%s"), *Line);
	}
	if (!OutDir.IsEmpty())
	{
		IFileManager::Get().MakeDirectory(*OutDir, true);
		FFileHelper::SaveStringToFile((bError ? TEXT("ERROR ") : TEXT("")) + Line + TEXT("\n"),
			*(OutDir / TEXT("matter_runtime.log")), FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM,
			&IFileManager::Get(), FILEWRITE_Append);
	}
}

AMatterRuntimeGameMode::AMatterRuntimeGameMode()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = true;
	DefaultPawnClass = nullptr;
}

void AMatterRuntimeGameMode::StartPlay()
{
	Super::StartPlay();
	FString JobPath;
	if (!FParse::Value(FCommandLine::Get(), TEXT("MatterJob="), JobPath))
	{
		Note(FString::Printf(TEXT("MATTER no -MatterJob=<path>")), true);
		Finish(2);
		return;
	}
	if (!LoadJob(JobPath))
	{
		Finish(2);
	}
	else if (Job->HasField(TEXT("probe")))
	{
		Finish(RunProbe() ? 0 : 1);
	}
	else if (!BuildWorld() || !ApplySetting(0))
	{
		Finish(2);
	}
}

bool AMatterRuntimeGameMode::LoadJob(const FString& Path)
{
	FString Text;
	if (!FFileHelper::LoadFileToString(Text, *Path))
	{
		Note(FString::Printf(TEXT("MATTER cannot read job %s"), *Path), true);
		return false;
	}
	const TSharedRef<TJsonReader<>> Reader = TJsonReaderFactory<>::Create(Text);
	if (!FJsonSerializer::Deserialize(Reader, Job) || !Job.IsValid())
	{
		Note(FString::Printf(TEXT("MATTER job is not JSON: %s"), *Path), true);
		return false;
	}
	OutDir = Job->GetStringField(TEXT("out_dir"));
	Job->TryGetNumberField(TEXT("format"), Format);
	if (Format < OldestJobFormat || Format > JobFormat)
	{
		// a pinned package older or newer than the driver: say so rather than misread the buffers
		Note(FString::Printf(TEXT("MATTER job format %d, this runtime reads formats %d to %d (rebuild or re-pin it)"),
			Format, OldestJobFormat, JobFormat), true);
		return false;
	}
	if (Format < 8 && Job->HasField(TEXT("probe")))
	{
		Note(TEXT("MATTER a \"probe\" job must be format 8"), true);
		return false;
	}
	if (Format < 4 && Job->HasField(TEXT("look")))
	{
		Note(TEXT("MATTER a job with a \"look\" must be format 4"), true);
		return false;
	}
	if (Format < 6)
	{
		for (const TSharedPtr<FJsonValue>& S : Job->GetArrayField(TEXT("settings")))
		{
			if (S->AsObject()->HasField(TEXT("fade")))
			{
				Note(TEXT("MATTER a setting with a \"fade\" must be in a format-6 job"), true);
				return false;
			}
		}
	}
	Job->TryGetNumberField(TEXT("temporal_frames"), TemporalFrames);
	if (TemporalFrames != 0 && (Format < 7 || TemporalFrames < 1))
	{
		Note(TEXT("MATTER \"temporal_frames\" must be 1 or more, in a format-7 job"), true);
		return false;
	}
	Width = Job->GetIntegerField(TEXT("width"));
	Job->TryGetNumberField(TEXT("settle_frames"), SettleFrames);
	Note(FString::Printf(TEXT("MATTER job=%s width=%d out=%s"), *Path, Width, *OutDir), false);
	return true;
}

bool AMatterRuntimeGameMode::BuildWorld()
{
	UWorld* World = GetWorld();

	for (const TSharedPtr<FJsonValue>& M : Job->GetArrayField(TEXT("meshes")))
	{
		if (!LoadMesh(M->AsObject()))
		{
			return false;
		}
	}

	// The sun: a directional light along the job's direction (the way the light travels),
	// its intensity the rig's irradiance times the driver's calibration; never a shadow.
	const TSharedPtr<FJsonObject> Sun = Job->GetObjectField(TEXT("sun"));
	const FVector SunDir = Vec(Sun, TEXT("direction"), FVector(0, 0, -1)).GetSafeNormal();
	ADirectionalLight* SunActor = World->SpawnActor<ADirectionalLight>(FVector::ZeroVector, FRotationMatrix::MakeFromX(SunDir).Rotator());
	SunComp = Cast<UDirectionalLightComponent>(SunActor->GetLightComponent());
	SunComp->SetMobility(EComponentMobility::Movable);
	// The spawn rotation did not reach the light (it rendered straight down, the calibration's
	// first run, 6.1): set it again once the component can move, and log what it points at.
	SunComp->SetWorldRotation(FRotationMatrix::MakeFromX(SunDir).Rotator());
	Note(FString::Printf(TEXT("MATTER sun direction job=%s light=%s"), *SunDir.ToString(), *SunComp->GetDirection().ToString()), false);
	SunIntensity = Sun->GetNumberField(TEXT("intensity"));
	SunComp->SetIntensity(SunIntensity);
	SunComp->SetLightColor(FLinearColor::White);
	SunComp->SetCastShadows(false);
	SunComp->SetLightSourceAngle(Sun->GetNumberField(TEXT("angle")));

	// The dome: an unlit sphere of constant radiance far outside the set (the visible
	// background), and a sky light that captures it. Nothing nearer than the threshold is
	// captured, so the subjects never light themselves.
	const TSharedPtr<FJsonObject> Sky = Job->GetObjectField(TEXT("sky"));
	UMaterialInterface* SkyMaster = LoadMaster(TEXT("Sky"));
	UStaticMesh* Sphere = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	if (!SkyMaster || !Sphere)
	{
		Note(FString::Printf(TEXT("MATTER sky master=%d sphere=%d"), SkyMaster != nullptr, Sphere != nullptr), true);
		return false;
	}
	AStaticMeshActor* SkyActor = World->SpawnActor<AStaticMeshActor>(FVector::ZeroVector, FRotator::ZeroRotator);
	SkySphere = SkyActor->GetStaticMeshComponent();
	SkySphere->SetMobility(EComponentMobility::Movable);
	SkySphere->SetStaticMesh(Sphere);
	SkySphere->SetWorldScale3D(FVector(1000.0));      // the basic sphere's radius is 50 cm: 500 m
	SkySphere->SetCastShadow(false);
	UMaterialInstanceDynamic* SkyMid = UMaterialInstanceDynamic::Create(SkyMaster, this);
	const TArray<TSharedPtr<FJsonValue>>* Radiance = nullptr;
	if (Sky->TryGetArrayField(TEXT("radiance"), Radiance))
	{
		SkyMid->SetVectorParameterValue(TEXT("radiance"), Colour(*Radiance));
	}
	SkySphere->SetMaterial(0, SkyMid);
	Mids.Add(SkyMid);

	ASkyLight* SkyActorLight = World->SpawnActor<ASkyLight>(FVector::ZeroVector, FRotator::ZeroRotator);
	SkyComp = SkyActorLight->GetLightComponent();
	SkyComp->SetMobility(EComponentMobility::Movable);
	SkyComp->SourceType = ESkyLightSourceType::SLS_CapturedScene;
	SkyComp->SkyDistanceThreshold = 10000.f;          // 100 m: the set is inside, the sphere outside
	SkyComp->bLowerHemisphereIsBlack = false;
	SkyComp->SetCastShadows(false);
	SkyIntensity = Sky->GetNumberField(TEXT("intensity"));
	SkyComp->SetIntensity(SkyIntensity);

	// The capture: linear scene colour into a float target, exposure fixed, every effect that
	// would add light the rig's other tools do not have turned off.
	MakeTarget();

	ASceneCapture2D* Cam = World->SpawnActor<ASceneCapture2D>(FVector::ZeroVector, FRotator::ZeroRotator);
	CaptureComp = Cam->GetCaptureComponent2D();
	CaptureComp->SetMobility(EComponentMobility::Movable);
	CaptureComp->TextureTarget = Target;
	CaptureComp->CaptureSource = ESceneCaptureSource::SCS_SceneColorHDR;
	CaptureComp->bCaptureEveryFrame = false;
	CaptureComp->bCaptureOnMovement = false;
	// No persistent view state: each capture starts at the same frame index, so the renderer's
	// per-frame dither is the same in every picture and identical values give identical pixels
	// (6.3 run 3: persisted, the frame index advanced per capture and a no-op slider "moved"
	// Unreal by ~0.25 dE, zero-mean noise, while Storm moved 0.00).
	CaptureComp->bAlwaysPersistRenderingState = false;
	FPostProcessSettings& PP = CaptureComp->PostProcessSettings;
	PP.bOverride_AutoExposureMethod = true;
	PP.AutoExposureMethod = EAutoExposureMethod::AEM_Manual;
	PP.bOverride_AutoExposureBias = true;
	PP.AutoExposureBias = 0.f;
	PP.bOverride_AutoExposureApplyPhysicalCameraExposure = true;
	PP.AutoExposureApplyPhysicalCameraExposure = false;
	PP.bOverride_AmbientOcclusionIntensity = true;
	PP.AmbientOcclusionIntensity = 0.f;
	CaptureComp->PostProcessBlendWeight = 1.f;
	FEngineShowFlags& SF = CaptureComp->ShowFlags;
	SF.SetAmbientOcclusion(false);
	SF.SetScreenSpaceAO(false);
	SF.SetDistanceFieldAO(false);
	SF.SetScreenSpaceReflections(false);
	SF.SetLumenReflections(false);
	SF.SetLumenGlobalIllumination(false);
	SF.SetContactShadows(false);
	SF.SetDynamicShadows(false);
	SF.SetFog(false);
	SF.SetVolumetricFog(false);
	SF.SetAtmosphere(false);
	SF.SetBloom(false);
	SF.SetMotionBlur(false);
	SF.SetEyeAdaptation(false);
	SF.SetTemporalAA(false);
	SF.SetAntiAliasing(false);    // the driver supersamples instead
	if (TemporalFrames > 0)
	{
		// Phase29 29.3: a desktop's TSR, on a still view. The view runs TSR (its jitter sequence is
		// longer than 1, the tell the masters read) with a persistent state, so every capture is a new
		// frame: a new frame index and jitter. A raw scene-colour capture cannot: the engine turns its
		// post-processing off, and with it any anti-aliasing (SceneCaptureRendering.cpp, CaptureSceneColor),
		// so this captures the post-processed colour, TSR's own output; CaptureView keeps the last of
		// TemporalFrames frames. Every other job keeps the fixed, unjittered scene-colour view above.
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.AntiAliasingMethod")))
		{
			V->Set(4, ECVF_SetByCode);    // AAM_TSR
		}
		CaptureComp->CaptureSource = ESceneCaptureSource::SCS_FinalColorHDR;
		CaptureComp->bAlwaysPersistRenderingState = true;
		SF.SetTemporalAA(true);
		SF.SetAntiAliasing(true);
		Note(FString::Printf(TEXT("MATTER temporal frames=%d (TSR view, persistent state)"), TemporalFrames), false);
	}

	const TSharedPtr<FJsonObject>* Look = nullptr;
	if (Job->TryGetObjectField(TEXT("look"), Look))
	{
		BuildLook(*Look);
	}
	return true;
}

void AMatterRuntimeGameMode::MakeTarget()
{
	Target = NewObject<UTextureRenderTarget2D>(this);
	Target->ClearColor = FLinearColor::Black;
	Target->InitCustomFormat(Width, Width, PF_A32B32G32R32F, true);
	Target->UpdateResourceImmediate(true);
}

bool AMatterRuntimeGameMode::RunProbe()
{
	// #431: the probe's material drawn flat into the target, once per output in "outputs" (its
	// scalar probe_output set to the output's index), each written as <out_dir>/<output>.pfm
	const TSharedPtr<FJsonObject> Probe = Job->GetObjectField(TEXT("probe"));
	UMaterialInstanceDynamic* Mid = BuildMaterial(Probe->GetObjectField(TEXT("material")), false);
	if (!Mid)
	{
		Note(TEXT("MATTER the probe's material did not build"), true);
		return false;
	}
	MakeTarget();
	const TArray<TSharedPtr<FJsonValue>>& Outputs = Probe->GetArrayField(TEXT("outputs"));
	for (int32 k = 0; k < Outputs.Num(); ++k)
	{
		Mid->SetScalarParameterValue(TEXT("probe_output"), float(k));
		UKismetRenderingLibrary::DrawMaterialToRenderTarget(this, Target, Mid);
		FlushRenderingCommands();
		const FString OutPath = OutDir / (Outputs[k]->AsString() + TEXT(".pfm"));
		TArray<FLinearColor> Px;
		if (!ReadTarget(Px, OutPath) || !WritePfm(Px, OutPath))
		{
			return false;
		}
	}
	return true;
}

void AMatterRuntimeGameMode::BuildLook(const TSharedPtr<FJsonObject>& Look)
{
	// The look view (Phase22 RD-P22-11): a shadowed key, a fill and a rim, a dimmed dome, and the
	// shadows, contact shadows and screen-space AO the matched view turns off. Studio also runs
	// Lumen; this runtime cannot (its meshes are built at run time with no distance fields), so
	// the dome and the fill stand in for bounce light.
	auto Aim = [](UDirectionalLightComponent* C, const TSharedPtr<FJsonObject>& L, float& Intensity)
	{
		const FVector Dir = Vec(L, TEXT("direction"), FVector(0, 0, -1)).GetSafeNormal();
		C->SetWorldRotation(FRotationMatrix::MakeFromX(Dir).Rotator());
		Intensity = L->GetNumberField(TEXT("intensity"));
		C->SetIntensity(Intensity);
		C->SetLightColor(FLinearColor::White);
		double Angle = 0.53;
		L->TryGetNumberField(TEXT("angle"), Angle);
		C->SetLightSourceAngle(Angle);
	};
	auto Spawn = [this, &Aim](const TSharedPtr<FJsonObject>& L, float& Intensity) -> UDirectionalLightComponent*
	{
		ADirectionalLight* A = GetWorld()->SpawnActor<ADirectionalLight>(FVector::ZeroVector, FRotator::ZeroRotator);
		UDirectionalLightComponent* C = Cast<UDirectionalLightComponent>(A->GetLightComponent());
		C->SetMobility(EComponentMobility::Movable);
		C->SetCastShadows(false);
		Aim(C, L, Intensity);
		return C;
	};

	// the key is the sun, re-aimed, and the one light that casts shadows
	const TSharedPtr<FJsonObject> Key = Look->GetObjectField(TEXT("key"));
	Aim(SunComp, Key, SunIntensity);
	SunComp->SetCastShadows(true);
	double Contact = 0.0;
	Key->TryGetNumberField(TEXT("contact_shadow"), Contact);
	SunComp->ContactShadowLength = Contact;
	SunComp->MarkRenderStateDirty();
	const TSharedPtr<FJsonObject>* L = nullptr;
	if (Look->TryGetObjectField(TEXT("fill"), L))
	{
		FillComp = Spawn(*L, FillIntensity);
	}
	if (Look->TryGetObjectField(TEXT("rim"), L))
	{
		RimComp = Spawn(*L, RimIntensity);
	}
	double Sky = SkyIntensity;
	if (Look->TryGetNumberField(TEXT("sky_intensity"), Sky))
	{
		SkyIntensity = Sky;
		SkyComp->SetIntensity(SkyIntensity);
	}
	for (const auto& Pair : Meshes)
	{
		Pair.Value->SetCastShadow(true);
	}
	bool bVirtual = false;
	if (Look->TryGetBoolField(TEXT("virtual_shadows"), bVirtual) && bVirtual)
	{
		// Studio's shadow method (virtual shadow maps); the matched view never casts a shadow
		if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Shadow.Virtual.Enable")))
		{
			V->Set(1, ECVF_SetByCode);
		}
	}
	FEngineShowFlags& SF = CaptureComp->ShowFlags;
	SF.SetDynamicShadows(true);
	SF.SetContactShadows(true);
	double AO = 0.0;
	Look->TryGetNumberField(TEXT("ambient_occlusion"), AO);
	if (AO > 0.0)
	{
		SF.SetAmbientOcclusion(true);
		SF.SetScreenSpaceAO(true);
		CaptureComp->PostProcessSettings.AmbientOcclusionIntensity = AO;
	}
	Note(FString::Printf(TEXT("MATTER look key=%s %.3f fill=%.3f rim=%.3f sky=%.3f contact=%.3f ao=%.2f virtual=%d"),
		*SunComp->GetDirection().ToString(), SunIntensity, FillIntensity, RimIntensity, SkyIntensity,
		Contact, AO, int32(bVirtual)), false);
}

bool AMatterRuntimeGameMode::LoadStrands(const TSharedPtr<FJsonObject>& Spec)
{
	// Phase32. <file>: int32 vertex counts (one per curve, C), then float32 positions (3N, root to
	// tip) and float32 widths (N, the diameter), centimetres. The engine's own hair importer is editor-only and
	// writes asset files; this hands the curves over directly.
	const FString Name = Spec->GetStringField(TEXT("name"));
	if (Format < 9)
	{
		Note(FString::Printf(TEXT("MATTER %s: strands (\"curves\") must be in a format-9 job"), *Name), true);
		return false;
	}
#if WITH_EDITOR
	const FString File = Spec->GetStringField(TEXT("file"));
	const int32 C = Spec->GetIntegerField(TEXT("curves"));
	const int32 N = Spec->GetIntegerField(TEXT("verts"));
	TArray<uint8> Bytes;
	const int64 Want = int64(C) * 4 + int64(N) * 16;
	if (!FFileHelper::LoadFileToArray(Bytes, *File) || Bytes.Num() != Want)
	{
		Note(FString::Printf(TEXT("MATTER strands %s: %s is %d bytes, want %lld"), *Name, *File, Bytes.Num(), Want), true);
		return false;
	}
	const int32* Counts = reinterpret_cast<const int32*>(Bytes.GetData());
	const float* P = reinterpret_cast<const float*>(Bytes.GetData() + int64(C) * 4);
	const float* W = P + int64(N) * 3;
	int64 Sum = 0;
	for (int32 k = 0; k < C; ++k)
	{
		Sum += Counts[k];
	}
	if (Sum != N)
	{
		Note(FString::Printf(TEXT("MATTER strands %s: the curves count %lld points, the job says %d"), *Name, Sum, N), true);
		return false;
	}
	FHairDescription Hair;
	Hair.InitializeStrands(C);
	Hair.InitializeVertices(N);
	Hair.VertexAttributes().RegisterAttribute<float>(HairAttribute::Vertex::Width);
	TStrandAttributesRef<int32> Length = Hair.StrandAttributes().GetAttributesRef<int32>(HairAttribute::Strand::VertexCount);
	TVertexAttributesRef<FVector3f> Pos = Hair.VertexAttributes().GetAttributesRef<FVector3f>(HairAttribute::Vertex::Position);
	TVertexAttributesRef<float> Width3 = Hair.VertexAttributes().GetAttributesRef<float>(HairAttribute::Vertex::Width);
	for (int32 k = 0; k < C; ++k)
	{
		Length[FStrandID(k)] = Counts[k];
	}
	for (int32 k = 0; k < N; ++k)
	{
		Pos[FVertexID(k)] = FVector3f(P[3 * k], P[3 * k + 1], P[3 * k + 2]);
		Width3[FVertexID(k)] = W[k];
	}

	AActor* HairOwner = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator);
	UGroomAsset* Asset = NewObject<UGroomAsset>(HairOwner, *(Name + TEXT("_Groom")), RF_Transient);
	Asset->SetNumGroup(1);
	for (FHairLODSettings& Lod : Asset->GetHairGroupsLOD()[0].LODs)
	{
		// every hair, at every distance, held still
		Lod.GeometryType = EGroomGeometryType::Strands;
		Lod.BindingType = EGroomBindingType::Rigid;
		Lod.Simulation = EGroomOverrideType::Disable;
		Lod.CurveDecimation = 1.f;
		Lod.VertexDecimation = 1.f;
	}
	Asset->CommitHairDescription(MoveTemp(Hair), EHairDescriptionType::Source);
	if (!Asset->CacheDerivedDatas())
	{
		Note(FString::Printf(TEXT("MATTER strands %s: Unreal did not build them"), *Name), true);
		return false;
	}
	const uint32 Curves = Asset->GetHairGroupsPlatformData()[0].Strands.BulkData.GetNumCurves();
	if (Curves != uint32(C))
	{
		Note(FString::Printf(TEXT("MATTER strands %s: Unreal built %u of %d curves"), *Name, Curves, C), true);
		return false;
	}
	UGroomComponent* Groom = NewObject<UGroomComponent>(HairOwner, *Name);
	HairOwner->SetRootComponent(Groom);
	Groom->SetGroomAsset(Asset);
	Groom->RegisterComponent();
	Groom->SetMobility(EComponentMobility::Movable);
	Groom->SetCastShadow(false);
	Groom->bVisibleInReflectionCaptures = false;
	Groom->bVisibleInRealTimeSkyCaptures = false;
	Meshes.Add(Name, Groom);
	MeshMaterial.Add(Name, Spec->GetStringField(TEXT("material")));
	Note(FString::Printf(TEXT("MATTER strands %s curves=%d verts=%d material=%s"), *Name, C, N, *MeshMaterial[Name]), false);
	return true;
#else
	Note(FString::Printf(TEXT("MATTER strands %s: a packaged runtime does not draw strand hair yet; run editor mode "
		"(MATTER_UNREAL_EDITOR)"), *Name), true);
	return false;
#endif
}

bool AMatterRuntimeGameMode::PrimeStrands()
{
	// Phase32: the first capture that uses a strand material draws no hair at all, with every ready
	// check green. So a master new to the hair is drawn once into the target and thrown away, and the
	// setting settles again. True when one was.
	bool bPrimed = false;
	for (const auto& Pair : Meshes)
	{
		const UGroomComponent* Groom = Cast<UGroomComponent>(Pair.Value.Get());
		UMaterialInstanceDynamic* Mid = Groom ? Cast<UMaterialInstanceDynamic>(Groom->GetMaterial(0)) : nullptr;
		if (!Mid || PrimedStrands.Contains(Mid->Parent))
		{
			continue;
		}
		PrimedStrands.Add(Mid->Parent);
		bPrimed = true;
	}
	return bPrimed;
}

bool AMatterRuntimeGameMode::LoadMesh(const TSharedPtr<FJsonObject>& Spec)
{
	if (Spec->HasField(TEXT("curves")))
	{
		return LoadStrands(Spec);
	}
	// <file>: float32 positions (3N), normals (3N), tangents (3N), uv0 (2N), tangent signs (N),
	// then int32 indices (M). A sign of -1 flips the binormal, which Unreal builds as
	// cross(N, T) x sign: the driver chooses it so the binormal is dP/dt, the direction a
	// MaterialX (+Y up) normal map's green channel follows.
	const FString Name = Spec->GetStringField(TEXT("name"));
	const FString File = Spec->GetStringField(TEXT("file"));
	const int32 N = Spec->GetIntegerField(TEXT("verts"));
	const int32 M = Spec->GetIntegerField(TEXT("indices"));
	TArray<uint8> Bytes;
	const int64 Want = int64(N) * 12 * 4 + int64(M) * 4;
	if (!FFileHelper::LoadFileToArray(Bytes, *File) || Bytes.Num() != Want)
	{
		Note(FString::Printf(TEXT("MATTER mesh %s: %s is %d bytes, want %lld"), *Name, *File, Bytes.Num(), Want), true);
		return false;
	}
	const float* F = reinterpret_cast<const float*>(Bytes.GetData());
	const int32* I = reinterpret_cast<const int32*>(Bytes.GetData() + int64(N) * 12 * 4);

	// A static mesh built here, not a UProceduralMeshComponent: the procedural mesh keeps its UVs
	// as half floats and has no switch for it, so past 128 tiles a UV steps by 1/8 of a tile and a
	// fine grid wanders (Issue #5, the cheek at 137). The static mesh's fast build takes these
	// normals, tangents and signs as given, as the procedural mesh did, and is told to keep the
	// UVs at full precision. The tangent basis stays 8-bit, as before.
	FMeshDescription MD;
	FStaticMeshAttributes Attr(MD);
	Attr.Register();
	TVertexAttributesRef<FVector3f> Pos = Attr.GetVertexPositions();
	TVertexInstanceAttributesRef<FVector3f> Nrm = Attr.GetVertexInstanceNormals();
	TVertexInstanceAttributesRef<FVector3f> Tan = Attr.GetVertexInstanceTangents();
	TVertexInstanceAttributesRef<float> Sign = Attr.GetVertexInstanceBinormalSigns();
	TVertexInstanceAttributesRef<FVector2f> UV = Attr.GetVertexInstanceUVs();
	UV.SetNumChannels(1);
	MD.ReserveNewVertices(N);
	MD.ReserveNewVertexInstances(N);
	MD.ReserveNewTriangles(M / 3);
	for (int32 k = 0; k < N; ++k)
	{
		// one vertex and one instance per input vertex, so instance k is vertex k of the index list
		const FVertexID V = MD.CreateVertex();
		Pos[V] = FVector3f(F[3 * k], F[3 * k + 1], F[3 * k + 2]);
		const FVertexInstanceID VI = MD.CreateVertexInstance(V);
		Nrm[VI] = FVector3f(F[3 * N + 3 * k], F[3 * N + 3 * k + 1], F[3 * N + 3 * k + 2]);
		Tan[VI] = FVector3f(F[6 * N + 3 * k], F[6 * N + 3 * k + 1], F[6 * N + 3 * k + 2]);
		Sign[VI] = F[11 * N + k] < 0.f ? -1.f : 1.f;
		UV.Set(VI, 0, FVector2f(F[9 * N + 2 * k], F[9 * N + 2 * k + 1]));
	}
	const FPolygonGroupID Group = MD.CreatePolygonGroup();
	Attr.GetPolygonGroupMaterialSlotNames()[Group] = TEXT("Matter");
	int32 Skipped = 0;
	for (int32 t = 0; t + 2 < M; t += 3)
	{
		// a triangle naming one vertex twice has no area and draws nothing; a mesh description
		// cannot hold it (its edges would join a vertex to itself)
		if (I[t] == I[t + 1] || I[t + 1] == I[t + 2] || I[t] == I[t + 2])
		{
			++Skipped;
			continue;
		}
		const FVertexInstanceID Tri[3] = {FVertexInstanceID(I[t]), FVertexInstanceID(I[t + 1]), FVertexInstanceID(I[t + 2])};
		MD.CreateTriangle(Group, Tri);
	}

	AActor* MeshOwner = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator);
	UStaticMesh* Mesh = NewObject<UStaticMesh>(MeshOwner, *(Name + TEXT("_Mesh")));
	Mesh->GetStaticMaterials().Add(FStaticMaterial(nullptr, TEXT("Matter")));
	UStaticMesh::FBuildMeshDescriptionsParams Build;
	Build.bMarkPackageDirty = false;
	Build.bCommitMeshDescription = false;
	Build.bFastBuild = true;
	UStaticMesh::FBuildMeshDescriptionsLODParams Lod;
	Lod.bUseFullPrecisionUVs = true;
	Lod.bUseHighPrecisionTangentBasis = false;
	Build.PerLODOverrides.Add(Lod);
	if (!Mesh->BuildFromMeshDescriptions({&MD}, Build))
	{
		Note(FString::Printf(TEXT("MATTER mesh %s: the static mesh did not build"), *Name), true);
		return false;
	}
	UStaticMeshComponent* SMC = NewObject<UStaticMeshComponent>(MeshOwner, *Name);
	SMC->SetStaticMesh(Mesh);
	MeshOwner->SetRootComponent(SMC);
	SMC->RegisterComponent();
	SMC->SetMobility(EComponentMobility::Movable);
	SMC->SetCastShadow(false);
	SMC->bVisibleInReflectionCaptures = false;
	SMC->bVisibleInRealTimeSkyCaptures = false;
	if (Skipped > 0)
	{
		Note(FString::Printf(TEXT("MATTER mesh %s: %d triangles name a vertex twice, left out"), *Name, Skipped), false);
	}
	Meshes.Add(Name, SMC);
	MeshMaterial.Add(Name, Spec->GetStringField(TEXT("material")));
	Note(FString::Printf(TEXT("MATTER mesh %s verts=%d tris=%d material=%s"), *Name, N, M / 3, *MeshMaterial[Name]), false);
	return true;
}

UMaterialInterface* AMatterRuntimeGameMode::LoadMaster(const FString& Token)
{
	if (TObjectPtr<UMaterialInterface>* Hit = Masters.Find(Token))
	{
		return *Hit;
	}
	const FString Path = FString::Printf(TEXT("/Game/Masters/M_Matter_%s.M_Matter_%s"), *Token, *Token);
	UMaterialInterface* Master = LoadObject<UMaterialInterface>(nullptr, *Path);
	if (!Master)
	{
		Note(FString::Printf(TEXT("MATTER no master %s"), *Path), true);
		return nullptr;
	}
#if WITH_EDITOR
	// Editor-hosted: the master's shaders may still be compiling; block until they are done
	// (UR-F7). A cooked package ships them compiled.
	if (FMaterialResource* Res = Master->GetMaterialResource(GMaxRHIShaderPlatform))
	{
		Res->FinishCompilation();
	}
#endif
	Masters.Add(Token, Master);
	return Master;
}

namespace
{
	// Phase29 (RD-P29-2; MasterSet §Object fade): the solid masters draw opaque, which keeps no
	// pixel back, so a part-present object is drawn with the master's MASKED INSTANCE instead
	// (M_Matter_<Token> -> MI_Matter_<Token>_Fading: blend mode masked, clip 0.5, nothing else). The
	// other four masters dissolve in their own blend mode and need no swap.
	const TSet<FString> FadingTokens = {TEXT("Opaque"), TEXT("TwoLayer"), TEXT("Emissive"), TEXT("Subsurface"), TEXT("Skin")};
}

UMaterialInterface* AMatterRuntimeGameMode::LoadFading(const FString& Token)
{
	if (TObjectPtr<UMaterialInterface>* Hit = Fading.Find(Token))
	{
		return *Hit;
	}
	const FString Name = FString::Printf(TEXT("MI_Matter_%s_Fading"), *Token);
	const FString Path = FString::Printf(TEXT("/Game/Masters/%s.%s"), *Name, *Name);
	UMaterialInterface* Instance = LoadObject<UMaterialInterface>(nullptr, *Path);
	if (!Instance)
	{
		Note(FString::Printf(TEXT("MATTER no masked instance %s"), *Path), true);
		return nullptr;
	}
#if WITH_EDITOR
	// The instance's blend-mode override is compiled into its OWN shaders (F-POA-2): wait for them
	// as for a master's
	if (FMaterialResource* Res = Instance->GetMaterialResource(GMaxRHIShaderPlatform))
	{
		Res->FinishCompilation();
	}
#endif
	Fading.Add(Token, Instance);
	return Instance;
}

UTexture* AMatterRuntimeGameMode::LoadTexture(const TSharedPtr<FJsonObject>& Spec)
{
	// Every picture reaches its master as LINEAR FLOAT with its own mip chain (Phase06 6.3), so
	// every master sampler is LinearColor and no colour flag can mismatch the sampler type (a
	// mismatch draws Unreal's default material with every check green, platform learning).
	// {"file", "srgb"}: one picture; {"constant": [r, g, b, a]}: a 1x1 texture of that exact value;
	// #431: {"files": [...], "srgb"}: a texture array, one slice per picture; {"float32", "width",
	// "height"}: raw float32 RGBA data at full precision (the body at rest, the makeup table).
	if (Format < 8 && (Spec->HasField(TEXT("files")) || Spec->HasField(TEXT("float32"))))
	{
		Note(TEXT("MATTER a \"files\" or \"float32\" texture must be in a format-8 job"), true);
		return nullptr;
	}
	const TArray<TSharedPtr<FJsonValue>>* Files = nullptr;
	if (Spec->TryGetArrayField(TEXT("files"), Files))
	{
		return LoadArray(*Files, Spec->GetBoolField(TEXT("srgb")));
	}
	if (Spec->HasField(TEXT("float32")))
	{
		return LoadFloat32(Spec);
	}
	FImage Lin;
	FString Key, What;
	const TArray<TSharedPtr<FJsonValue>>* Const = nullptr;
	if (Spec->TryGetArrayField(TEXT("constant"), Const))
	{
		const FLinearColor C = Colour(*Const);
		Key = What = TEXT("constant ") + C.ToString();
		if (TObjectPtr<UTexture>* Hit = Textures.Find(Key))
		{
			return *Hit;
		}
		Lin.Init(1, 1, ERawImageFormat::RGBA32F, EGammaSpace::Linear);
		Lin.AsRGBA32F()[0] = C;
	}
	else
	{
		const FString File = Spec->GetStringField(TEXT("file"));
		const bool bSRGB = Spec->GetBoolField(TEXT("srgb"));
		Key = File + (bSRGB ? TEXT("|srgb") : TEXT("|linear"));
		What = File;
		if (TObjectPtr<UTexture>* Hit = Textures.Find(Key))
		{
			return *Hit;
		}
		if (!LoadLinear(File, bSRGB, Lin))
		{
			Note(FString::Printf(TEXT("MATTER cannot load texture %s"), *File), true);
			return nullptr;
		}
	}

	const TArray<TArray<FFloat16Color>> Chain = MipChain(Lin);
	UTexture2D* Tex = UTexture2D::CreateTransient(Lin.SizeX, Lin.SizeY, PF_FloatRGBA);
	if (!Tex)
	{
		Note(FString::Printf(TEXT("MATTER cannot create a %dx%d texture for %s"), Lin.SizeX, Lin.SizeY, *What), true);
		return nullptr;
	}
	FTexturePlatformData* PD = Tex->GetPlatformData();
	int32 W = Lin.SizeX, H = Lin.SizeY;
	for (int32 L = 0; L < Chain.Num(); ++L)
	{
		if (L > 0)
		{
			PD->Mips.Add(new FTexture2DMipMap(W, H, 1));
		}
		FillMip(PD->Mips[L], Chain[L].GetData(), int64(Chain[L].Num()) * sizeof(FFloat16Color));
		W = FMath::Max(1, W / 2);
		H = FMath::Max(1, H / 2);
	}
	Tex->SRGB = false;
	Tex->CompressionSettings = TC_HDR;
	Tex->AddressX = TA_Wrap;
	Tex->AddressY = TA_Wrap;
	// anisotropic with linear mips, from the group (Config/DefaultDeviceProfiles.ini)
	Tex->LODGroup = TEXTUREGROUP_Project01;
	Tex->Filter = TF_Default;
	Tex->UpdateResource();
	Textures.Add(Key, Tex);
	// the filter as the renderer will resolve it (4 = AnisotropicLinear), and the live anisotropy
	const UTextureLODSettings* LOD = UDeviceProfileManager::Get().GetActiveProfile()->GetTextureLODSettings();
	static const IConsoleVariable* Aniso = IConsoleManager::Get().FindConsoleVariable(TEXT("r.MaxAnisotropy"));
	Note(FString::Printf(TEXT("MATTER texture %s %dx%d mips=%d filter=%d aniso=%d"), *What, Lin.SizeX, Lin.SizeY,
		Chain.Num(), int32(LOD->GetSamplerFilter(Tex)), Aniso ? Aniso->GetInt() : -1), false);
	return Tex;
}

UTexture* AMatterRuntimeGameMode::LoadArray(const TArray<TSharedPtr<FJsonValue>>& Files, bool bSRGB)
{
	// #431: the makeup pieces' pictures, one slice each, all one size; each slice's mips as a single
	// picture's, clamped at the edges (a stamp is not repeated, and the reference merge clamps)
	FString Key = bSRGB ? TEXT("array|srgb") : TEXT("array|linear");
	for (const TSharedPtr<FJsonValue>& F : Files)
	{
		Key += TEXT("|") + F->AsString();
	}
	if (TObjectPtr<UTexture>* Hit = Textures.Find(Key))
	{
		return *Hit;
	}
	TArray<TArray<TArray<FFloat16Color>>> Slices;
	int32 W = 0, H = 0;
	for (const TSharedPtr<FJsonValue>& F : Files)
	{
		FImage Lin;
		if (!LoadLinear(F->AsString(), bSRGB, Lin))
		{
			Note(FString::Printf(TEXT("MATTER cannot load texture %s"), *F->AsString()), true);
			return nullptr;
		}
		if (Slices.Num() > 0 && (Lin.SizeX != W || Lin.SizeY != H))
		{
			Note(FString::Printf(TEXT("MATTER array slice %s is %dx%d, the first is %dx%d"), *F->AsString(),
				Lin.SizeX, Lin.SizeY, W, H), true);
			return nullptr;
		}
		W = Lin.SizeX;
		H = Lin.SizeY;
		Slices.Add(MipChain(Lin));
	}
	const int32 N = Slices.Num();
	UTexture2DArray* Tex = N > 0 ? UTexture2DArray::CreateTransient(W, H, N, PF_FloatRGBA) : nullptr;
	if (!Tex)
	{
		Note(FString::Printf(TEXT("MATTER cannot create a %dx%dx%d texture array"), W, H, N), true);
		return nullptr;
	}
	FTexturePlatformData* PD = Tex->GetPlatformData();
	const int32 Levels = Slices[0].Num();
	for (int32 L = 0; L < Levels; ++L)
	{
		if (L > 0)
		{
			PD->Mips.Add(new FTexture2DMipMap(FMath::Max(1, W >> L), FMath::Max(1, H >> L), N));
		}
		TArray<FFloat16Color> Level;
		for (const TArray<TArray<FFloat16Color>>& Slice : Slices)
		{
			Level.Append(Slice[L]);
		}
		FillMip(PD->Mips[L], Level.GetData(), int64(Level.Num()) * sizeof(FFloat16Color));
	}
	Tex->SRGB = false;
	Tex->CompressionSettings = TC_HDR;
	Tex->AddressX = TA_Clamp;
	Tex->AddressY = TA_Clamp;
	Tex->LODGroup = TEXTUREGROUP_Project01;
	Tex->Filter = TF_Default;
	Tex->UpdateResource();
	Textures.Add(Key, Tex);
	Note(FString::Printf(TEXT("MATTER texture array %dx%dx%d mips=%d %s"), W, H, N, Levels, *Key), false);
	return Tex;
}

UTexture* AMatterRuntimeGameMode::LoadFloat32(const TSharedPtr<FJsonObject>& Spec)
{
	// #431: little-endian float32 RGBA rows, top row first, as given: one mip, bilinear, clamped
	const FString File = Spec->GetStringField(TEXT("float32"));
	const int32 W = Spec->GetIntegerField(TEXT("width"));
	const int32 H = Spec->GetIntegerField(TEXT("height"));
	if (TObjectPtr<UTexture>* Hit = Textures.Find(File))
	{
		return *Hit;
	}
	TArray<uint8> Bytes;
	if (!FFileHelper::LoadFileToArray(Bytes, *File) || Bytes.Num() != int64(W) * H * 16)
	{
		Note(FString::Printf(TEXT("MATTER float32 texture %s: %d bytes, want %dx%d RGBA"), *File, Bytes.Num(), W, H), true);
		return nullptr;
	}
	UTexture2D* Tex = UTexture2D::CreateTransient(W, H, PF_A32B32G32R32F);
	if (!Tex)
	{
		Note(FString::Printf(TEXT("MATTER cannot create a %dx%d float32 texture for %s"), W, H, *File), true);
		return nullptr;
	}
	FillMip(Tex->GetPlatformData()->Mips[0], Bytes.GetData(), Bytes.Num());
	Tex->SRGB = false;
	Tex->CompressionSettings = TC_HDR_F32;
	Tex->AddressX = TA_Clamp;
	Tex->AddressY = TA_Clamp;
	Tex->Filter = TF_Bilinear;
	Tex->UpdateResource();
	Textures.Add(File, Tex);
	Note(FString::Printf(TEXT("MATTER texture %s %dx%d float32"), *File, W, H), false);
	return Tex;
}

UMaterialInstanceDynamic* AMatterRuntimeGameMode::BuildMaterial(const TSharedPtr<FJsonObject>& Spec, bool bFading)
{
	const FString Token = Spec->GetStringField(TEXT("master"));
	UMaterialInterface* Master = bFading ? LoadFading(Token) : LoadMaster(Token);
	if (!Master)
	{
		return nullptr;
	}
	UMaterialInstanceDynamic* Mid = UMaterialInstanceDynamic::Create(Master, this);
	const TSharedPtr<FJsonObject>* Obj = nullptr;
	if (Spec->TryGetObjectField(TEXT("scalars"), Obj))
	{
		for (const auto& V : (*Obj)->Values)
		{
			Mid->SetScalarParameterValue(*V.Key, V.Value->AsNumber());
		}
	}
	if (Spec->TryGetObjectField(TEXT("vectors"), Obj))
	{
		for (const auto& V : (*Obj)->Values)
		{
			Mid->SetVectorParameterValue(*V.Key, Colour(V.Value->AsArray()));
		}
	}
	if (Spec->TryGetObjectField(TEXT("textures"), Obj))
	{
		for (const auto& V : (*Obj)->Values)
		{
			// #431: an older job's merged makeup pictures; the master draws the pieces now and has no
			// such inputs, so the job would draw bare skin with every check green
			if (V.Key == TEXT("makeup_color_map_tex") || V.Key == TEXT("makeup_finish_map_tex"))
			{
				Note(FString::Printf(TEXT("MATTER %s: the masters draw the makeup list now (a format-8 job's "
					"makeup inputs), not merged pictures"), *V.Key), true);
				return nullptr;
			}
			UTexture* Tex = LoadTexture(V.Value->AsObject());
			if (!Tex)
			{
				return nullptr;
			}
			Mid->SetTextureParameterValue(*V.Key, Tex);
		}
	}
	Mids.Add(Mid);
	return Mid;
}

bool AMatterRuntimeGameMode::ApplySetting(int32 Index)
{
	const TArray<TSharedPtr<FJsonValue>>& Settings = Job->GetArrayField(TEXT("settings"));
	const TSharedPtr<FJsonObject> S = Settings[Index]->AsObject();
	double SunScale = 1.0, SkyScale = 1.0;
	S->TryGetNumberField(TEXT("sun_scale"), SunScale);
	S->TryGetNumberField(TEXT("sky_scale"), SkyScale);
	SunComp->SetIntensity(SunIntensity * SunScale);
	SkyComp->SetIntensity(SkyIntensity * SkyScale);
	// the look view's fill and rim follow the key unless a setting scales them itself
	double FillScale = SunScale, RimScale = SunScale;
	S->TryGetNumberField(TEXT("fill_scale"), FillScale);
	S->TryGetNumberField(TEXT("rim_scale"), RimScale);
	if (FillComp)
	{
		FillComp->SetIntensity(FillIntensity * FillScale);
	}
	if (RimComp)
	{
		RimComp->SetIntensity(RimIntensity * RimScale);
		// Phase22 22.3: light through thin parts (an ear, a finger) is drawn from the light's own
		// shadow depth, so a setting that looks for it asks the rim to cast shadows. Off when absent,
		// so every other setting lights exactly as before.
		bool bRimShadows = false;
		S->TryGetBoolField(TEXT("rim_shadows"), bRimShadows);
		if (RimComp->CastShadows != bRimShadows)
		{
			RimComp->SetCastShadows(bRimShadows);
			RimComp->MarkRenderStateDirty();
		}
	}
	if (FillComp)
	{
		// Phase32: Unreal works out how far a light reaches into strand hair only for a light that
		// casts shadows; without it the fill and the rim light every hair as if it were alone.
		bool bFillShadows = false;
		S->TryGetBoolField(TEXT("fill_shadows"), bFillShadows);
		if (FillComp->CastShadows != bFillShadows)
		{
			FillComp->SetCastShadows(bFillShadows);
			FillComp->MarkRenderStateDirty();
		}
	}

	// Phase29 (MasterSet §Object fade): "fade" names a mesh's object_fade for this setting (0, fully
	// there, when absent). It is written into the mesh's Custom Primitive Data slot 0, which every
	// master reads; a solid master's part that is not fully there is drawn with its masked instance.
	const TSharedPtr<FJsonObject>* FadeObj = nullptr;
	S->TryGetObjectField(TEXT("fade"), FadeObj);
	if (FadeObj)
	{
		for (const auto& F : (*FadeObj)->Values)
		{
			const double V = F.Value->AsNumber();
			if (!Meshes.Contains(FString(*F.Key)) || V < -1.0 || V > 1.0)
			{
				Note(FString::Printf(TEXT("MATTER setting %s fades %s by %f: no such mesh, or not in -1..1"),
					*S->GetStringField(TEXT("id")), *FString(*F.Key), V), true);
				return false;
			}
		}
	}
	TMap<FString, UMaterialInstanceDynamic*> Built;     // slot id, or slot id + "|fading"
	const TSharedPtr<FJsonObject> Mats = S->GetObjectField(TEXT("materials"));
	auto Build = [this, &Mats](const FString& Slot, bool bFading) -> UMaterialInstanceDynamic*
	{
		const TSharedPtr<FJsonObject>* SpecObj = nullptr;
		return Mats->TryGetObjectField(Slot, SpecObj) ? BuildMaterial(*SpecObj, bFading) : nullptr;
	};
	for (const auto& Pair : Meshes)
	{
		const FString& Slot = MeshMaterial[Pair.Key];
		double Fade = 0.0;
		if (FadeObj)
		{
			(*FadeObj)->TryGetNumberField(Pair.Key, Fade);
		}
		const TSharedPtr<FJsonObject>* SpecObj = nullptr;
		const bool bFading = Fade != 0.0 && Mats->TryGetObjectField(Slot, SpecObj)
			&& FadingTokens.Contains((*SpecObj)->GetStringField(TEXT("master")));
		const FString Key = bFading ? Slot + TEXT("|fading") : Slot;
		UMaterialInstanceDynamic* Mid = nullptr;
		if (UMaterialInstanceDynamic** Hit = Built.Find(Key))
		{
			Mid = *Hit;
		}
		else
		{
			Mid = Build(Slot, bFading);
			if (!Mid)
			{
				Note(FString::Printf(TEXT("MATTER setting %s: no material %s for mesh %s, or it did not build"),
					*S->GetStringField(TEXT("id")), *Slot, *Pair.Key), true);
				return false;
			}
			Built.Add(Key, Mid);
		}
		Pair.Value->SetCustomPrimitiveDataFloat(0, float(Fade));
		Pair.Value->SetMaterial(0, Mid);
		if (Pair.Value->IsA<UGroomComponent>() && (!Mid->GetShadingModels().HasShadingModel(MSM_Hair)
			|| !Mid->GetMaterial()->GetUsageByFlag(MATUSAGE_HairStrands)))
		{
			Note(FString::Printf(TEXT("MATTER setting %s: %s is not a strand material (hair shading and the strands "
				"usage); Unreal would draw its default one on %s"), *S->GetStringField(TEXT("id")),
				*Mid->GetMaterial()->GetName(), *Pair.Key), true);
			return false;
		}
	}
	SettingIndex = Index;
	ReadyFrames = 0;
	Phase = EPhase::Settle;
	Note(FString::Printf(TEXT("MATTER setting %d/%d %s"), Index + 1, Settings.Num(), *S->GetStringField(TEXT("id"))), false);
	return true;
}

bool AMatterRuntimeGameMode::IsReady() const
{
	// No shader jobs pending and no mesh still precaching its pipeline states, held for
	// SettleFrames frames in a row. (The master's IsGameThreadShaderMapComplete() read false
	// while it rendered, UR-F7, so it is not used.)
	if (GShaderCompilingManager && GShaderCompilingManager->GetNumRemainingJobs() > 0)
	{
		return false;
	}
	for (const auto& Pair : Meshes)
	{
		if (Pair.Value->IsPSOPrecaching())
		{
			return false;
		}
	}
	return !SkySphere->IsPSOPrecaching();
}

void AMatterRuntimeGameMode::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	if (Phase == EPhase::Done)
	{
		return;
	}
	++Frames;
	if (Frames > MaxFrames)
	{
		Note(FString::Printf(TEXT("MATTER not ready after %d frames (setting %d); nothing captured"), Frames, SettingIndex), true);
		Finish(3);
		return;
	}
	if (Phase == EPhase::Settle)
	{
		ReadyFrames = IsReady() ? ReadyFrames + 1 : 0;
		if (ReadyFrames < SettleFrames)
		{
			return;
		}
		if (!bSkyCaptured)
		{
			// the sky is captured once its sphere's material is ready, then given time to land
			SkyComp->RecaptureSky();
			bSkyCaptured = true;
			WaitFrames = SkyWaitFrames;
			Phase = EPhase::SkyWait;
			return;
		}
	}
	else if (Phase == EPhase::SkyWait && --WaitFrames > 0)
	{
		return;
	}
	const bool bPriming = PrimeStrands();
	if (!CaptureSetting())
	{
		Finish(1);
		return;
	}
	if (bPriming)
	{
		// those pictures have no hair: settle again and write them over
		ReadyFrames = 0;
		Phase = EPhase::Settle;
		return;
	}
	if (SettingIndex + 1 >= Job->GetArrayField(TEXT("settings")).Num())
	{
		Finish(0);
	}
	else if (!ApplySetting(SettingIndex + 1))
	{
		Finish(2);
	}
}

bool AMatterRuntimeGameMode::CaptureSetting()
{
	const FString Id = Job->GetArrayField(TEXT("settings"))[SettingIndex]->AsObject()->GetStringField(TEXT("id"));
	for (const TSharedPtr<FJsonValue>& V : Job->GetArrayField(TEXT("views")))
	{
		const TSharedPtr<FJsonObject> View = V->AsObject();
		if (!CaptureView(View, OutDir / (Id + View->GetStringField(TEXT("suffix")) + TEXT(".pfm"))))
		{
			return false;
		}
	}
	return true;
}

bool AMatterRuntimeGameMode::CaptureView(const TSharedPtr<FJsonObject>& View, const FString& OutPath)
{
	const FVector Loc = Vec(View, TEXT("location"));
	const FVector Fwd = Vec(View, TEXT("forward"), FVector(1, 0, 0));
	const FVector Up = Vec(View, TEXT("up"), FVector(0, 0, 1));
	CaptureComp->SetWorldLocationAndRotation(Loc, FRotationMatrix::MakeFromXZ(Fwd, Up).Rotator());
	CaptureComp->FOVAngle = View->GetNumberField(TEXT("fov"));
	CaptureComp->bOverride_CustomNearClippingPlane = true;
	CaptureComp->CustomNearClippingPlane = View->GetNumberField(TEXT("near"));
	CaptureComp->HiddenComponents.Reset();
	for (const TSharedPtr<FJsonValue>& H : View->GetArrayField(TEXT("hide")))
	{
		if (TObjectPtr<UMeshComponent>* Mesh = Meshes.Find(H->AsString()))
		{
			CaptureComp->HiddenComponents.Add(Mesh->Get());
		}
	}
	// Phase22 22.3: in the look view (the only one whose meshes cast shadows; the key is the tell),
	// a part hidden from this view casts no shadow either: the backlit ear hides the hair, whose
	// dithered cards otherwise shadow the head behind the ear once the rim casts shadows.
	if (SunComp->CastShadows)
	{
		bool bChanged = false;
		for (const auto& Pair : Meshes)
		{
			const bool bCast = !CaptureComp->HiddenComponents.Contains(Pair.Value.Get());
			if (Pair.Value->CastShadow != bCast)
			{
				Pair.Value->SetCastShadow(bCast);
				bChanged = true;
			}
		}
		if (bChanged)
		{
			GetWorld()->SendAllEndOfFrameUpdates();
			FlushRenderingCommands();
		}
	}
	// One capture, or (Phase29 29.3, a temporal job) TemporalFrames of them on a still view, the first
	// a camera cut (TSR keeps no history from the previous view), and the last one written: what TSR
	// shows once it has settled.
	const int32 Shots = FMath::Max(1, TemporalFrames);
	TArray<FLinearColor> Px;
	for (int32 Shot = 0; Shot < Shots; ++Shot)
	{
		CaptureComp->bCameraCutThisFrame = (TemporalFrames > 0 && Shot == 0);
		CaptureComp->CaptureScene();
		FlushRenderingCommands();
		if (!ReadTarget(Px, OutPath))
		{
			return false;
		}
	}
	return WritePfm(Px, OutPath);
}

bool AMatterRuntimeGameMode::ReadTarget(TArray<FLinearColor>& Px, const FString& OutPath)
{
	FTextureRenderTargetResource* Res = Target->GameThread_GetRenderTargetResource();
	Px.Reset();
	if (!Res || !Res->ReadLinearColorPixels(Px, FReadSurfaceDataFlags(RCM_MinMax)) || Px.Num() != Width * Width)
	{
		Note(FString::Printf(TEXT("MATTER readback failed for %s"), *OutPath), true);
		return false;
	}
	return true;
}

bool AMatterRuntimeGameMode::WritePfm(const TArray<FLinearColor>& Px, const FString& OutPath)
{
	// Portable float map (PFM): a text header, then bottom-to-top rows of little-endian float RGB.
	TArray<uint8> Bytes;
	const FString Header = FString::Printf(TEXT("PF\n%d %d\n-1.0\n"), Width, Width);
	const FTCHARToUTF8 H(*Header);
	Bytes.Append(reinterpret_cast<const uint8*>(H.Get()), H.Length());
	Bytes.Reserve(Bytes.Num() + Width * Width * 12);
	for (int32 Y = Width - 1; Y >= 0; --Y)
	{
		for (int32 X = 0; X < Width; ++X)
		{
			const FLinearColor& C = Px[Y * Width + X];
			const float RGB[3] = { C.R, C.G, C.B };
			Bytes.Append(reinterpret_cast<const uint8*>(RGB), sizeof(RGB));
		}
	}
	IFileManager::Get().MakeDirectory(*FPaths::GetPath(OutPath), true);
	const bool bOk = FFileHelper::SaveArrayToFile(Bytes, *OutPath);
	Note(FString::Printf(TEXT("MATTER wrote=%d %s frame=%d centre=%s"), bOk, *OutPath, Frames,
		*Px[(Width / 2) * Width + Width / 2].ToString()), false);
	return bOk;
}

void AMatterRuntimeGameMode::Finish(int32 Code)
{
	Phase = EPhase::Done;
	Note(FString::Printf(TEXT("MATTER exit=%d"), Code), false);
	FPlatformMisc::RequestExitWithStatus(false, Code);
}
