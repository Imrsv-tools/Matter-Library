# Phase 33 — A Skin That Wears Pictures

**Status:** 🎉 COMPLETE (closed 2026-12-11). Opened from Issue #9 and the lead's order the same day, given in Phase32's session.

## Outcome

The lead picks the test skin in Studio's own material list, it loads on the new body with all its pictures, and it looks like skin.

**The lead's order, 2026-12-11, as a note:** add the Genesis 9 test skin, with every layer it takes to look as good as possible; we are still testing, and this has held us back; the point is proof that we can make a good skin material look correct in Studio.

## First human test

1. **In the library's Unreal view** (agent renders, the lead looks): the new body's face at three quarters, the face close, and a hand, wearing the test skin with every layer. Beside it, today's plain skin. Right: pores, uneven colour, soft light at the ears and nose, gloss that breaks up. Wrong: plastic, wax, a mannequin.
2. **In Studio, the lead picks the skin and it loads.** *"I need to be able to select and load that skin in Studio please"* (the lead, 2026-12-11). He opens the new character, picks the test skin in the list, and the whole body takes it, every layer, with nothing bound by hand. My reading: this is his word to serve **this skin** to Studio, so it lifts RD-SNB-2's hold for it; the strand hairs in the same working tree go along. It is not his word to push.

## In now

- **A skin the lead can pick and load in Studio by name** (D4), on the whole new body in one act.
- Under it, one skin article, neutral in tone, whose look comes from the pictures bound to it: the same article on all six face groups (tiles 1001 to 1006), a different set of pictures on each.
- Five pictures a tile: colour, normal, roughness, cavity or specular, scatter. Each optional and neutral when absent; colour alone must give a usable skin.
- The Genesis 9 set carried onto the new body's tiles, on this machine only.
- Tuned until it looks right in Unreal, then in Studio.
- The answer Issue #9 asks for: the article's identity, its inputs, colour spaces and defaults, a small USD binding example, and a check with a generated picture.

## Not now

- Our own skin pictures for the new body (waits on Q-SNB-2). One article that names six tiles itself (`<UDIM>`, F-SNB-17), unless the first risk below shows Studio needs it.

## Decisions that bind

| Id | Decision | Why |
|---|---|---|
| D1 | **The Genesis 9 pictures, anything baked from them and any preview stay on the machine and out of git.** They sit in a git-ignored folder in the working tree, so the library, the Unreal view and Studio all use them. | They are licensed to us, not ours to publish, and this repo is public. Issue #9 asks for the same. Nothing the lead wants to see needs them on GitHub. |
| D2 | The article's own base colour is 1, 1, 1 with a neutral tint. | The six plain skins already take a picture, but multiply it by their tone, so a real skin picture comes out far too dark. |
| D4 | **The skin is an entry a person picks, with its pictures already on it**, not only an article waiting for pictures. | The lead's order above. An article with empty inputs would load as a plain white body. |
| D5 | **The pickable skin is one article with one picture a layer: the six tiles packed into one 8192 square, worn by a copy of the character whose `st` is packed the same way.** (execute, 2026-12-11; replaces *"the same article on all six face groups"* for this entry) | It is the only one of the Brief's ways that works in Studio today (F3). The head keeps 4096 px, the source pictures' own size. It is a bridge for the test, not a layout to author for. |
| D6 | **A second, tracked article with the same inputs empty answers Issue #9:** one article, a picture a layer supplied at each binding. | It is what six face groups will take once the platform imports them. |
| D3 | The look is judged in Unreal and Studio, never Blender (RD-CMT-4). | |

## Reuse check

- **The Unreal Subsurface master already has** `base_color_map_tex`, `roughness_map_tex`, `normal_map_tex`, `cavity_map_tex` and `scatter_map_tex`, neutral by default (Phase22), and the driver binds them. So do the Blender and Storm paths.
- **The gap is the article:** the assembler gives a shine input only to an article with its own map and a `fits`. It needs the same inputs declared empty, supplied at binding, as `base_color_map` already is.
- **The look view:** `tools/parity/strands.py` draws the new body in Unreal; it needs the body split into its six tiles, with its real UVs.

## Risks to check first

- **The roughness input is an offset around 0.5, not an absolute value** (LCDSchema §Shine maps), and the cavity input only multiplies the highlight down. The Genesis 9 files are absolute: convert them, or the gloss is wrong.
- **The normal map must be re-based** into the new body's tangents. It cannot be copied across as a colour.
- **The scatter picture** is a colour in the source and a single reach in our master: decide what carries over by looking.
- **How does one pick reach six tiles? Settle this FIRST; it decides the article's shape.** Read, at origin, how Studio applies a picked material to a body with six face groups, and whether its loader can take a picture per tile (`<UDIM>`) or only one. The ways, to try in this order: one article naming six tiles (F-SNB-17's recommendation, then *not now* below is in scope); six articles picked as one; six bindings the character file already carries, with the pick swapping them.
- **Are the pictures served?** `serve_to_stage.py` must carry git-ignored pictures to Studio, and the snapshot and release builders must refuse them, so the entry can never be published by accident. Test both.
- **Does Studio bind the four other inputs per face group?** Read the platform's code at origin before promising it; what is missing is an ask on the ledger, with the article ready.
- A colour picture on the Subsurface master scatters its own colour only when `subsurface_color` follows the base (F-P09-5).

## Steps

| Step | What a person can do after it |
|---|---|
| **33.1 — The face in Unreal** | See the new body's head wearing the real colour picture on the new article, then with each layer added, beside the plain skin (click 1) |
| **33.2 — The whole body** | See all six tiles with every layer, tuned |
| **33.3 — In Studio** | Pick the test skin in Studio and see the whole body wear it (click 2); Issue #9 answered |

## Rides on

| Row | What rides it | The peer |
|---|---|---|
| 3, 4 — a skin from pictures, served with its layers | The layers and how the master reads them | `docs/specs/Authoring/SkinMaps.md`; `gen_skin_shine.py` |

## Findings

- **F1 — Every layer exists locally:** colour, normal, roughness, specular and scatter for head, body, legs and arms; nails have no normal. Only the colour is on the new body's tiles.
- **F2 — Local inputs and paths:** `~/Documents/Unreal/Probes/ML_Gen9Skin/README.md` on the machine with Unreal.

- **F3 — How one pick reaches six tiles (read in the platform's code, 2026-12-11).** Studio's skin pick binds the body and each of its face groups in one act, all five pictures have a slot, and a picture named in the article itself is used. But an imported character's face groups are not turned into library materials (the platform has this open), no loader reads `<UDIM>`, and a name per tile has no group pick. So six of anything fails today; one article on one square works.
- **F4 — The source encodings, measured:** the normal map is +Y up (its curl is 2 to 3 times smaller read that way), as ours is; roughness and specular are single-channel and absolute.

## Order with Phase32

Phase32's close and the one push (RD-SNB-2) waited for this skin, at the lead's order; both closed together. The old card `Hair_DarkBrown` question stands open there.

## Execution Log

Run 1 (`ML_P33_E1`, 2026-12-11), from `7c409b6`; gate green at the start.

| Step | Result | Next |
|---|---|---|
| **33.1** | ✅ built: five layers carried onto the body, drawn in the Unreal look view beside the plain skin. Pictures: `ML_Gen9Skin/look2/`, with the plain skin in `look1/` (local). | shown with 33.3 |
| **33.2** | ✅ built: all six tiles, every layer, no seam at neck, shoulder or wrist. Seen: the head, shoulders, a hand and a forearm. Legs and feet not looked at. | — |
| **33.3** | ✅ click 2 passed (below). The skin is in Studio's list with its own thumbnail; the pick was made through Studio's service, saved, reopened and drawn in Studio with all five pictures at 8192. `Skin_Neutral` answers Issue #9 (SkinMaps §A skin that wears your pictures); **the reply on the issue goes out with the push**. | the close |

**Click 2, the lead in Studio, 2026-12-11:** *"Looks right"*. My reading: it passes click 1 too, the same skin judged on the stronger surface; legs and feet were not part of it.

**What he was shown:** composition `Skin_Test`, character `Fwhite_Gen9Skin` in the plain skin, lit in the old look-dev scene. Pick *Skin_Genesis9_Clean_Base*.

- **F5 — The colour pictures already on the machine do not fit today's character.** They were made for an earlier version of its map: the arms, part of the head and the nails moved since. Everything here was carried again onto the character's own map. The body project should remake theirs.
- **F6 — Their colour is dark for an albedo;** it is lifted by 1.42, 1.34, 1.27 (linear). Their specular map became the cavity map by its local contrast only. Their scatter colour is not used: our master takes a reach, so the scatter map is the body's measured thinness.
- **F7 — The test character has no hair.** Studio draws strand hair in its missing-material magenta until it has the library's strand master (Phase32's, a platform step).
- **Deviation from the Brief:** D5, one packed square in place of one article on six face groups. The skin fits only the test character, not the body's normal map.
- **Left on the machine:** `MatterLibrary/local/` (git-ignored), the character and the composition above, the makers and pictures in the probe folder. No Studio or Stage left running.

- **CLOSE — DONE 2026-12-11** (with Phase32, the lead: *"close both"*).

| Open thread | Disposition |
|---|---|
| Six face groups on one body; a skin whose pictures are named per tile | an addition, the platform's first: P38 |
| The source's scatter colour | ruled out: the master takes a reach (F6) |
| The test skin's legs and feet | not looked at; told to the lead before the close |
| Hair on the test character (F7) | the platform adopts `HairStrand` (M16) |
