# Research — Skin and hair on the new body: what the library must do (2026-12-11)

**Mnemonic:** `SNB` (`F-SNB-n` findings, `Q-SNB-n` questions, `RD-SNB-n` rulings).
**Asked by:** the lead, 2026-12-11: *"can you look into what Matter Library needs to do so we can make the skin and hair look good... we also need to pull all old skin from the library... it is ugle and not the right UV anymore so clean new files please"*.
**Mode:** a design landscape with one audit pass (Pass 1). It commits to nothing.
**Read at:** this repo at origin `9d92239` (this checkout was 42 commits behind). The neighbours were read at their origins the same day. They are private, so only needs are written here.
**Answers, as the library's reading:** [`261211_R_PlatformStrandHairAsks.md`](261211_R_PlatformStrandHairAsks.md) (`STR`), [`261114_R_PlatformCharacterCleanupAsks.md`](261114_R_PlatformCharacterCleanupAsks.md) (`PCC`), [`261117_R_PlatformSkinMakingAsks.md`](261117_R_PlatformSkinMakingAsks.md) (`SMK`).

## Short answer

1. **Old skin out, clean skin in: done 2026-12-11** (Pass 5). All 31 old skins are deleted; six new ones carry the tones I to VI, with no pictures.
2. **Hair: one new strand master and its first articles.** The platform draws strands already and waits on us for the look.
3. **Skin that looks real needs six pictures per map,** one per map tile of the new body. The library cannot name those today, and nobody has made shippable ones.

Step 1 removes the ugliness. It does not make skin look real: clean skin reads as a mannequin.

## Pass 1 — What is wrong on the new body today (audit)

- **F-SNB-1 — The old pictures cannot fit.** The new body's map is six UDIM tiles: 1001 head, 1002 torso, 1003 arms, 1004 hands, 1005 legs and feet, 1006 nails. Each old skin is one square picture drawn for MakeHuman's layout, so it repeats in every tile and lands nowhere right.
- **F-SNB-2 — The pores draw as scars.** The pore tile is 1 cm of skin. One map unit on the new body covers 0.49 m (head) to 1.15 m (torso), and the binding sets no `uv_scale`. The furrows draw about 49 to 115 times too large. One `uv_scale` cannot fix it, because each tile needs its own.
- **F-SNB-3 — At true size the pores do not show** in the head-and-shoulders view. A clean skin loses nothing visible there by having no pore tile.
- **F-SNB-4 — The body takes real maps well.** With a reference skin on the six tiles, the lips, cheeks, hands and nails all land. The layout is ready; the library is not.

*How it was seen:* a Cycles probe, [`261211_R_SkinAndHairOnTheNewBody_probe.py`](261211_R_SkinAndHairOnTheNewBody_probe.py), three skins on one dressed character. It approximates the articles in Blender; it is not a Studio or Unreal look verdict (RD-CMT-4). The pictures stay out of this public repo, since the character and the reference skin are not the library's.

## Pass 2 — Pulling the old skin

- **F-SNB-5 — 31 skins are on disk:**

| Skins | Count | Proposed |
|---|---|---|
| `Skin_Fitzpatrick I–VI` | 6 | **remake clean, same names** |
| `Skin2_*`, `Skin3_*` | 12 | delete (Q-PCC-1) |
| `Skin_*_Synth*` | 12 | delete (Q-PCC-2) |
| `Skin_Tone34` | 1 | delete (Q-SNB-1) |

- **F-SNB-6 — The six names must survive.** The platform refuses a whole asset that names a missing article. 316 files on the machine with Unreal name `Skin_FitzpatrickII`, the new character among them. Its tone control also looks for these names. Remaking in place is how the tones were changed before (Phase21).
- **F-SNB-7 — What a clean skin is:** the measured tone, roughness, scatter and fuzz, as numbers. No `fits`, no pictures, no pore tile, so it is right on any body. It takes `Skin_Tone34`'s corrected scatter (radius halved, anisotropy 0), which the lead asked for on 2026-11-02.
- **F-SNB-8 — What else the removal touches:**
  - the six `Lips_Fitzpatrick*` read the old skin pictures: give them their tone alone, or delete them;
  - the 39 pictures in `textures/fit/makehuman/skin/`, and their provenance;
  - the rig's character scene and the thumbnail subjects, which wear a skin on the MakeHuman body; the thumbnail tests, which name `Skin2` and `Skin3`;
  - the wish list, the catalog, the Blender asset file and the specs that cite these names;
  - `Nail_Tone34`, which pairs with `Skin_Tone34`.
- **F-SNB-9 — Keep the makers.** The skin generators, the completed phases and their research stay (Q-SMK-2). Git keeps every deleted picture.
- **F-SNB-10 — The cost:** characters on the old body turn plain too, and the files naming a deleted skin stop opening until rebound: 26 local files name `Skin_Tone34`, 3 name `Skin2` or `Skin3`.
- **F-SNB-11 — The makeup pieces are drawn for the old layout** (`fits: MakeHuman_Body_v01`). They do not work on the new body. They are not skin, so they stay until asked.

## Pass 3 — Strand hair (the library's reading of `STR`)

- **F-SNB-12 — The geometry is ready.** The test hairstyles are 32,000 hairs with real widths, and carry no material, by agreement, until ours exists.
- **F-SNB-13 — The probe's strands read as hair** once a hair shader is on them: highlight, depth, light through. That look cannot come from the card `Hair` master, which is matte and default lit.
- **F-SNB-14 — Unreal has what is needed:** a hair shading input set (base colour, scatter, specular, roughness, backlit) and per-strand attributes (position along the hair, a random seed). The platform's stand-in already builds a strand-usable material by script with the same calls our builder uses.

| Ask | The library's answer, proposed |
|---|---|
| Q-STR-1 master | **Yes.** A ninth master, `HairStrand`: Hair shading model, used with hair strands, opaque. Roots darker than tips and a small per-hair variation are built in, because an even colour reads as plastic. |
| Q-STR-2 articles | **One light article plus a natural range** (black, dark brown, brown, auburn, blonde, grey), so hair looks right with no tint set. |
| Q-STR-3 tint | **Yes, `base_color_tint`,** a multiply as on cards. It only darkens, so a Creator wanting any colour starts from the light article. Pigment controls come later if wanted. |
| Q-STR-4 USD viewers | **Stay on `open_pbr_surface`:** the same colour and roughness, so a viewer draws sensible hair and the catalog and gate need no new shader kind. MaterialX 1.39.5's own hair shader (`chiang_hair_bsdf`) is the later option. Not tested: how Storm draws the curves. |

- **F-SNB-15 — Hair colour needs its own calibration.** The probe's dark brown input rendered blonde in Blender's hair shader (cause not established). Card colours cannot be copied over; each colour is judged on strands.
- **F-SNB-16 — The rig cannot draw strands.** The library's Unreal runtime has no strand hair. The first look verdict is Studio's.

## Pass 4 — Skin that looks real

- **F-SNB-17 — The library has no way to name six pictures.** No spec, recipe or master mentions UDIM.

| Way | For | Against |
|---|---|---|
| **One article, files named `<UDIM>`** (recommended) | One name per skin; the tone control keeps working; standard in USD, MaterialX and Blender | The platform must split the body by tile and load six pictures per map |
| Six articles per skin, one per tile | May work with the platform's per-part bindings as they are (not tested) | Six names for one skin; every picker and tone control must move all six |
| One packed picture | Simple to load | Throws away the sharpness the layout was made for |

- **F-SNB-18 — The pictures are the long pole.** Nobody has a shippable skin for the new layout. The lead parked skin making on 2026-11-17: *"we cannot make progress on skins until we are sure we have a fully complete, high fidelity mesh"*. The carrier can be built and proven now with the local reference skin, without making one.
- **F-SNB-19 — The maker can probably be carried over.** The pigment generator paints melanin and blood on the body's surface in 3D, not in the flat picture. Its region masks belong to the old body and need moving. Not tried.

## Pass 5 — The old skins removed (2026-12-11, lead-directed, `/quick-fix`)

- **The lead, on Pass 2's plan to keep six names:** RD-SNB-1 below. Pass 2's table is overtaken: all 31 are old, so all 31 went.
- **Gone, 118 files:** 31 skins and the six `Lips_Fitzpatrick*` (the new body wears its lips in its skin) with their 37 recipes, 39 pictures, and five provenance files.
- **New, written from the measured tones:** `Skin_FitzpatrickI` … `VI`, status `draft`. The names are the library's ordinary grammar for a toned skin, and the new character already asks for one of them. `base_color_map` is declared and empty, ready for the new body's pictures.
- **Kept:** `Lips_Natural`, every `Nail_*` (`Nail_Tone34` included), the makeup pieces, the eyes, the pore tile (no article uses it now), and the maker scripts. A maker for the old body no longer finds its old pictures; git holds them.
- **Seen:** all six on the new body in Blender, from the library's own asset file; Storm and Blender agree on `Skin_FitzpatrickII` (mean ΔE2000 1.49). **Not seen:** Unreal, Studio.
- **Checked:** the gate, less its hour-long compression lane: the same 17 lanes pass as before the change. `tool_tests` is red before and after for one test that needs a drive that was not mounted.
- **Owed before the next snapshot:** thumbnails for the six skins and for every character picture that wears one.

## Proposed work, in order

1. ~~**Clean skins** (`/quick-fix`)~~ Done: Pass 5.
2. ~~**Strand Hair**~~ Done: Phase32, 2026-12-11. Its step 3 also made the library pictures Pass 5 owed.
3. **Skin on Six Tiles**: the article and the proof are done (Phase33, 2026-12-11: `Skin_Neutral`, and the local reference skin worn in Studio on a packed map). Six tiles on one body is the platform's, P38; an article naming its pictures `<UDIM>` is still open.
4. **Skins for the New Body** (a phase, here or in the body's own project): waits on Q-SNB-2.
5. **Old-body skin makers** (`/quick-fix`, no rush): keep them, since the new skins will want their method, but make them refuse to run for the old body, or a run puts old pictures back. Proposed to the lead 2026-12-11.
6. **Eyes for the New Body:** new eye materials, likely from the temporary pictures (RD-SNB-2, Q-SNB-4). Its place in the order is the lead's.

## Resolved

*The lead, 2026-12-11:* the old skins leave the library and clean files replace them (the ask above). It supersedes R-SMK-4 (*"the skins the platform uses now stay in use"*) and R-PCC-2, and answers Q-PCC-1 and Q-PCC-2 yes.

- **RD-SNB-1 — Every old skin is removed, `Skin_Tone34` included; the base mesh moves to the new body; no legacy to protect.** The lead, 2026-12-11: *"I don;t want to use the old skins... I said I want them gone - removed. yes Tone34 too... we are moving our base mesh to the new one with new UVs. no legacy so we are fine"*. It answers Q-SNB-1.
- **RD-SNB-2 — Hair runs next; then everything is updated and pushed together; the ten `Eye_Synth*` go; new eye materials will be needed.** The lead, 2026-12-11: *"go ahead and do hair first and then we will update and push all. Yes on eyes, we will need new eye materials also likely from our temp images"*. The ten eyes, their recipes, pictures and provenance were removed the same day (31 files; it answers Q-SNB-3 and Q-PCC-3). `Eye_Natural`, `Eye_Green` and the eye parts stay until new ones replace them. **Nothing is pushed or served to Studio before the hair is done.**

## Open questions

| Id | Question | Recommendation |
|---|---|---|
| **Q-SNB-2** | Is the new mesh complete enough to start making skins, and who makes them: this library or the body's own project? | Start after *Skin on Six Tiles*; the method can live where the body is. |
| ~~**Q-SNB-4**~~ | ~~Which pictures are the *"temp images"* the new eyes come from? The new character carries one stand-in eye picture of its own; that is the likely meaning, not confirmed.~~ | **Answered 2026-12-14:** the Genesis 9 pictures, as the known-good test set; ruled in [`261214_R_WhereWeStand.md`](261214_R_WhereWeStand.md) RD-WWS-1. |

## Status

- **Passes:** 5, all 2026-12-11.
- **Direction, updated 2026-12-15** — Phase32 and Phase33 closed and pushed 2026-12-11. The [skin-making reply](261117_R_PlatformSkinMakingAsks.md) revisits Q-SNB-2 and the [long-hair comparison](261215_R_Spike_LongHairBands.md) tests a new use of the strand material.
- **Ledger:** P37 (the new skins), M16 (strand hair), M17 (the retired skins).
- **Not run:** any Unreal or Studio look; how Storm draws strands; six articles per skin in the platform.
- **▶ Next** — [Materials in use](261215_R_MaterialsInUse.md) follows the known-good comparison requested in [RD-WWS-1](261214_R_WhereWeStand.md) and undertaken in [Phase34](../Phases/Complete/Phase34_KnownGoodMaterialsOnTheNewBody.md). New eyes and skin pictures for the new body remain open.
