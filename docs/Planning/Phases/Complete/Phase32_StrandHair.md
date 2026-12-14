# Phase 32 — Strand Hair

**Status:** 🎉 COMPLETE (closed 2026-12-11). Lane: `build`. Numbered 2026-12-11 on the lead's *"Number it next and we can start it"*.

## Outcome

A character's head hair, drawn as many thousands of real hairs, looks like real hair in a natural range of colours, and takes the Creator's hair colour.

## First human test

On the machine with Unreal. The agent renders; the lead looks. Pictures open one at a time at full size.

1. **Does it read as hair?** A head wearing the test hairstyle in dark brown: three quarters, back, and a close view of the side. Right looks like: single hairs, a soft band of light, depth at the roots. Wrong looks like: a plastic cap. The lead can say *"that is hair"* or *"too shiny, too even"*.
2. **Are the colours natural?** The same head in all seven articles.
3. **Does the colour control work?** The light article tinted dark brown, auburn and black, beside the articles of those colours.

- **Surface:** the library's own Unreal look view, taught to draw strands in step 1. RD-CMT-4 names it as the place to judge until Studio can draw what a phase adds. The light is the look view's, with shadows.
- **Can it show the thing judged?** Yes, probed. At the head view (0.36 m across 2048 px) one hair is about a third of a pixel, so that view judges the band of light and the locks. The close view is 0.10 m across, where a hair is about 1.2 px.
- **Extremes covered:** black, grey and the pale light article.
- **Studio comes after.** The platform's own strand phase adopts the master and shows it in Studio, on the Desktop and in the headset. That session is the doer; it is waiting for this delivery.

## In now

- A ninth master, `HairStrand`, built by the library's builder (step 1).
- Strands in the library's Unreal look view, in editor mode (step 1).
- Seven articles: `HairStrand_Natural` (pale, made to be tinted), `_Black`, `_DarkBrown`, `_Brown`, `_Auburn`, `_Blonde`, `_Grey` (one in step 1, the rest in step 2).
- `base_color_tint` and `roughness_bias` on every one (step 1).
- The article drawn sensibly in a USD viewer and in Blender (step 2).
- A thumbnail for each, on a lock of hair the library makes itself (step 3).
- The specs, the ledger row (M16) and the answer to the platform's asks (at the close).

## Not now

- The hair itself: the body's project makes it.
- Card hair, brows, lashes, stubble, body hair: unchanged.
- Pigment controls; MaterialX's or Blender's dedicated hair shaders.
- Strands in the packaged test runtime: the editor and a package build strands by different engine routes. A package refuses a strands job with a clear message.
- Fading: see D6.

## Decisions that bind

| Id | Decision | Why |
|---|---|---|
| D1 | A new token, **`HairStrand`**, beside `Hair`. | Unreal refuses a strand material that is not on its hair shading model; the card master is matte and default lit by the lead's ruling. One renderer needing a different graph is what masters are for. |
| D2 | Articles stay on **`open_pbr_surface`**: base colour, roughness, specular. No cut-out, no thin wall, no pictures. | Probed: a USD viewer draws the right colour. Decision of record 1 stands; no new shader kind. |
| D3 | Darker roots and small per-hair differences are **built into the master**, not article inputs. | No growth in the frozen Creator vocabulary. Every hairstyle gets them. Their strength is set in step 1 by looking. |
| D4 | **The tint colours strands**, as on cards: a multiply. `HairStrand_Natural` is the one to bind when a Creator picks a colour; the other six are ready-made colours. | Probed: the pale article tinted dark and the dark colour set directly gave the same picture by eye. |
| D5 | The master is **opaque**, hair shading, usable on strands, and takes the builder's skinned and instanced switches like the others. | The platform checks every master for those switches. |
| D6 | **Strand hair does not dissolve.** It is the one exception to *every master dissolves* (MasterSet §Object fade), and has no masked twin. A consumer shows or hides it. | Probed: Unreal 5.8 drew the hair whole at 2, 25, 50 and 75 % fade with a masked material. |
| D7 | The test hairstyle and head are passed to the look view **by path and never tracked**; their pictures stay out of git. | They are another project's and private. |

Carried: RD-SNB-2 (hair first, then one push; nothing pushed or served to Studio before the hair is done) · RD-CMT-4 (look judged in Unreal, never Blender) · RD-CMT-1 (the colour is the library's, the hair is not).

**My reading, to strike if wrong:** the lead's *"one hair material … really good"* that also serves strands (2026-09-28) is met by one strand **look** in any colour. It cannot be the same material as the cards: Unreal will not draw strands with it.

## Reuse check

- **Unreal gives** the hair shading (`Substrate Hair BSDF`), position along the hair, a random number per hair, and the strand renderer. We add only the colour maths.
- **The library gives** the builder, the look view, the assembler and the gate.
- **Custom, and why:** a small loader that hands hairs to Unreal in the look view. The engine's own importer is editor-only and makes asset files.

## Rides on

| Row | What rides it | The peer (opened) |
|---|---|---|
| 5 — object fade | Met, and diverged from: D6 | `build_masters.py` `fade_terms`, `build_fading`; `MatterRuntimeGameMode::ApplySetting` |
| 6 — masters inside 80 bytes a pixel | One hair BSDF; no coat, no second slab | `build_masters.py` `one_coat_front` |
| none — strands in the look view | New to this library. It follows the look view's job shape; the platform solved the same build in its own code | `drivers/unreal.py` `write_mesh`, `MatterRuntimeGameMode::LoadMesh` |

## Risk lane

**`build`.** No authorization, secret, migration or public edge is touched. Read against the tree:
- The **token set** is a control: every list in the build map must learn `HairStrand` or the gate refuses the articles.
- **`showcase.character_family`** stops on a name whose first word it does not know, so thumbnails fail until step 3.
- The **frozen pilot** does not include these articles.
- The other eight masters must draw as before: the builder only gains a function.

## Steps

| Step | What a person can do after it |
|---|---|
| **1 — Real hair in dark brown** | See the test head in strand hair, in Unreal, from the article itself (click 1), with the tint on the pale article (click 3's first picture). Articles: `_Natural`, `_DarkBrown`. |
| **2 — The natural range** | See all seven colours and the tint beside them (clicks 2 and 3), and open any of them in a USD viewer or Blender in the same colour. |
| **3 — Found in the library** | Browse the strand hairs by picture, each on a lock of hair. |

*At the close:* specs, ledger, the platform's answer; then the push and the Studio update the lead asked for (RD-SNB-2). The six new skins are then seen in Studio too.

## Build map

**Step 1**
- `unreal/MatterRuntime/Scripts/build_masters.py`: `build_strand`, called from `main`. Inputs: `base_color`, `base_color_tint`, `specular_roughness`, `roughness_bias`, `specular_weight`. Copy the probe's.
- `unreal/MatterRuntime`: the `HairStrands` plugin, the `HairStrandsCore` module, a strands loader, and a job format number of its own. Set the hair sampling as Studio has it (8 samples a pixel, compute raster off); the probe ran on the engine's defaults.
- The look view's ready check does not know strands: a strand material's **first use drew no hair** in the probe. Draw each once before capturing.
- `tools/parity/look.py` + `drivers/unreal.py`: take a head and a hairstyle by path; the three cameras.
- The token: `assemble_mtlx.py`, `recipe.schema.json`, `validate_material.py` (its conformance rule: no cut-out, no thin wall, tint present), `parity/job.py`, `JOB_FORMAT.md`.
- Two recipes through `/matter-generate`.

**Step 2**
- Five recipes. Starting colours, linear, all tried on strands but Brown and Blonde: Black `0.012 0.009 0.008` · DarkBrown `0.06 0.03 0.015` · Auburn `0.2 0.06 0.025` · Grey `0.4 0.39 0.37` · Natural `0.78 0.68 0.52` · Brown `0.14 0.07 0.035` · Blonde `0.55 0.38 0.2`.
- `blender/masters/build_masters.py` and `load_article.py`: the same numbers on Principled. `gen_asset_library.py`, `verify_asset_library.py`.
- `rig.py`, `build_scene.py`, `codec_ab.py`: `HairStrand` is not graded on a ball; its Unreal picture is the look view's.

**Step 3**
- `tools/thumbnails/showcase.py` (a `HairStrand` family), `subjects_blender.py` (the lock, made by script), `test_thumbnails.py`.
- The library pictures for the six new skins, and for every other character picture that still wears an old skin (research SNB, Pass 5, *Owed before the next snapshot*): made in this step, owed before the push. Relayed by the discovery session, which showed the lead the list, 2026-12-11. The character scene's sources are on the working drive, which must be mounted.

**Close**
- `MasterSet.md` (the row, the settings, D6's exception, the counts), `LCDSchema.md`, `MaterialXTemplate.md`, `Catalog.md`, `_Architecture.md`, Glossary, `PlatformDependencies.md` M16, and an answer section in the `STR` ask's doc.
- Learnings Unreal: strands ignore the opacity mask; the first use of a strand material draws nothing.
- **Runtime owed:** the pinned test runtime has no `HairStrand`. Publishing one is asked for with the push. *(Done 2026-12-14: `unreal-runtime-v12`.)*

**Tests:** the existing gate and unit tests, taught the new token, and one real look-view render. No new lane.

**For the platform, in the answer:** the token to add to its known masters and its build script's list; bind `HairStrand_Natural` where its tint row drives the colour; the master has no tiling or overlay inputs, so its missing-input warning will fire for those; D6.

## Findings

- **F1 — The library's builder makes a valid strand master.** Unreal reports the hair shading model and the strand usage flag, opaque, with no change to the other masters' code.
- **F2 — It draws and reads as hair:** 32,000 hairs on the test head, with a band of light, single hairs at the edge and colour through the locks. *By the agent's eye; the lead has not judged it.*
- **F3 — The look has room.** Roughness 0.2 is wet, 0.45 is flat, 0.3 sits between. Root shading and per-hair variation were faint at the strengths tried. These are step 1's levers; build them strong, then show.
- **F4 — The scalp shows at the crown and parting.** That is the hairstyle's density, not the material. It goes to the hair's maker, not into this phase.
- **F5 — A USD viewer draws plain OpenPBR strands in the right colour,** with a speckled highlight. The card `Hair_Natural` draws there too, flat.
- **F6 — The earlier claim that the library cannot draw strands** (SNB F-SNB-16) holds for today's runtime, and is a small addition to change.

**Evidence:** `~/Documents/Unreal/Probes/ML_StrandHair_Discovery/` on the machine with Unreal (`README.md` has every command and input; pictures in `out/` and `storm/`).

## Discovery Status

- **Passes:** 1 (2026-12-11): product docs, prior hair research and rulings, the platform's live strand phase read in place, engine source, and the probe above.
- **Open decisions:** none.
- **Not checked:** the headset, frame cost, Studio's lighting (the platform's); Blender on strands.

## Execution Log

| Step | Result | Next |
|---|---|---|
| 32.1 | ✅ Click 1 passed (below). `dc0f67a`. Pictures: `~/Documents/Unreal/Probes/ML_StrandHair_Phase32/click1/show/` on the machine with Unreal (private head, never tracked). The tint is exact (32.2's measure). | 32.2 |
| 32.2 | ✅ Clicks 2 and 3 passed (below). All seven articles; Blender's library carries them. Pictures: `…/ML_StrandHair_Phase32/range/show/show_3_range.png` and `show_4_tints.png`. The pale article tinted auburn, black and dark brown differs from those articles by 0.8 to 0.9 of 255 a pixel, which is what one article drawn twice differs by (0.85); dark brown against brown is 3.5. *(`dc0f67a`'s message says 0.01: that was a signed mean, which cancels.)* On the real strands, a USD viewer (Storm) and Blender draw DarkBrown, Auburn and Natural in the right colours (`…/others/`). | 32.3 |
| 32.3 | ✅ Passed (below). Each of the seven has its two library pictures, on a hanging lock of 14,000 hairs made by script (`subjects_blender.lock`). Picture: `…/ML_StrandHair_Phase32/show_5_library.png`. Every other library picture is remade too, the six new skins and all the character pictures included: 123 articles, all fresh. | The close |

- **Library pictures, the lead, 2026-12-11:** *"The library pictures look good."* The drive was mounted the same turn.
- **Found in 32.3:** the thumbnails' box was bevelled before its faces agreed on which side is out, so its corners flared. Fixed; the glass block in the gem pictures had the same torn corners.
- **Every library picture made before this phase is now stale:** 32.2 touched the Blender masters and 32.3 the thumbnail scene, and both are in each picture's record, so all were remade (20 minutes).

- **Click 1, the lead, 2026-12-11:** *"It might be the strand controls, but it looks thin especially at certain angles, otherwise it looks like hair"*. My reading: the material passes.
- **F4 settled: the thinness is the number of hairs.** The test hairstyle has 32,000 hairs, 90 µm at the root to 26 µm at the tip. Same material, same two angles: at 1.5 times the width skin still shows at the crown and the fringe's end; at 96,000 hairs (about a real head's) it is gone but for a trace at the crown and the thinnest ends. **For the hair's maker: about three times as many hairs, not thicker ones.** The cost of 96,000 in the headset is unmeasured; it goes in the platform's answer. Picture: `…/ML_StrandHair_Phase32/thin/show_thin.png`.
- **Clicks 2 and 3, the lead, 2026-12-11, shown the seven colours and the three tints:** *"All look good to me"*. My reading: the pale article keeps its slightly cool colour, which was put to the lead beside the pictures.
- **Deviation:** the strand view is its own tool, `tools/parity/strands.py`, not a mode of `look.py`: it shares the light and nothing of the cast.
- **Found:** strand hair needs every light to cast shadows. Unreal works out how deep a light reaches into hair only for a light that does; the probe's grey haze was the fill and the rim. It goes to the platform in the answer, and to Learnings Unreal at the close.
- **Gate, 2026-12-11, after 32.3, the drive mounted:** 19 of 19 lanes pass. `tool_tests` had been red for a second reason the missing drive hid: `test_gen_skin_shine.py` read four skin pictures removed with the old skins (`63a0fe7`). It now says there is nothing to check while all four are gone.
- **The other eight masters draw as before.** The same scenes on a build of the sources from before this phase and on today's: 12 of 14 articles are the same bit for bit, card hair among them. Marble and Skin III, both on Subsurface, differ by what two runs of the old build differ by (0.27 and 0.07 of 255). The comparison was at 512 px in editor mode.
- **Seen in the remade pictures, not this phase's:** `Hair_DarkBrown`, the card article from Phase07, reads as a plastic cap, as in the last published snapshot. Skin III is greyer than II in its measured tone, so it reads paler beside it, though it is darker.

- **CLOSE — DONE 2026-12-11** (with Phase33, the lead: *"close both"*). Specs, Glossary, Learnings U25–U27, CoreMechanisms row 7, M16 and the platform's answer written. `MaterialXTemplate`, `Catalog` and `_Architecture` name no list of masters, so nothing changed there. **Owed:** a new pinned test runtime carrying `HairStrand`, on the lead's word.
