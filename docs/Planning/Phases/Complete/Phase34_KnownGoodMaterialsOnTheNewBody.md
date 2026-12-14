# Phase 34 — Known-Good Materials on the New Body

**Status:** 🎉 COMPLETE (closed 2026-12-14), **short of its Outcome**: eyes, mouth and lashes are right in Studio; the nails' colour and material are right and their size is not; the brows are wrong; the hair is not drawn there yet. Each fault has an owner (Execution Log). Lane: `build`.

**Numbered 2026-12-14.** The lead opened it without naming a number (*"push and open discovery"*, RD-WWS-3). It takes the next unused one: 34.

**Seed, audited below:** [`../Research/261214_R_WhereWeStand.md`](../../Research/261214_R_WhereWeStand.md) Pass 4 (F-WWS-12 … 16, RD-WWS-1 … 3).

## Outcome

Every part of the new character (skin, eyes, nails, teeth, hair) wears a material known to look good, and looks as good in Studio as that material does in its home tool; then the library's own eyes and skins can be made and trusted.

**The lead's ruling, as a note** (RD-WWS-1, 2026-12-14): the meshes are here. Genesis 9 materials are used because they are known to look good. The library's masters do not look good yet and Studio does not draw them correctly. So the chain for nails, eyes, skin and hair is proven with known-good materials first; synthetic eyes and other makes come after.

**Two limits found by discovery, written here so the Outcome is read honestly:**
- **The mouth has no known-good material that fits** (F-P34-4). Teeth, gums and tongue keep the library's own and are judged beside the rest.
- **The home tool is not on this machine** (only its content library was found; not searched further). The reference is the lead's knowledge of the material and the source picture beside the result, as in Phase33.

## First human test

Both clicks are on the new character's test copy that wears the Genesis 9 skin.

1. **In the library's Unreal view** (the agent renders, the lead looks). One picture, three panels, each named:
   - *today*: the eye as the view draws it now, in plain colours;
   - *result* (the judged one): the eye wearing the Genesis 9 picture through the library's article;
   - *source*: the Genesis 9 eye picture itself, flat.
   - **Camera:** 0.06 m across, 1536 px wide, three quarters from the key light's side. The iris is 11.4 mm, so about 290 px; an iris fibre of 0.1 mm is about 2.5 px.
   - **Right:** a wet, bright eye. The iris pattern reads, the white is white with its veins, the highlight is small and sharp. **Wrong:** dark, grey, matte or plastic.
   - **What the lead can say afterwards:** *"the eye is right in our own Unreal view"*, or *"it is dark here too"*. That sentence decides whose fault the dark eye is.
   - **Extremes:** one eye holds the near-white (the sclera), the near-black (the pupil) and the mirror (the wet highlight). A second, pale eye picture from the set is drawn beside the brown one.
2. **In Studio** (the lead looks). He opens the test composition, and looks at the eyes, the nails and the mouth beside the skin, close and at arm's length.
   - **What he can say afterwards:** for each part, *"right"*, or what is wrong with it. The phase ends when each part is right or its fault has a named owner.
   - The dark eye is expected to fail here the first time (F-P34-6). That is the point of the click.

## In now / not now

**In now:**
- The eyes, judged with the Genesis 9 picture in the library's Unreal view and in Studio (34.1, 34.2).
- A pickable local test eye, with its picture and its normal map, as the test skin is (34.1).
- The dark eye isolated: the same eye, the same master, drawn in the library's own Unreal runtime and in Studio (34.2).
- The nails wearing the Genesis 9 nail pictures, carried onto the nail mesh's own layout (34.3).
- The mouth, lashes and brows seen beside the known-good parts, and their faults named (34.4).
- Fixes to the library's own eye and nail articles, and to a master input where one part needs it (the step that finds it).

**Not now:**
- **A rebuild of the Subsurface master.** The platform's skin phase is weighing it for the skin, and its asks doc is expected. It is one decision for skin and eyes together, so it is not taken here. *It will consume from this phase:* the eye's measured look as one more case to hold.
- **The skin itself, its glow and its reach.** The platform's skin phase.
- **Synthetic eyes; the library's own skins for the new body** (RD-WWS-1). *They will consume:* the eye article's proven values and the look view that draws every part.
- **A cornea shell and Unreal's own eye shading** (the planned `Eye` master; `MasterSet.md`, Learnings Unreal U12). The new eye has no cornea mesh (F-P34-2).
- **A Genesis 9 mouth.** It does not fit (F-P34-4).
- **Six map tiles on one body:** the platform's, ledger P38.
- **Makeup pieces on the new body.**

## The reuse check

*What the stack already provides:*
- **The eye article and its picture input exist.** `Eye_Natural` takes a picture supplied by the mesh, and its scatter colour follows the picture (`LCDSchema.md` §Base colour map; Phase09). The new character already binds it that way (F-P34-1).
- **The Subsurface master already takes** a colour, roughness, normal, cavity and scatter picture, neutral when absent (Phase22, Phase33).
- **A local test article is a solved problem** (`CoreMechanisms.md` row 8).
- **Carrying Genesis 9 pictures onto the new body's layout is done once** (Phase33's makers, local).
- **The Unreal look view draws this body** (row 7; Phase33's local view for the six tiles).

*The gaps, each the smallest thing that closes it:*
- The look view draws the eyes as plain colours and leaves nails, teeth, lashes and brows out. It must bind each part's article with its picture.
- No eye or nail article carries a Genesis 9 picture of its own, so nothing can be picked in Studio.

No new layer is proposed.

## Decisions that bind

| Id | Decision | From |
|---|---|---|
| RD-WWS-1 | Genesis 9 materials are the known-good test set for the whole chain; the library's own eyes and skins come after. | the lead, 2026-12-14 |
| RD-WWS-2 | The dark eye in Studio is no longer parked. | the lead, 2026-12-14: *"lift the dark eye"* |
| RD-CMT-4 | A character material's look is judged in Studio, and before that in the library's Unreal look view. Never in Blender. | the lead, 2026-10-27 |
| Phase33 D1 | Genesis 9 pictures, anything made from them and any preview stay on the machine and out of git. | Phase33 |
| Phase33 D4 | A test material is an entry a person picks, with its pictures already on it. | the lead, 2026-12-11, for the skin; followed here for eyes and nails as the same shape |
| RD-P34-1 | **The split with the platform's skin phase.** This phase: eyes, nails, mouth, lashes on the library's side, and the dark eye isolated in the library's runtime. That phase: the skin, the glow, the Subsurface master's rebuild, and everything inside Studio. A fault found in Studio is handed over with its pictures and its job. | discovery, 2026-12-14. **Agreed by that phase's live session the same day:** it plans no test or change on the eye, nail or mouth before this phase's first sitting, and has recorded the split and the lifted dark eye on its side. |
| RD-P34-2 | **The mouth keeps the library's own materials** and is judged as it is. | discovery; F-P34-4. *Unless the lead says otherwise.* |
| RD-P34-3 | **The reference panel is the source picture**, with the lead's own knowledge of the material. No render from the home tool is made. | discovery; Phase33's precedent. *Unless the lead says otherwise.* |

## Risk lane

**`build`.** Checked against the tree:

- **No public edge, no release, no contract change.** Every new article is local (`MatterLibrary/local/`, git-ignored). The publishers enumerate `MatterLibrary/materials/` and name no local path (`build_snapshot.py`, `stage_release.py`, `freeze_release.py`, grepped 2026-12-14).
- **A new name shape:** `Eye_Genesis9_…` and `Nail_Genesis9_…` follow the grammar of `Skin_Genesis9_…`. The platform's Eyes and Nails windows list cards by those name prefixes (read in the platform's own finding, not in its code).
- **If a master changes** (`unreal/MatterRuntime/Scripts/build_masters.py`), a new test runtime is owed, and the platform rebuilds its masters. That file is shared with the platform's skin phase: message its session before the edit (RD-P34-1).
- **A control that reads differently today:** `library/parity` is a link onto the working drive, which was **not mounted** on 2026-12-14. Until it is, `run_all.py`'s `tool_tests` is red for that reason alone. The baseline is taken with the drive mounted.
- **Not verified, for execute's first act:** that row 8's own test still passes with two more local articles.

## Step list

| Step | What a person can do after it |
|---|---|
| **34.1 — The eye in the library's Unreal view** | See the new character's eye, close, wearing the Genesis 9 picture through the library's article, beside today's plain eye and the source picture (click 1). A local test eye exists with its colour and normal pictures. |
| **34.2 — The eye in Studio** | Pick the test eye in Studio and look at it on the character (click 2, the eyes). The dark eye has a named owner: the library's article or master, fixed here, or Studio's, handed over with the same job's two pictures. |
| **34.3 — The nails** | See the nails wearing the Genesis 9 nail pictures, in the library's view and then in Studio (click 2, the nails). |
| **34.4 — The whole head and the hands, together** | Look at eyes, nails, mouth, lashes, brows, skin and hair on one character in Studio, and say for each *right* or what is wrong (click 2, the rest). Each fault has an owner on the ledger. |

**Reconciled against the test:** click 1 is reached by 34.1 alone, on the test character. Click 2's eyes need 34.2; its nails 34.3; its last look 34.4. Every *In now* bullet names its step.

**The doers:**
- The agent renders the look view. It needs the Unreal editor on the machine with Unreal and the machine's turn for a GPU job (`LOCAL_DELTAS.md` §Two machines).
- The agent serves the local articles to Studio and opens the composition; the lead looks.
- The working drive is mounted by the lead before the baseline.

## Compact build map

- **34.1**
  - The look view: bind each eye mesh's article with its picture, where today it gives plain colours. Peer: `tools/parity/strands.py` (`EYES`, line 45; `head_meshes`, line 59) and Phase33's local view, which binds an article with pictures on this body.
  - A local article `Eye_Genesis9_Clean_Base_s001_v01`: `Eye_Natural`'s values, its own colour picture, the set's normal map. Peer: `Skin_Genesis9` in `MatterLibrary/local/`; `serve_to_stage.local_entries` (line 115).
  - The picture's encodings are read before use (colour space; the normal's green direction), as Phase33 F4 did for the skin.
  - Smoke: one look-view job, three panels composed into one labelled picture.
- **34.2**
  - `uv run tools/releases/serve_to_stage.py --no-restart`, then the pick through Studio's service, as Phase33 33.3.
  - The isolation: the same eye job in the library's runtime and in Studio. Known going in: the picture, the UVs, the file and the record sent were each measured right in October; the cause inside Studio's renderer was never located (the platform's report, read 2026-12-14).
  - One hypothesis to test first, not a finding: the eye is the Subsurface article that also carries a clear coat (0.5).
- **34.3**
  - Carry the Genesis 9 nail colour and roughness onto the nail tile with Phase33's maker; the set's nail normal is a detail picture and is re-based or left out.
  - A local `Nail_Genesis9_…` article. `Nail_Natural` is on Opaque and declares no picture; the per-tone nails are on Subsurface. Which master the test nail uses is decided by looking.
- **34.4**
  - No build. The look, the list of faults, the ledger rows, and the research doc's footer reconciled.
- **Tests:** the existing gate, baselined before the first edit; the row 8 test; one look-view smoke a step. No new gate.

## Rides on

| Row | What in this phase rides it | The peer we follow (file:line, opened this pass) |
|---|---|---|
| 7 — judging in the Unreal look view, a head named by path | every picture the agent renders; the parts added to it | `tools/parity/strands.py:45` (`EYES`), `:59` (`head_meshes`); Phase33's local view for this body (its docstring and first 25 lines opened) |
| 8 — a licensed picture judged in Studio without publishing it | the local eye and nail articles | `tools/releases/serve_to_stage.py:115` (`local_entries`), `:414` (`farm_textures`) |
| 1 – 4 — making a skin's pictures | not ridden: they are for the old body. The carry onto the new body is Phase33's local maker, which is not a row. | — |
| 5, 6 — the fade; the one-coat masters | met only if a master changes: the Subsurface master is in the fading set and is still built on the engine's own function | `unreal/MatterRuntime/Scripts/build_masters.py:174` (the Subsurface row), `:946` (the picture input) |

## Findings

*Each was read from the tree or seen on a probe picture on 2026-12-14. The probe is throwaway and local: `~/Documents/Unreal/Probes/ML_R_Status/README.md` on the machine with Unreal holds its exact commands, inputs and pictures.*

- **F-P34-1 — The seed holds: the eyes already wear the Genesis 9 picture.** On the test copies of the new character, the six eye meshes are bound to `Eye_Natural` with a Genesis 9 colour picture supplied by the mesh. Confirmed by reading the bindings. The nails are bound to `Nail_Natural` with no picture; teeth and gums to `Teeth_Natural`; the tongue to `Tongue_Natural`.
- **F-P34-2 — The eye picture fits the eye meshes.** Each eye is three meshes (sclera, iris, pupil) sharing one picture, both eyes side by side in its upper half. The UV points of all six land on the painted eyes. There is no cornea shell. Confirmed on the overlay.
- **F-P34-3 — The Genesis 9 nail picture does not fit the nail mesh, but the body's own nail tile does.** The nail mesh's layout is the new body's nail tile (twenty islands). The colour the body project carried there is patchy, so it is carried again. Confirmed on two overlays.
- **F-P34-4 — The Genesis 9 mouth does not fit.** Our teeth and gums are the earlier mesh and fit the library's own teeth picture; the tongue has no picture. Confirmed on two overlays.
- **F-P34-5 — What the set holds for these parts:** fifteen eye colour pictures, most with a normal map; nail colour, roughness, specular and scatter, with a detail normal; a mouth set; lash pictures made for its own lash cards. Read from the folder; the encodings are not checked.
- **F-P34-6 — The dark eye, as recorded.** Since October the eye draws very dark in Studio and right in a stock USD viewer. Raising the eye's scatter reached the app and changed nothing seen. The lips, on the same master, draw right. On 2026-12-14 the platform measured that the eye instances hold their own reach (2 mm), so the skin's missing reach, found the same day, is not the eye's fault. Read in the platform's records; not re-measured here.
- **F-P34-9 — The master under the eye may change after this phase judges it.** The platform's skin phase measured, the same day, a rebuilt Subsurface master (its own slab with a scatter profile) that keeps more fine detail and is steadier. The lead's look at it is still owed. If he passes it, the asks doc to the library will ask for that rebuild, and the eyes, teeth and tongue wear the same master. How they draw on it was not tested. Told to this session by that phase's live session, 2026-12-14; not read in its doc. **So an eye judged here is judged on today's master, and is looked at again if the master is rebuilt.**
- **F-P34-7 — The library's Unreal look view cannot judge these parts today.** It draws the new body, its hair and its eyes in plain colours, and leaves the other parts out. Read in `strands.py`.
- **F-P34-8 — Seed corrections.** F-WWS-13 said the teeth's fit on the new mesh was unchecked: it fits. F-WWS-16's three unknowns are answered by F-P34-5 and F-P34-7. Nothing was rendered in discovery either.

## Open questions

| Id | Question | State |
|---|---|---|
| Q-P34-1 | What does the Genesis 9 set hold for eyes, nails and mouth? | answered, F-P34-5 |
| Q-P34-2 | Does the look view draw these parts? | answered, F-P34-7: no; 34.1 builds it |
| Q-P34-3 | What is the reference? | closed, RD-P34-3 |
| Q-P34-4 | Does the eye picture fit, and what does the article do with it? | answered, F-P34-2; the look is click 1 |
| Q-P34-5 | Where is the line with the platform's skin phase? | closed, RD-P34-1, agreed by that session |
| Q-P34-6 | Which parts have no known-good material? | answered: the mouth (F-P34-4); lashes and brows keep the character's own pictures |
| Q-P34-7 | Is the dark eye the library's or Studio's? | open; it is click 1's sentence and step 34.2's work |

## Discovery Log

**Pass 1 (2026-12-14, `ML_R_Status`).**
- *Examined:* the seed research; `AI_WorkingAgreement.md`, `CoreMechanisms.md` (whole), `LOCAL_DELTAS.md`; `LCDSchema.md` §Base colour map and `MasterSet.md` on the eye; Learnings Unreal U11, U12; Phase33 (whole) and its local probe's README; Phase32's look view; the research of 2026-12-11; the platform's skin phase doc and its dark-eye report, read in place; the new character's files; the Genesis 9 folders.
- *Probed:* the part meshes' UVs against each candidate picture (five overlays).
- *Learnings read:* Unreal (U11, U12, U16, U24 by heading). Blender and MaterialX entries were not needed for a Brief; execute reads them when it carries the nail pictures.
- *Grep for this phase's name in the tree:* only the planning docs.

## Discovery Status

- **Passes captured:** 1.
- **Current working direction:** the eye first, because its picture already fits and its fault is the oldest; then nails; then the whole head together.
- **Seen by the lead:** nothing yet. Discovery rendered nothing.
- **Open decisions:** none for the lead. RD-P34-2 and RD-P34-3 are discovery's calls, each marked *unless the lead says otherwise*.
- **Checks to carry forward:**
  - the working drive mounted, then the gate's baseline;
  - the eye looked at again if the Subsurface master is rebuilt (F-P34-9); the platform's asks doc, when it arrives, is its own `/research`;
  - row 8's test with two more local articles;
  - the Genesis 9 pictures' encodings before any is bound.

## Execution Log

Run 1 (`ML_P34_E1`, 2026-12-14), on the machine with Unreal, from `d98896d`. The working drive was not mounted; the agent mounted it at its usual path. Gate at the start: 19 of 19 lanes PASS. Row 8's test passes with the local eye article present.

| Step | Result | Next |
|---|---|---|
| **34.1** | ✅ click 1 passed (below). The local article `Eye_Genesis9_Clean_Base_s001_v01` exists (Genesis 9 eye 01, `Eye_Natural`'s values, no normal map: F-P34-11). The eye is drawn close in the library's Unreal view, on the character wearing the Genesis 9 skin, beside today's plain eye and the source picture, with the pale eye 12 under it. Picture and makers, local: `~/Documents/Unreal/Probes/ML_P34/click1/Phase34_click1_eye.png`, `README.md` beside it. | 34.2 |
| **34.3** | ✅ click 2 passed for the nail's colour and material (below); **the nail mesh is too small**, the body project's (F-P34-14). The Genesis 9 nail colour is carried onto the nail mesh's own layout (every texel within 0.5 cm of a Genesis 9 nail). The local article `Nail_Genesis9_Clean_Base_s001_v01` is on Opaque (F-P34-13). Drawn in the library's Unreal view beside today's plain nail: `~/Documents/Unreal/Probes/ML_P34/nlook1/Phase34_nails_library_view.png` (local). Row 8's test passes with three local articles. | 34.4 |
| **34.2** | ✅ click 2 passed for the eyes (below). On the lead's *"go 34.2"*: served with the two test articles; Studio stills taken of throwaway copies of the test composition, as it is today and with the test eye and nail picked. **The eye is not dark in Studio on the new character** (F-P34-15). A composition with both picked is ready for him, `P34_EyesNails`. Picture, local: `~/Documents/Unreal/Probes/ML_P34/studio/Phase34_click2_eyes_nails_in_Studio.png`. No Studio or Stage left running. | 34.4 |
| **34.4** | ✅ the last look is made (below) and every fault has an owner (the table under it). No build. Ledger row P40 added; the seed research's footer reconciled. | the close, on the lead's word |

**Click 2, eyes and nails, the lead, 2026-12-14:** *"eyes right, nails look the correct color and material, but they are not the right size as tehy are too small."* He drew on the library view's nail picture where the nail ends now and where it should end: further out along the sides and at the tip, about where the skin's picture shows the nail's bed. My reading: the eye article and the nail article pass; the size is the nail mesh's, not the material's or the picture's. His picture is his own screenshot of 2026-12-14, on the machine.

**Click 2, the rest, the lead in Studio, 2026-12-14:** *"mouth, lashes look righ.. the brows look like pixilated sploteches of brows"*, with a screenshot of one brow: a dark smear drawn as a regular grid of dots. My reading: teeth, gums, tongue and lashes pass as they are; the brows fail. The skin was judged at Phase33 and the hair is not drawn by Studio yet; neither was spoken to here.

| Part | Verdict | Fault | Owner |
|---|---|---|---|
| Eyes | right, in the library's view and in Studio | none on the new character (F-P34-15) | — |
| Nails | colour and material right | the nail area on the body is too small (F-P34-14) | the mesh's owner (the Foundation's representation project); asked 2026-12-14 |
| Nails | *"too colored"* in Studio | Studio draws a nail a third darker against the skin than the library's view (F-P34-18) | the consumer's skin phase; told 2026-12-14; ledger P40 |
| Mouth (teeth, gums, tongue) | right | — | — |
| Lashes | right | — | — |
| Brows | wrong: dotted smears | F-P34-19 | the library (DEFER-2), with the character's brow picture |
| Hair | not drawn (magenta) | Studio's deployed runtime has no strand master yet | the platform, ledger M16 |
| Eye, later | — | an eye with a normal map breaks its highlight (F-P34-11) | the library, with the consumer (DEFER-1) |
| White of the eye | passed | a stepped shadow edge in the library's view only (F-P34-12); not seen in Studio | none unless it shows |

**Click 2 again, the lead in Studio on the composition with both picked, 2026-12-14:** *"Eyes look good.. the nails indeed look too colored but the right material if that makes sense"*. My reading: in Studio the nail's colour is too strong (darker and browner than the same article in the library's view, which he passed), its material is right; F-P34-18 has the numbers. The mouth, lashes and brows were not spoken to.

**Click 1, the lead looking at the picture, 2026-12-14:** *"Results look good"*. My reading: the eye is right in the library's own Unreal view, so the dark eye is not the article's or the master's by themselves (Q-P34-7 moves to 34.2: what differs in Studio). It was said of the whole picture, the pale eye included; it is not his word to serve to Studio or to open it.

- **CLOSE — DONE 2026-12-14** (the lead: *"close"*, answering a handback that listed the faults and the two deferrals beside the claim that all four steps were done). Gate at the close: 19 of 19 lanes PASS, run after the last change. No tracked code, article or spec changed in this phase: the test articles, their makers and every picture are local to the machine with Unreal. No runtime is owed.

| Open thread | Disposition |
|---|---|
| DEFER-1: an article whose coat stays smooth over a normal-mapped base | deferred as an addition (no published article has both): Issue #10 |
| DEFER-2: brows that read as hair | deferred as an addition (the brows are the character's own cards and pictures, which this phase kept): Issue #11 |
| The look views for eyes and nails are local scripts, as Phase33's was | deferred as an addition: Issue #12. The Brief's gap *"the look view must bind each part's article"* was closed locally, not in a tracked tool. |
| The nail area on the body is too small (F-P34-14) | the mesh's owner's (the Foundation's representation project); asked 2026-12-14 |
| A nail draws darker against the skin in Studio (F-P34-18) | the consumer's; ledger P40 |
| Strand hair is not drawn in Studio | the platform's; ledger M16 |
| The stepped shadow on the white of the eye (F-P34-12) | ruled out: seen in the library's view only, and the eye passed in Studio |
| The eye looked at again after the Subsurface master is rebuilt (F-P34-9) | carried by the platform's asks doc, which is its own `/research` |
| Whether the dark eye still shows on the earlier character | not tested; that character is retired from this line (F-P34-15) |
| Synthetic eyes; the library's own skins for the new body | *Not now* in the Brief; unchanged |

- **Left on the machine with Unreal:** `MatterLibrary/local/` with three test articles (git-ignored); the probe folder named above; a test composition with the eye and nail picked; the working drive mounted. No Studio, Stage or editor left running.

- **F-P34-10 — In the library's own Unreal view the eye is not dark.** Same article values, same master, same picture as the character binds today. Measured in the render (linear): the lit white of the eye 0.17, 0.16, 0.15 beside skin at 0.27, 0.12, 0.10; the brown iris 0.04, 0.03, 0.02; the pale iris 0.04, 0.05, 0.06. The iris fibres and the veins read. So the hypothesis going into 34.2 is that the dark eye is made on the consumer's side, and the Subsurface article with a clear coat is not dark by itself.
- **F-P34-11 — An eye's normal map breaks its highlight, here and in the consumer.** The library's driver and the consumer's translation (read at origin, 2026-12-14) both put the coat on the article's normal map whenever the article has a normal map and a coat. That is right for skin (Phase22). On the eye the coat is the tear film over a smooth cornea, so the iris relief turns one small highlight into scattered sparks (seen: `look1`, `look2` in the probe folder). With the coat kept on the smooth surface the highlight is clean and the relief adds little at this size. **Deviation from the build map:** the test eye carries no normal map. Its encoding was still read: +Y up, as ours (the curl is three times smaller read that way).
- **DEFER-1 — An article that can say its coat stays on the smooth surface** while its base takes a normal map. Needed before any eye with relief; it is a new article fact both sides read. Ruled on at 34.4 (a ledger row or dropped).
- **F-P34-12 — The white of the eye shows a stepped shadow edge.** The eye meshes are coarse and the shadow's edge follows their faces. It is in every panel, plain colours included, so it is the mesh in this light and not the article. Owner named at 34.4.
- **F-P34-9, its condition met (2026-12-14):** the platform's asks doc arrived, [`../Research/261214_R_PlatformSkinOnAProfileAsks.md`](../../Research/261214_R_PlatformSkinOnAProfileAsks.md), and says the lead passed the rebuilt skin look. It is its own `/research`; this phase edits no master. The eye passed at click 1 is looked at again after that rebuild.
- **F-P34-13 — The test nail is on Opaque, decided by looking.** With the same picture, the Opaque master draws a pink plate that sits with the finger; the Subsurface master draws it greyer. Today's plain nail is a flat pale disc beside either. The set's colour is dark for an albedo here too, and is lifted as Phase33 lifted the skin (F6); not lifted, the nail is grey-brown. The roughness picture is carried but not used: the Opaque master takes none. The set's nail normal is left out (a detail picture; the build map allowed it).
- **F-P34-14 — The nail mesh is too small** (the lead, click 2). It is a short round cap that stops inside the nail bed the skin's picture shows, at the sides and at the tip. Owner: the body project, which makes the mesh. The nail's picture is carried by the mesh's own layout, so it is carried again when the mesh changes. **Measured after the lead asked whether the UV matches the mesh:** it does (the nail mesh is the body's own nail faces, copied, the same UV); but the body's nail area is about 30 % smaller than Genesis 9's nails, so the skin beside it, carried from Genesis 9 by position, shows the rest of that nail as a ring. So the fault is which faces of the body count as nail. Sent on the lead's word, 2026-12-14. **Corrected the same day, after the close:** the body's mesh, map and pieces are now made by the Open Morphology Foundation's representation project (the earlier body project is kept as history), so the ask was filed there, as that project takes asks: one to grow the nail region, one to say when the nail's mesh or layout changes.
- **F-P34-15 — The dark eye is not reproduced on the new character, in either tool.** Studio stills of the test composition, 2026-12-14, on the consumer's deployed runtime of that day: with today's binding (`Eye_Natural`, the picture supplied) and with the test eye picked (its own picture), the white is white, the iris reads and the eye is wet. The two draw alike. So Q-P34-7 has no fault to give an owner here. The October report was made on the earlier character and its eye picture; **whether it still shows there was not tested**, and this phase's Outcome is the new character. The expectation in the First human test (*expected to fail the first time*, F-P34-6) did not hold.
- **F-P34-16 — The test nail loads in Studio and reads as a nail; it draws browner there** than in the library's view (pink). Studio's look-dev light is warmer and its skin draws more tan too, so this is not yet a fault: it is the lead's look. Today's plain nail is a flat pale disc in both.
- **F-P34-18 — Studio draws a nail about a third darker against the skin beside it than the library's view does, with or without a picture.** Measured on the stills and renders (linear, the nail over the finger's skin, R G B). The test nail: 0.97, 0.99, 1.07 in the library's view; 0.72, 0.63, 0.62 in Studio. Today's plain nail: 1.53, 2.27, 2.66 in the library's view; 1.06, 1.49, 1.79 in Studio. The same factor on both, so it is not the picture or the article. Two causes not told apart here: Studio's skin drawing too bright (the consumer's skin phase said the same day that its deployed runtime still gives a picture-wearing skin a far too long reach), or the two tools' lights on a nail's facing. Owner: the consumer's skin phase, handed over with the stills (RD-P34-1); the nail is looked at again when its fix is deployed. Not a library change.
- **F-P34-19 — The brow is a painted card drawn through the Hair master's dither.** The brows are cards on `Hair_Natural` with the character's own colour and cut-out pictures, 512 px each. The Hair master draws soft coverage as a 4 × 4 ordered dither (`MasterSet.md` §Hair), and nothing in Studio's picture smooths it, so a wide, soft-edged brow reads as a grid of dots. The lashes, thin and near solid, pass on the same master. Read from the pictures and the spec; no render made here.
- **DEFER-2 — Brows that read as hair.** The ways, none tried: brows as strand hair on the strand master; a finer brow picture with harder edges; a finer dither for a card this close. Home decided at the close.
- **DEFER-1 at 34.4:** kept open, the library's; home decided at the close.
- **F-P34-17 — Studio's stills have no camera on a hand or an eye.** The agent aimed one in the throwaway copy (the probe README has the numbers). A long lens there needs a small opening, or the face blurs.
- **Tried and not kept:** the coat at full weight and roughness 0.03 gives a sharper highlight and a darker iris.
