# Research — Where the Matter Library stands: open requests and what is on the Roadmap (2026-12-14)

**Mnemonic:** `WWS` (`F-WWS-n` findings, `Q-WWS-n` questions, `RD-WWS-n` rulings).
**Asked by:** the lead, 2026-12-14: *"where do we stand with the matter library? Are there any outsanding requests, what is on the roadmap?"*
**Mode:** an **audit**. It reads what exists and commits to nothing. The last sweep of this kind is [`261020_R_AfterPhase20.md`](261020_R_AfterPhase20.md).
**Read at:** this repo at `9421c99`, level with origin plus two local commits of 2026-12-14 (a ledger edit and a retro), not pushed. The neighbouring projects were fetched and read at their origins the same day, and their unpushed commits read in place. They are private, so only what concerns the library is written here.
**Not run:** the gate (`run_all.py`), the rig, any Unreal or Studio look. Every state below is read from a doc, the tracker or the disk, not measured by a run.

## Short answer

1. **No phase is active.** Phase32 (strand hair) and Phase33 (a skin that wears pictures) closed on 2026-12-11. The snapshot `matterlib-0.2.0-dev.16` and the test runtime `unreal-runtime-v12` were published on 2026-12-14.
2. **The library owes its consumers little that is built work.** It owes mostly **answers**: six ask docs have no library reply, and about ten questions wait for a ruling (F-WWS-4, F-WWS-5).
3. **Twelve built materials wait for the lead's keep or redo**, and nine asked materials are still queued (F-WWS-6).
4. **The Roadmap's `## Future` holds 22 entries and a parking lot; none is numbered to run next.** Its character entries were written for the old body and several are overtaken by the move to the new one (F-WWS-9).
5. **One request never reached this repo:** a ruling made on the website's side about the word for the Character axis (F-WWS-7).

## Pass 1 — Where the library stands (2026-12-14)

- **F-WWS-1 — What exists.**
  - 31 phases are complete, Phase01 to Phase33; Phase28 is seeded and paused, and Phase31 was withdrawn as a phase.
  - On disk: 125 material files, 35 of them Character, and 59 HDRIs (counted 2026-12-14).
  - Nine Unreal masters, the newest `HairStrand` (Phase32).
  - Still pre-release: the dev snapshots run to `dev.16` and there is no versioned release.
- **F-WWS-2 — What the last week changed.**
  - Every old skin is gone (31 skins, the six toned lips, ten synthetic eyes). Six clean skins carry the tones I to VI with no pictures. The base body moves to a new one with a six-tile map ([`261211_R_SkinAndHairOnTheNewBody.md`](261211_R_SkinAndHairOnTheNewBody.md) RD-SNB-1, RD-SNB-2).
  - Strand hair is built, and the platform has adopted it; the lead accepted it on the Desktop and in VR (ledger M16).
  - `Skin_Neutral` takes a body's own pictures; the lead saw the test skin in Studio (Phase33).
- **F-WWS-3 — What is paused or parked.**
  - All skin making is parked until the new mesh is complete (the lead, 2026-11-17, quoted in SNB F-SNB-18).
  - Material-making is a standing process outside the phase line. Its last batch was `261114-1`, a month ago.
  - Four retros of 2026-12-11 and 2026-12-14 sit undrained in the workflow inbox.

## Pass 2 — Outstanding requests (2026-12-14)

### F-WWS-4 — Asks with no library reply

| Ask doc | Arrived | What is still open |
|---|---|---|
| [`261025_R_PlatformFabricPhysicsAsks.md`](261025_R_PlatformFabricPhysicsAsks.md) | 2026-10-25 | **Everything.** Six asks and eight questions on a fabric's physical properties. No library pass, no ledger row, no Roadmap entry. The oldest unanswered ask. |
| [`261101_R_AssetToolingBrickAsks.md`](261101_R_AssetToolingBrickAsks.md) | 2026-11-01 | The materials are built (batch `261114-1`). The doc's own reply is not written. |
| [`261104_R_AssetToolingHouseAsks.md`](261104_R_AssetToolingHouseAsks.md) | 2026-11-04 | A bright white is queued. Port ranges checked at conformance (A5), a tiled wall as matter or assembly (RH-Q1) and a buff fieldstone (RH-Q2) are unanswered. |
| [`261113_R_AssetToolingArticleRetirementAsks.md`](261113_R_AssetToolingArticleRetirementAsks.md) | 2026-11-13 | Ruled (a successor is recorded in the catalog) and seeded as a phase. The reply is not written, and GitHub Issue #7 stays open until the phase runs. |
| [`261114_R_AssetToolingHistoricalRoomAsks.md`](261114_R_AssetToolingHistoricalRoomAsks.md) | 2026-11-14 | Some of its finishes are built, the others queued. Recolouring a patterned stone (HR-Q1) and paint over a substrate (HR-Q2) are unanswered. |
| [`261114_R_AssetToolingEmissiveGrainAsks.md`](261114_R_AssetToolingEmissiveGrainAsks.md) | 2026-11-14 | A backlit panel whose glow varies: no wish-list row. Whether the Emissive master may take a map (EG-Q1) and whether it draws its wear layers at all (EG-Q2) are unanswered. EG-Q2 may be a fault in the Blender master. |

The gather for the asset tooling's asks is [`261114_R_AssetToolingAllAsks.md`](261114_R_AssetToolingAllAsks.md). Its first two steps are done (the Blender asset file, ten materials). Its steps 3 to 5 are not: the rulings, each doc's reply, and a ledger row. The id it drafted for that row, M16, has since gone to strand hair; the next free id is **M18**.

### F-WWS-5 — Questions that wait for the lead

- **The asset tooling's five**, less the one ruled: variation across thousands of pieces · a tiled wall as matter or assembly · port ranges at conformance · sheets on a one-sided master (asked 2026-10-11, never ruled). All in ATA F-ATA-3.
- **Q-SNB-2:** is the new mesh complete enough to start skins, and who makes them: this library or the body's own project?
- ~~**Q-SNB-4:** which pictures are the *"temp images"* the new eyes come from?~~ Answered by RD-WWS-1 (Pass 4): the Genesis 9 pictures.
- **Q-TDM-3** and the look at the 3D-mapping probe ([`261103_R_3DMapping.md`](261103_R_3DMapping.md)), open since 2026-11-03. It may be moot now that skin making moved.
- **From the workflow backlog, product questions only** (`Support/WorkflowFeedback/_RefinementBacklog.md`, *Open*): which machine regenerates the Blender asset file and when (5) · a home for the additions Phase11 deferred (12) · eyes or skin layers first (16) · the uncommitted ignore line on the machine with Unreal (19) · whether *"4k is plenty"* reaches past Phase27 (20).

### F-WWS-6 — Materials: waiting for review, and asked but not built

- The wish list holds 217 rows: 42 kept, 12 built, 2 redo, 161 queued.
- **Built, waiting for keep or redo (12):** `Marble_Honed`, `Granite_Polished`, `Granite_Weathered`, `Sandstone_Weathered`, `Slate_Cleft`, `WhiteOak_Weathered`, `Loam_Natural`, `Terracotta_Unglazed`, `Paint_OnMetal_Chipped`, `OakLeaf_Natural`, `LED_WarmWhite`, and the rebuilt `Rust_OnSteel_Flaking`. They come from batches of 2026-10-16 to 2026-11-01.
- **Redo, standing (2):** `Lace_Floral` and `Marble_Veined_Polished`, both off their scale option since Phase19.
- **Asked by the asset tooling, still queued (9):** `Laminate_Matte`, `Laminate_Gloss`, `VitreousChina_White`, `Chrome_Mirror`, `Porphyry_Red`, `Marble_GialloAntico`, `EarthPlaster_Natural`, `Tatami_Natural`, `Linoleum_Plain`. They sit at the top of the list, so the next `/matter-batch` takes them.

### F-WWS-7 — A request that did not reach this repo

- On 2026-12-07 the lead ruled, in the website's research on where characters are published, that the library is to be told its Character axis is a **body plan**, value `humanoid` unchanged, and not a *species*. The note is to be sent once the body's own project confirms the words.
- Read at both origins on 2026-12-14: the question was put to the body's project, and no answer to it is recorded there. No note is in this repo. **Ask doc owed**, by the website's side.
- What it would touch here: the word *species* in [`Taxonomy.md`](../../specs/Ontology/Taxonomy.md) §Character, the `species` field in each Character article, the catalog and the site file, and the folder `materials/character/<species>/`. A field rename is a contract change. A change of the label alone is not.

### F-WWS-8 — The ledger: what consumers owe the library

Counted from [`PlatformDependencies.md`](../PlatformDependencies.md) on 2026-12-14. A status word there is a dated claim about a row, not the consumer's state today.

- **To the platform, 39 rows:** 29 `OPEN`, 5 `IN PROGRESS`, 4 closed, 1 half done.
- **The newest three are the ones that matter now:**
  - P37, take the new skins;
  - P38, a body with several map tiles wears one skin;
  - P39, the platform's served-library check allows local test articles.
- **Rows that probably read older than the truth** (not verified in this pass):
  - P7 says both `OPEN` and `DONE`;
  - P27 is still marked urgent from 2026-10-14, though Studio has drawn Character skins since;
  - P11 and P17 were reported built on 2026-10-05, and a sweep of 2026-10-20 offered to close them;
  - M12 says the answer is *"the three seeded phases"*, and all three are complete.
- **To the library, 17 rows.** Still open on the library's side:
  - M5: seven Set materials delivered as drafts, not done;
  - M6: the solid glass master's colour with depth, unmeasured;
  - M14: parts (3) to (5), the pigment as a layer and two sittings, unscheduled.
- **The release rows have not moved:** P1, P2, P3, P9 and P10 all wait on a real release bundle, which is the Roadmap's *Release Bundle and Consumer Contract*.

## Pass 3 — The Roadmap (2026-12-14)

### F-WWS-9 — `## Future`, in the order it stands

*Order is position in the Roadmap. Nothing here is numbered except Phase28.*

| Entry | State | Note from this audit |
|---|---|---|
| Renamed Articles Name Their Successor | seeded, at the head | Ruled 2026-11-14. It is a contract change. Closes Issue #7. |
| Phase28, AI Hands and Feet | seeded, paused | Marked `Reevaluate (2026-12-11)`: it paints the old body's map. |
| Eyes in the Shader | research | The old synthetic eyes are gone; new eyes are wanted for the new body (RD-SNB-2). The entry does not say so yet. |
| Skin Layers | research | Its first pieces (Phase26) fit the old body only (SNB F-SNB-11). |
| Hair Colour by Region | research | Unchanged. |
| Character Materials Guide | research, last by ruling | Unchanged. |
| The Library Service · The Library Console · Contribution Path | seeded · seeded · research | Unchanged since 2026-10-15. |
| Release Bundle and Consumer Contract · Version Management | seeded | The first real release. Five ledger rows wait on it. |
| Blender from a Release · Unreal Reference Masters · IMRSV Consumes Releases · See the Library | research | Each follows the release bundle. |
| Comparison Pictures in Each Tool | research | Its Pass 1 is still owed. |
| Hair That Reads as Hair | research | Phase32 built the strand path. The entry does not say so yet. |
| UVs in Metres | seeded | Unchanged. It has no Outcome line. |
| Parity Baselines · Author a Material End to End | folded into other entries | Kept for their intent. |
| Two Licences · Phase31, The Rig on Windows | withdrawn | Kept for their intent. Phase31's work is offered as a `/quick-fix`. |

### F-WWS-10 — What the newest research proposes, not yet on the Roadmap

From SNB's *Proposed work* list, less what is done:

- **Skins for the New Body:** waits on Q-SNB-2.
- **Eyes for the New Body:** its place in the order is the lead's.
- **An article that names its pictures per tile:** the later half of P38.
- **The old-body skin makers refuse to run for the old body:** a `/quick-fix`, proposed 2026-12-11, not taken.

### F-WWS-11 — Three natural next moves, for the lead to choose between

*An agent's reading. It is not an order.*

- **Materials.** Review the twelve built rows, then run `/matter-batch` on the nine asked rows. It needs no phase and answers a consumer that is waiting.
- **Names.** Open discovery on *Renamed Articles Name Their Successor*. It is the only seeded phase with a ruling behind it and an open issue.
- **The release.** *Release Bundle and Consumer Contract* is what most open ledger rows wait on. It has waited since 2026-09-25.

The character work (skins, eyes) waits on the new mesh and on Q-SNB-2, so it is not among them.

## Pass 4 — The lead's ruling, and what the new character wears today (2026-12-14)

*Opened by the lead's answer to Q-SNB-4, given in this session after the platform's skin phase asked the same question.*

- **F-WWS-12 — The eyes do not wait on a choice of pictures.** The new character's six eye meshes already wear the library's `Eye_Natural`, with a Genesis 9 eye colour picture supplied by the mesh. Read from the character's own files on the machine with Unreal, 2026-12-14. The library's record (Q-SNB-4) and this audit's F-WWS-5 both said the pictures were unknown; they were on the character all along.
- **F-WWS-13 — What the new character wears today**, read from its files the same day:

| Part | Library article | Master | Known-good picture on it |
|---|---|---|---|
| Body skin | `Skin_Genesis9` (local) on the Studio test copy; `Skin_FitzpatrickII` on the others | Subsurface | five Genesis 9 layers, carried onto the body in Phase33 |
| Eyes, six meshes | `Eye_Natural` | Subsurface | a Genesis 9 colour picture; colour only |
| Nails | `Nail_Natural` | Opaque | none |
| Teeth and gums | `Teeth_Natural` | Subsurface | its own picture, drawn for the old teeth mesh; the fit on the new one is not checked |
| Tongue | `Tongue_Natural` | Subsurface | none |
| Brows and lashes | `Hair_Natural` | Hair | the character's own pictures and cut-outs |
| Head hair | `HairStrand_Natural` on one copy, nothing on the others | HairStrand | none needed; the lead accepted the look on 2026-12-11 |

- **F-WWS-14 — Only the skin has been judged with a known-good material.** Phase33 did it for the skin. No other part has had a sitting where a Genesis 9 material goes through the library's article and master and is judged against how it looks in its home tool.
- **F-WWS-15 — The eye is the weak link, and its fault is parked on the other side.** The platform holds a report that the eye draws very dark in Studio and right in Storm. Its skin phase keeps that report parked, on the lead's word of 2026-12-14. A known-good eye cannot be judged good in Studio while that stands. This is the one collision between the ruling below and a standing one; it is the lead's to lift or keep.
- **F-WWS-16 — Not checked in this pass:**
  - whether the Genesis 9 set on the machine has eye layers beyond colour, or any nail pictures;
  - whether the library's Unreal look view draws the new character's eyes, nails and teeth, or only its body;
  - how any of these parts looks today, in any tool. Nothing was rendered.

### A proposed phase (unnumbered; the lead's to number and open)

**Known-Good Materials on the New Body.** Each part of the new character (skin, eyes, nails, teeth and mouth, hair) wears a known-good Genesis 9 material through the library's own article and master. Each is judged in the library's Unreal look view and then in Studio, against how that material looks in its home tool. Where a part falls short, the fault is named as the article's, the master's or Studio's, and the library's are fixed. Synthetic eyes and the library's own skins come after it.

- It pairs with the platform's skin phase, opened the same day, which owns Studio's side.
- The Genesis 9 pictures stay local and out of git, as the test skin does.
- It is seeded in the Roadmap as a `RESEARCH` entry, last in `## Future`.

## What can be done in one sitting

Each is a `/quick-fix` on the lead's word. None is taken by this doc.

1. **Tidy the ledger.**
   - Close P7 and M12.
   - Add the asset tooling's row as M18, and a row for the fabric physics asks.
   - Record F-WWS-7 as *ask doc owed*.
   - *Who else reads these rows:* the platform's sessions read the ledger and nothing parses it, so a status edit breaks no tool. P11, P17 and P27 are **not** in this offer: closing them needs a read of the platform's code first.
2. **Bring four Roadmap entries up to date,** by annotation and never by deletion: *Eyes in the Shader*, *Skin Layers*, *Hair That Reads as Hair*, and the missing Outcome on *UVs in Metres*.
3. **Write the library's reply into the five asset-tooling ask docs,** each pointing at the gather. The replies can record what was built; the questions in F-WWS-5 still need the lead.

The twelve-row review (F-WWS-6) is not a quick fix: it is the lead looking at twelve picture sheets.

## Resolved

- **RD-WWS-1 — The Genesis 9 materials are the known-good test set for the whole character chain; the library's own eyes and skins come after.** The lead, 2026-12-14, as a note: the new body and eye meshes are all here. Genesis 9 materials are used because they are known to look good. The library's masters do not look good yet and Studio does not draw them correctly, so the chain for nails, eyes, skin and hair is first proven with known-good materials. Synthetic eyes and other makes come after. In his words: *"we are testing with Gen9 material becuase we know they look good"*. It answers Q-SNB-4 ([`261211_R_SkinAndHairOnTheNewBody.md`](261211_R_SkinAndHairOnTheNewBody.md)): the *"temp images"* are the Genesis 9 pictures. It answers Q-WWS-1: this work runs ahead of the three moves in F-WWS-11.
- **RD-WWS-2 — The dark eye is no longer parked.** The lead, 2026-12-14: *"lift the dark eye"*. It answers Q-WWS-5 and removes the collision in F-WWS-15. The report is the platform's and its record is the platform's to update; this repo records the ruling by date and content.
- **RD-WWS-3 — *Known-Good Materials on the New Body* opens now.** The lead, 2026-12-14: *"push and open discovery"*. It answers Q-WWS-6. No number was named; discovery takes the next unused one and says so.

## Open questions

| Id | Question | Recommendation |
|---|---|---|
| ~~**Q-WWS-1**~~ | ~~Which of the three moves in F-WWS-11 runs next?~~ | **Ruled, RD-WWS-1:** the character chain with known-good materials runs first. |
| **Q-WWS-2** | Do the fabric physics asks of 2026-10-25 get a library pass now, or a dated *held* note on the ledger? | A ledger row now, the pass when cloth work opens on the platform's side. |
| **Q-WWS-3** | The Character axis word (F-WWS-7): wait for the website's note, or take the ruling from here? | Wait: the body's project has not confirmed the words. |
| **Q-WWS-4** | Do the three one-sitting items above go ahead? | Yes to 1 and 2. Item 3 after the rulings in F-WWS-5, so each reply is written once. |
| ~~**Q-WWS-5**~~ | ~~The dark eye in Studio is parked on the platform's side (F-WWS-15). Does it stay parked while the eye is judged with a known-good material?~~ | **Ruled, RD-WWS-2:** lifted. |
| ~~**Q-WWS-6**~~ | ~~Does *Known-Good Materials on the New Body* open now as a phase, and with which number?~~ | **Ruled, RD-WWS-3:** it opens now. |

## Status

- **Passes captured:** 4, all 2026-12-14: where the library stands, the outstanding requests, the Roadmap, and the lead's ruling with what the new character wears.
- **Current direction:** the character chain is proven with known-good Genesis 9 materials first (RD-WWS-1). The eyes already wear one (F-WWS-12); only the skin has been judged (F-WWS-14). *(Was, before Pass 4: "none chosen".)*
- **Seeded:** *Known-Good Materials on the New Body*, a `RESEARCH` entry last in the Roadmap's `## Future`. Opening it is the lead's deliberate step.
- **Unverified, recorded as such:**
  - every ledger status older than 2026-12-11, which was read and not checked against the consumers' code;
  - whether the gate is green today, since it was not run;
  - whether the twelve built rows' picture sheets are still on the working drive.
- **Not pushed:** this doc's commit, and the two local commits under it (`186c267`, `9421c99`), which are other sessions' work.
- **▶ Next:** `/execute` on [Phase34](../Phases/Complete/Phase34_KnownGoodMaterialsOnTheNewBody.md), the seeded entry numbered and briefed 2026-12-14 on the lead's word (RD-WWS-3), with the dark eye lifted (RD-WWS-2). Its Brief corrects F-WWS-13 and answers F-WWS-16. Q-WWS-2 to Q-WWS-4 still wait. **Executed the same day:** eyes, mouth and lashes pass in Studio; the dark eye does not show on the new character; the nail's colour and material pass and its size is the body project's; the brows fail. Closed 2026-12-14, short of its Outcome, each fault with an owner. *(Was: "the lead's answers to Q-WWS-5 and Q-WWS-6, then `/discovery`".)* Nothing is numbered by this doc. *(Was: "Nothing is numbered or seeded by this doc.")*
