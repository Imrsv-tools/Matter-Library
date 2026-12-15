# Phase36 — Hair That Reads as Hair

**Status:** IN EXECUTION (2026-12-15) · **Risk lane:** build · **Look: yes**.

## Outcome

A Creator can turn a character in Studio and see natural highlights on long and short hair without bright bands crossing the strands.

## First human test

Use the shadowed look-dev scene in desktop Studio on the machine with Unreal. I prepare disposable copies, check the installed build, frame the hair and prove that the whole character turns with the hair attached. I open Studio and give the lead each copy's name as listed. The lead opens that composition, selects the character and turns it with the wheel over the selection, then reverses the turn.

| Click | Where to look | What the lead can say |
|---|---|---|
| 1 · 36.1 | Single tie from profile to rear, then the wrapped tie. Watch the length below the tie. | “The light follows the hair all the way down.” |
| 2 · 36.2 | Settled bob, front to three quarters. Watch both sides at cheek height and above the temples. | “No hard line cuts across the locks.” |
| 3 · 36.2 | Short side part through the same turn. Watch the crown and hair above the ear. | “The shine still moves over individual hairs.” |

**Verdict:** “I can turn the character and the highlights look natural on long and short hair.” Ask each click separately. A dull cap, clipped ends or hidden hair cannot pass. The saved views show the places to inspect. A live turn remains owed.

## What we found

- **F-P36-1 · The bands are visible in Studio.** I reran [the long-hair measurement](../Research/261215_R_Spike_LongHairBands.md#reproduction) on both tails and the settled bob. The largest drop in the measured strips was 33.56 out of 255 at row 452 on the wrapped tail. At row 716 on the single tie, all 10,856 matched hairs were beyond the nominal root transition on both sides of the band. Source and reopened points and widths agree. That makes a common change in root colour unlikely to explain every stripe. Projected paths include hidden hairs and cannot tell us what the renderer did with them.
- **F-P36-2 · The two saved draws change exposure.** The capture logs record a change before the second image. The wrapped edge at row 334 changes sign. Measure repeatability at fixed exposure first. The short cut has a visible crown highlight in saved rest and turn views. Its character file differs too. Use it to catch a loss of shine, never to isolate length.
- **F-P36-3 · The library's camera fails before drawing either tail.** The [probe](Phase36_HairThatReadsAsHair_probe.py) read the actual character files, wrote strand buffers and called the stock cameras. The central slice used for a close-up has zero candidate points on both tails. Even requesting only whole views builds that close-up first. The Phase32 control, bob and short cut return cameras. This failure is separate from the stripes in Studio. [Output](Phase36_HairThatReadsAsHair_probe.txt) also shows the seven served articles matching the checkout and the parameter combinations accepted by the reader.

## Decisions that bind

- **RD-P36-1 · Scope.** [RD-MUI-1](../Research/261215_R_MaterialsInUse.md#resolved) records *“yes and number”*. Asked to start Phase 36 discovery, the lead said *“yes”* (2026-12-15). My reading is to open this Brief. The repair depends on evidence.
- **Q-P36-1 → F-P36-1, F-P36-2 and F-P36-3.** For [Q-LHB-1](../Research/261215_R_Spike_LongHairBands.md#open-questions) and Q-MUI-1, begin in Studio, keeping the article and groom (the supplied curves and widths) fixed. The graph reads no texture. The master shades the root once and varies colour and gloss by hair. Which intervention moves the bands is still open.
- **Q-P36-2 → [RD-CMT-1](../Research/261027_R_CharacterMaterials.md#resolved)** (lead, *“1) yes”*). Matter owns the strand look, the groom maker supplies the hair and the platform draws it. [Phase32 D1–D7](Complete/Phase32_StrandHair.md#decisions-that-bind) stand. Keep the opaque HairStrand master, darker roots, individual variation, tint and roughness controls. Private heads and pictures stay off git.
- **Q-P36-3 → RD-CMT-4** (same record, *“5) yes”*). Studio judges the look. The saved views show real strands where [Phase34](Complete/Phase34_KnownGoodMaterialsOnTheNewBody.md) saw a missing material. [Blender](../Research/261215_R_BlenderHair.md) helps compare shapes under different shading. It cannot settle the Studio result.

## In now · steps and build map

**36.1 · Turn a ponytail without stripes** (click 1, concurrent with 36.2 fixture preparation). Use the same character files that made the saved views. On private copies, record the installed master, article and tint, widths, camera, light transforms and casting, sampling, detail level, resolution and exposure. Compare the live turn with the still. Discard the first draw per material. Repeat the same warmed capture across launches. Compare the old rows and each window's strongest edge against repeat spread. Reframe the measurements when the view changes. These are diagnostics, with no numerical pass line.

Change one cause at a time, restoring the baseline between trials. Use the restored scene to judge highlights.

| Trial | What would decide the next act |
|---|---|
| Move the camera alone, then restore it. Rotate one casting light separately. Change only hair shadow sampling, verifying the setting took effect. | An edge fixed on the screen points to sampling. An edge that follows the light or changes with shadow detail calls for isolating the active shadow path in Studio. If voxel shadows are active, test the spacing of the grid used to estimate light passing through hair. |
| Isolate Matter's contribution. Neutralise root shade and warmth together, then restore them and remove per-hair variation. Compare a constant hair shader under the same light. | If a change reliably removes the edge, inspect root-to-tip distance and the per-hair seed on the imported strands before editing the graph. Use the editor comparison only where it first reproduces the edge. For both tails, frame the entire bundle and aim the close-up at actual strands in `strands.py:cameras` if this route is needed. Retain the successful Phase32 framing. |
| If the edge stays on the same hair, trace the visible strands across it. | Compare positions, diameters, segment boundaries and tangent directions before and after import. A break already in the file goes to the groom maker. A break introduced in drawing goes to the platform. If inconclusive, keep the case open and isolate the first stage where the edge appears. |

**Repair where proven.** For a Matter fault, change only the implicated strand path, verify the compiled result, then have the platform take the rebuilt master before the Studio test. A changed default owes a new pinned runtime on the lead's word. For an external fault, retain the comparison, record the dependency in [PlatformDependencies](../PlatformDependencies.md) and route the reproducer to the owning session or tracker with permission. That owner implements it. Keep the phase active until the repaired build or groom passes in Studio.

**36.2 · Keep highlights on the bob and short cut** (clicks 2–3). Prepare their controls from the start alongside 36.1. The repaired turn waits on 36.1's candidate. Hold the wearer fixed within each comparison. Check Natural and Black, the pale and dark controls. If the shared master changes, revisit the [Phase32 colours and tint](Complete/Phase32_StrandHair.md#first-human-test). Recheck both tails after a further repair. The lead judges the final turns.

## Rides on

| [Core mechanism](../../CoreMechanisms.md) | Use and peer |
|---|---|
| 7 · Strands | [strands.py](../../../tools/parity/strands.py) lines 49–59, 80–119 and 140–154 read USD, choose cameras, apply settings and warm the job. [write_strands](../../../tools/parity/drivers/unreal.py) line 268 feeds [LoadStrands and PrimeStrands](../../../unreal/MatterRuntime/Source/MatterRuntime/MatterRuntimeGameMode.cpp) lines 501 and 596. Editor only. [U26–27](../../Learnings/Unreal/Unreal.md) cover casting lights and first use. |
| 6 · If the graph changes | [build_strand](../../../unreal/MatterRuntime/Scripts/build_masters.py) lines 1383–1443 uses Unreal's own hair shading. Check the compiled material under the existing budget with Unreal T1. |

**Reuse and risk.** [Architecture](../../specs/_Architecture.md), [MasterSet](../../specs/Ontology/MasterSet.md) and [LCDSchema](../../specs/Contract/LCDSchema.md) keep MaterialX on OpenPBR and the existing controls. [Epic's groom guide](https://dev.epicgames.com/documentation/unreal-engine/groom-scalability-and-performance-with-unreal-engine?application_version=5.8) describes voxel and per-light deep shadows. Verify the active method at draw time. The [validator](../../../tools/validators/validate_material.py) rejects pictures and card inputs on strands. It cannot see stripes. Run the existing suite, unit tests for changes and one end-to-end Studio comparison. The consumer still reads the same token and ports, and the [job format](../../../tools/parity/JOB_FORMAT.md) is unchanged. No migration, credentials, access or public interface changes. Camera edits affect test views. The [runtime pin](../../../unreal/RUNTIME.json) identifies the packaged build. [Thumbnail fingerprints](../../../tools/thumbnails/showcase.py) read Blender's masters.

## Not now

The [earlier Roadmap](../Roadmap.md) goal at `1920405` was “a character's hair looks like real hair (soft, alive, lit through), in Blender, a USD viewer and Unreal, on cards now and on strands later.” Strands are now in use. Preserve the wider viewer comparison and card work for follow-up. See [hair and nail rendering](../Research/260928_R_HairAndNailRendering.md) H4–H5, [character maps](../Research/260929_R_CharacterMaps.md) Pass 7 and [RD-CMT-1](../Research/261027_R_CharacterMaterials.md) for the distinction between the groom and its material. Regional pigment and [brow card coverage](https://github.com/Imrsv-tools/Matter-Library/issues/11) remain separate questions.

The viewer study can reuse these curves and colours. Cards use their own coverage maps. [Hair Colour by Region](../Roadmap.md) can test its colours against the retained look. The [Oxford](Phase37_OxfordShirtingAtScale.md), [skin](Phase38_SkinOnTheCurrentBody.md) and [fabric](Phase39_MeasuredFabricBehaviour.md) phases have their own fixtures. None supplies a missing input to the turn.

## Discovery record · 2026-12-15

- **Opened whole** · seed, Roadmap, CoreMechanisms, Unreal learnings and the bands spike. **Lines and keyword hits** · rulings above, M16, the [strand reply](../Research/261211_R_PlatformStrandHairAsks.md), engine hair lighting and voxel settings, Studio's selection, turn and strand binding, and the saved draw logs. Search ran in-session.
- **Reproduction** · on the machine with Unreal, `~/Documents/Unreal/Probes/ML_P36_D1/README.md` holds private input paths and full invocations for the linked probes. The camera probe runs under `.venv/bin/python -IB` with checkout, installed library, new scratch directory, Phase32 shapes, then single tie, wrapped tie, bob and short character USDs. Geometry came from the groom maker. The saved captures came from Studio. The filename and material lanes passed (`.venv/bin/python -IB tools/validators/run_all.py --only grammar,materials`). The remaining lanes, fresh GPU captures, compiled shader inspection and live verdict remain for execution.
- **Not run:** none (discovery closing checks).

**Handoff · 2026-12-15.** Asked “Start Phase 36 execution, including the off-screen GPU tests on disposable copies?” the lead replied `$retro`. Asked again “Start a new Codex task for `$execute 36`?” the lead said “yes - that was literlly the first thign you should have done when we typed retro”. My reading is to start execution immediately, including the offered off-screen tests on copies under the shared machine claim. Discovery ran no GPU tests.

## Execution · 2026-12-15

- **Start** · `main` at `811a949`, clean after the discovery session's retro. The Brief and handoff stand. Search in session. 36.1 owns Studio trials under the machine claim. A worker prepares private bob and short control copies for 36.2 in parallel (report and checks only, context cost unmeasured). Their repaired turns wait on 36.1. No push or change to a consumer checkout.

- **36.1 · F-P36-4 · The hard bands respond to the renderer's hair shadow grid.** [Measurements](Phase36_HairThatReadsAsHair_bands.txt) from [the strip probe](Phase36_HairThatReadsAsHair_bands.py), on the same installed master and unchanged Natural article and hair within each pair. The single tie's drop at row 568 ranged from 18.05 to 36.55 across launches. At a requested minimum voxel spacing of 0.075 cm it was 2.34 and 2.38. The wrapped tie at row 598 went from 20.43 and 22.74 to 3.63 and 3.57. The abrupt horizontal cuts disappeared in those profiles. Highlights and dark strands remained, with more shade above the ear and at the tie. The knob sets a minimum. Adaptive allocation stayed on. The actual grid pitch and frame cost were not measured. [P41](../PlatformDependencies.md#from-the-matter-library-to-imrsv) is Studio's to resolve.
- **How to repeat** · On private copies fix the profile camera at −2 stops before launch, discard the first draw and use the second 1920 × 1080 still. Each trial starts a fresh Studio process. Pass `single`, `wrapped` or `bob` followed by `label=png` arguments to the probe. It reports the [spike's](../Research/261215_R_Spike_LongHairBands.md#reproduction) original rows and each window's largest drop. Labels a, b, c, check, wa, wb and ba use defaults. Check also read the bound instance, white tint, the expected strand scalars, eight visibility samples, minimum LOD zero and the four casting lights without deep shadows. The [engine guide](https://dev.epicgames.com/documentation/unreal-engine/groom-scalability-and-performance-with-unreal-engine?application_version=5.8) describes the two shadow paths. The setting names and values below came from run logs.
- **Controls** · Pan raised the camera 3.3 cm (pass `pan+62` to follow the tail). The upper band followed it from row 306 to 368. Rim rotated the rim light by 32° around the subject. Neither cleared the cuts. Under `r.HairStrands.`, step set `Voxelization.Raymarching.SteppingScale.Transmission=6`, nomip set `DeepShadow.MipTraversal=0`. Both retained bands. Off set `Voxelization.DensityScale.Transmittance=0` and washed out the tail. Only `Voxelization.Virtual.VoxelWorldSize` changed in medium (0.15), fine, fine2, wf and wf2 (0.075), from 0.3. A softer line remained in medium. Every override was read back. The single tie at 451 and wrapped at 334 varied enough between unchanged launches that neither row alone diagnoses a repair.
- **36.2 · Controls** · Worker copied the compositions and assets. I checked the composition and character hashes, camera settings and the warmed bob in Studio. The archived short turn is a pose. A whole-character turn remains owed. A repeat bob launch exhausted graphics memory before a usable draw. Excluded.
- **Checks** · The probe reproduced the historical single-tie drops and located a known edge with and without a uniform brightness offset. The full gate covers the other articles, Blender and the tools beyond discovery's grammar and material checks. `uv run --frozen tools/validators/run_all.py --strict` ran all 19 lanes, all passed. No master, article or runtime change.

- **36.1 · F-P36-5 · Constant inputs retain the bands.** On the single tie I set root shade to one and root warmth to zero (root), removed only per-hair lightness, warmth and gloss variation (uniform), then combined the two (constant). Read back on the bound instance. The row 307 drops were 26.07, 26.80 and 28.89. The constant case lost individual colour variation and kept the hard edge. Keep the existing master and articles.
- **36.2 · F-P36-6 · Reject the finer spacing as a general fix.** The settled bob's image-left edge moved from rows 647 and 649 at default spacing (ba, bc) to 698 in both repeats at 0.075 cm (bf2, bf3). The original window stops at 685. It missed drops of 34.40 and 34.97, with 20.23 and 19.95 at row 697 on the right. The linked probe's `bob-wide` reads rows 540–779 in the same strips. I checked the marked edges against both cheeks and tested the wider search on artificial steps inside and outside the old window with and without a brightness offset. A request for 0.0375 cm (bmicro) left a line. At default spacing, switching on deep shadows on all four casting lights also left lines on the single tie and bob (ldeep, bdeep). These are light flag readbacks, without a GPU trace.

## Resume

**36.1 and 36.2** · Studio's hair shadow settings move the stripes. Finer spacing helps both tail profiles and leaves a displaced line on the settled bob. No lasting change or sitting open. Private commands and inputs on the machine with Unreal in `~/Documents/Unreal/Probes/ML_P36_E2/`.

**Next for the turns** · Finish the off-screen viewport comparisons with guides hidden. Check both tails, then Natural and Black on the bob and short cut, including attachment and reversal. Route P41 when authorised. Studio owns a lasting renderer repair. Repeat on the repaired build, then put the single and wrapped ties (click 1), settled bob (click 2) and short side part (click 3) separately. All live verdicts owed.

**Found beside** · Competing GPU load interrupted the bob repeat. Check free memory as well as the machine claim. The Studio comparison can read the master directly, so the editor's empty camera slice (F-P36-3) does not obstruct these trials.
