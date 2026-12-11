#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "MatterRuntimeGameMode.generated.h"

class FJsonObject;
class UDirectionalLightComponent;
class UMeshComponent;
class UMaterialInstanceDynamic;
class UMaterialInterface;
class USceneCaptureComponent2D;
class USkyLightComponent;
class UStaticMeshComponent;
class UTexture;
class UTextureRenderTarget2D;

/**
 * Renders one "Unreal job" (written by tools/parity/drivers/unreal.py) and exits.
 *
 *   MatterRuntime -MatterJob=<abs path to unreal_job.json> -RenderOffscreen -unattended -nosound
 *
 * The job carries everything in Unreal's units (centimetres, Z up, left-handed): the meshes as
 * raw buffers (the driver converts the rig's scene; nothing is imported at run time), one
 * material per mesh slot per setting (a master plus its parameter values and texture files),
 * the views, and the lights. For every setting and view the app writes one linear float image,
 * <out_dir>/<setting id><view suffix>.pfm: scene colour before the tonemapper, exposure fixed.
 * The driver applies the view's exposure, box-filters the supersampling and encodes sRGB.
 *
 * Lighting is matched to the rig (JOB_FORMAT.md): a sun with no shadows, and a sky light
 * captured from a large unlit sphere of constant radiance, which is also the visible
 * background. So the dome is never read from a file (Phase06 D10; Storm learning S2).
 *
 * A job may instead ask for the LOOK VIEW (job format 4, Phase22 RD-P22-11): the sun becomes a
 * key light that casts shadows, a fill and a rim join it, the dome is dimmed, and shadows,
 * contact shadows and screen-space AO are turned on, so a picture can show whether a surface
 * reads as plastic. A job without "look" lights exactly as the matched view always has.
 *
 * A mesh may be STRAND HAIR (job format 9, Phase32): curves handed to Unreal's own hair renderer, in
 * editor mode only (a package builds strands by another engine route, and refuses the job).
 *
 * A job may instead be a PROBE (job format 8, #431): no world and no light; one material drawn flat
 * into a width x width float target, once per named output, written as <out_dir>/<output>.pfm (the
 * parity rig's makeup texel check, tools/parity/makeup_texels.py).
 */
UCLASS()
class AMatterRuntimeGameMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	AMatterRuntimeGameMode();
	virtual void StartPlay() override;
	virtual void Tick(float DeltaSeconds) override;

private:
	enum class EPhase : uint8 { Settle, SkyWait, Done };

	bool LoadJob(const FString& Path);
	bool BuildWorld();
	void BuildLook(const TSharedPtr<FJsonObject>& Look);
	bool LoadMesh(const TSharedPtr<FJsonObject>& Spec);
	bool LoadStrands(const TSharedPtr<FJsonObject>& Spec);
	bool PrimeStrands();
	bool ApplySetting(int32 Index);
	bool RunProbe();
	UMaterialInterface* LoadMaster(const FString& Token);
	UMaterialInterface* LoadFading(const FString& Token);
	UMaterialInstanceDynamic* BuildMaterial(const TSharedPtr<FJsonObject>& Spec, bool bFading);
	UTexture* LoadTexture(const TSharedPtr<FJsonObject>& Spec);
	UTexture* LoadArray(const TArray<TSharedPtr<FJsonValue>>& Files, bool bSRGB);
	UTexture* LoadFloat32(const TSharedPtr<FJsonObject>& Spec);
	void MakeTarget();
	bool ReadTarget(TArray<FLinearColor>& Px, const FString& OutPath);
	bool WritePfm(const TArray<FLinearColor>& Px, const FString& OutPath);
	bool IsReady() const;
	bool CaptureSetting();
	bool CaptureView(const TSharedPtr<FJsonObject>& View, const FString& OutPath);
	void Finish(int32 Code);
	void Note(const FString& Line, bool bError = false);

	UPROPERTY() TObjectPtr<USceneCaptureComponent2D> CaptureComp;
	UPROPERTY() TObjectPtr<UTextureRenderTarget2D> Target;
	UPROPERTY() TObjectPtr<USkyLightComponent> SkyComp;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> SunComp;
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> FillComp;   // the look view's (Phase22)
	UPROPERTY() TObjectPtr<UDirectionalLightComponent> RimComp;
	UPROPERTY() TObjectPtr<UStaticMeshComponent> SkySphere;
	UPROPERTY() TMap<FString, TObjectPtr<UMeshComponent>> Meshes;       // static meshes, and strand hair (Phase32)
	UPROPERTY() TSet<TObjectPtr<UMaterialInterface>> PrimedStrands;      // the strand masters already drawn once
	UPROPERTY() TMap<FString, TObjectPtr<UMaterialInterface>> Masters;
	UPROPERTY() TMap<FString, TObjectPtr<UMaterialInterface>> Fading;   // Phase29: the masked instances
	UPROPERTY() TMap<FString, TObjectPtr<UTexture>> Textures;
	UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Mids;

	// 2 (6.3): mesh buffers carry a tangent sign; 3 (Phase09 9.3): the masters' own
	// base_color_map_tex, which an older master would silently leave white; 4 (Phase22 22.1):
	// format 3 plus an optional "look", which an older runtime would silently light as matched.
	// Both 3 and 4 are read, so the matched jobs every caller writes keep working. 5 (Phase26 26.1):
	// a binding carries the makeup layer, which an older Subsurface master would silently leave bare.
	// 6 (Phase29 29.1): a setting may fade a mesh ("fade": mesh name -> object_fade), which an older
	// master would silently draw fully there. 7 (Phase29 29.3): "temporal_frames" N renders every
	// view as N frames of a still TSR view (a persistent view state, a camera cut first) and writes
	// TSR's output on the last; an older runtime would silently write one fixed frame. 8 (#431): a
	// "probe" job, and the texture kinds a probe or the makeup inputs need (an array of files; raw
	// float32), which an older runtime cannot load. 9 (Phase32): a mesh may be STRANDS ("curves"),
	// drawn by Unreal's hair renderer, in editor mode only.
	static constexpr int32 JobFormat = 9;
	static constexpr int32 OldestJobFormat = 3;

	TSharedPtr<FJsonObject> Job;
	int32 Format = 0;               // the job's format (JobFormat)
	TMap<FString, FString> MeshMaterial;     // mesh name -> the material slot id it takes
	FString OutDir;
	int32 Width = 512;
	int32 SettleFrames = 120;
	int32 TemporalFrames = 0;     // Phase29 29.3: 0 = one sample per pixel, no temporal view (the default)
	int32 SkyWaitFrames = 30;
	int32 MaxFrames = 20000;
	float SunIntensity = 1.f;
	float SkyIntensity = 1.f;
	float FillIntensity = 0.f;
	float RimIntensity = 0.f;

	EPhase Phase = EPhase::Settle;
	int32 SettingIndex = 0;
	int32 ReadyFrames = 0;
	int32 WaitFrames = 0;
	int32 Frames = 0;
	bool bSkyCaptured = false;
};
