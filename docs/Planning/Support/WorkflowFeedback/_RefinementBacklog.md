# Refinement Backlog — the Refiner's own ledger

**Not a `/retro`.** The inbox (`<YYMMDD>_*.md`) is the executor→refiner channel; this file
is the refiner's own. A refiner depositing into the queue it drains would invert that.

Four things live here, and nothing else:

1. **Absorbed** — items already folded in, so a later deposit doesn't re-file them
   (`retro.md` §Where it goes).
2. **Tallied, not landed** — grounded items that did not clear the bar, counted across runs.
   A second or third run of the same friction is what lands one.
3. **Cut-candidate tally and byte budget** — dead-weight flags, counted across runs.
   **Never tally a destructive-error-preventer.**
4. **Held, and Open** — accepted but not landed (with a condition that can be checked), and
   what needs a lead ruling.

Keep it as *state*, not a log: rewrite each section to what is true now. The history is in
the commits.

**The bar drain 2 used** (2026-10-11, 18 retros): an item changes a doc when it recurred in
three or more runs across two or more units, cost the lead directly, or is a contradiction with
both passages quoted. Everything else is one tally line.

---

## Absorbed

**Earlier drains' tables are in git, whole:** `git show fcc5778:docs/Planning/Support/WorkflowFeedback/_RefinementBacklog.md`
(drains 1 to 5, 2026-09-27 to 11-15). Before filing an item, grep the command doc it would change: if the rule is there, the
item is *it did not fire*, which is a different item.

*Drain 6 (2026-12-14, `ML_WFR_1`): the 10 retros of 2026-12-11 → 14 (SkinAndHair, P32 ×2, P33, Status, P34, P35 ×4), after
carrying drain 5 up and re-syncing 71 upstream commits.*

| Item | Landed in |
|---|---|
| A job that hung, so its notice never came; the lead found it (20 min) | `execute.md` rule 3 |
| A red with one known cause hid a second for a whole run; a removal broke a test that built its path from parts (2 runs, one incident) | `execute.md` §Verify, the gate-comparison row · `quick-fix.md` step 4 |
| A signed mean told to the lead as *exact* | `execute_look.md` §Verify, comparing |
| A before/after with no before picture | `execute.md` §Run economy 2 · `LOCAL_DELTAS` test-runtime row (the pinned runtime is the before) |
| A Todo deferred after its condition was met; an open question missing from the hand-over's list (2 runs) | `execute_close.md` row A, the ledger |
| A *cannot* about our own tool; a step built for a fault that was not there; an unnumbered phase's `▶` | `discovery.md` §Discovery discipline, §Hand-off |
| An order in the ask returned as a question; an open question carried by three docs that a file answered (the lead, twice, with heat) | `research.md` §The research discipline |
| *Pushed* did not say where it could be used | `AI_WorkingAgreement.md` §The handback |
| The box claim (3 runs) · waiting while holding it · an article edit is live in the consumer's app · mounting the drive (2 runs) | `LOCAL_DELTAS` §Two machines |
| Studio stills and launching Studio for the lead (2 runs) · licensed test material and its licence line (3 runs) · an hour of encoding on a cold cache | `LOCAL_DELTAS`, the table |
| An ask doc landing mid-run; the sweep missing a live session and the docs submodule; a private address the next session needs; a lead quote carrying private ids; reading a consumer's phase doc whole; a note to a session on another agent; who makes the body | `LOCAL_DELTAS` §Separation |
| Python with `pxr` | `docs/ToolingConventions.md`, tool locations |

**Already covered by the re-sync, nothing added:** 300–450k of context before the first picture (5 reports: `evidence-reader`s, and
context no longer stops a run below ~450k) · a figure said without measuring · `/retro` step 0 asking against a standing yes · two
acts in one `▶` · a probe whose result is an absence · `cd` in a scratch one-liner · the graduation's context reading. **Already in
Learnings:** the harness's `rm` looping in Unreal's link script (`ClaudeCode/` CC4).

---

## Tallied, not landed

One run each unless a count is given. The fix is ready to apply when the friction recurs.

| Friction | Run | Ready fix, and its home |
|---|---|---|
| The Brief never said which thing was under test and which were test inputs; the lead lost the thread | P06 | `discovery.md` Brief: name the unit under test; `execute.md` §Handback: report per unit under test |
| A fix verified on its target broke the case the lead last approved, and a calibration consumed it | P06 | `execute.md` §Verify: re-run the approved case before anything consumes the fix |
| A new tool disagreed with the reference, and the reference was the one that was wrong | P06 | `execute.md` §Verify: a disagreement indicts both sides until one is checked against a third |
| A close's own workaround (a hand edit, a `/tmp` script standing in for a tool) was the missed correction | P11 | `execute_close.md` row A: list every workaround the close used; each is a candidate CORRECTION |
| A wish-list row built by `/matter-generate` outside a batch has no honest state; `kind: rejudge, state: queued` was improvised and worked | SetAsks | `/matter-generate` §1, one sentence; or a `drafted` state in `wishlist.py` |
| How a draft reaches a consumer on the other machine (rebuild the `.blend`, re-serve Stage, push, `git lfs pull`) | SetAsks | `/matter-generate` §7, a short *usable elsewhere* section; waits on Open 5 |
| A `⚠human` step the lead looked at, did not pass, and ruled to continue past | P12 | `execute.md` §TRY: a third mark, *closed by ruling, not passed* |
| The lead directs `/research` on the current step's premise | P08 | `execute.md` §Divergence row: suspend the step, name the lane switch, resume or hand off |
| A direct command refused by the classifier | P06 | `execute.md` Rule 3: hand the lead the exact `! <command>` line |
| An option that splits work out did not say where the split sits in the order | Library Coverage | `discovery.md` fork test 3 |
| `/howdy` named a Roadmap head entry the last close had emptied | Library Coverage | `howdy.md`: one grep of the last closed phase's ledger before naming what is next |
| No Roadmap status for discovery paused after a pass | Library Coverage | the Roadmap header: `ACTIVE (parked on <ref>)` covers a phase here too |
| An Outcome only an act on the other machine can prove | P06 | `execute_close.md`: run A⁻–A, push, record *Close (in progress): held for <act>* |
| The owed lead act put in the close's one progress line, where it read as narration | P10 | `execute_close.md` row A: its own short message, as the `▶` |
| The lead ordered the push before there was anything to look at | master adoption | `quick-fix.md` step 4: the look is owed, not waived; first line of `Next` |
| A research finding named a retired file as where a change lands, from a slice of it | asset tooling | `research.md`: read a file's first lines and find who imports it before naming it |
| Two edits to one table row are never separable hunks (twice in one run) | master adoption | `.claude/CLAUDE.md` §Git: the five-step rebuild recipe, in that run's retro (`git log -- docs/Planning/Support/WorkflowFeedback/261005_MasterAdoption_ResearchQuickFix_ColdStart.md`) |
| A `▶` whose next act is on the other machine | master adoption | `AI_WorkingAgreement.md` `▶` bullet |
| A Not-now item cited a tracker row that did not hold it | P12 | `discovery.md` Brief |
| A change under `tools/parity/` has no baseline rule, and rig scratch filled a quota on `/tmp` | master adoption | `LOCAL_DELTAS` RUN row. **Not landed because the quota is the other machine's and was not measurable from this one.** |
| A content check proven only on the agent's own fixtures went false red on the first real subject | P18 | `execute.md` §Verify, the ad-hoc row: run it over every real subject of its kind before committing |
| A question closed elsewhere left the sentences deferring to it by id unswept (one incident, seen from both sides) | P17 Library Service, P17 Thumbnails | `discovery.md` §Supersession: grep the closed question's id, not only the old position |
| A Log line written before the search it reports | P16 | `discovery.md` Read item 6: the Log records results, never intentions |
| The lead adds work to THIS phase mid-execute | P14 | `execute.md` §Divergence row: ruling verbatim, act and step into the Brief, a scope commit before the build |
| An exact-once anchor inserted on the wrong side of its match | P14 | `.claude/CLAUDE.md` §Editing: the anchor proves where, not which side; read the order back |
| `D-n` minted for agent-closed calls, outside the id grammar | P15 | `discovery.md` Decisions bullet: an agent's call is `RD-P<NN>-n` |
| A *runtime owed* line whose smoke cannot show the change; nothing says which runtime the rig ran | P20 M7 | `LOCAL_DELTAS` second-producer row: two smokes (defaults unmoved, the changed path moved) and the resolution order's tell |
| A push before the promote, safe because the re-freeze was already on origin | P16 | `LOCAL_DELTAS` publishing-producer row |
| The gate's failing reason far above its summary; the gate re-run to read it | P17 Thumbnails | `LOCAL_DELTAS` RUN row: capture the first run to a scratch log |
| A USDLiveView view the agent cannot see: `usdrecord` the same file, read `stage.log`; a sitting composition missing a Studio file's top-level scopes (2 runs) | P14, P15 | `LOCAL_DELTAS` artifact row, or a USDLiveView learning |
| One phase held a full GPU run, a publish, a format redo and a second publish | P17 Thumbnails | `discovery.md` split signal: make vs publish |
| A map combined with an existing one made an order of magnitude weaker than it, twice | P22 | `execute.md` §Verify ad-hoc row: measure it against the layer it joins first |
| The plastic look came from a master default no input reached (the coat on the geometric normal) | P22 | `discovery.md` reuse check: list every lobe the master draws and what it reads |
| A consumer ask filed from decided rulings at kickoff, so the consumer built alongside (worked) | P22 | `LOCAL_DELTAS` §Separation: file it at kickoff, marked filed-before-built |
| A priced probe load answered with intent (*"I want to prove the concept"*) | AiSkin | `research.md` §Disposable probes: priced and answered is consent; a bigger load is priced again |
| The numbering act heard in another repo's session and the lead's "plan it" | AiSkin | `research.md` §Landing: quote it, with where it was said |
| Click 1 arrived after about 400k of supporting work with the lead away | P22 | the scope alarm: the first click before the supporting build |
| A maker's self-check repeating the constant it guards | P22 | a stack fact, below |
| The expensive form (8K) made before the click when the cheap form (2048) would get the same verdict | P24 | `execute.md` §BUILD: show the cheap form first, make the expensive one while the lead looks |
| The refiner landed a rule contradicting a live Brief and did not tell the live session | P24 | `workflow-refiner.md` §6: grep active phase docs for the old form; message the live session |
| A sibling's uncommitted edit made the shared look view unlaunchable | P25 | `execute.md` blind spots: render the last commit that launches, by revision; tool half in Open 9 |
| A step whose success is "nothing changes" asked without saying what it buys | P25 | `execute.md` §TRY, one line |
| A mark on the candidate looked for in the control's same view first | P27 | `execute.md` §Verify ad-hoc row |
| A Brief default that failed its own click handled by the false-fact row | P27 | `execute.md` §Divergence: widen the trigger to a failed default |
| A route ruling not carried into the Brief during an open probe loop | P25 ×2 | waits on Open 18 (a named probe-loop mode) |
| A tracked sentence pointing at a handback or chat | P25 | `discovery.md` perishable-claim paragraph |
| "yes at all five clicks" written for a set that held "The lips are red" · run labels in lead questions · a SHA quoted from memory (+1 on the P20–P21 row) | P26, P27, P25 | existing rules; tally only |
| A long background gate started with no stated length (a remembered count from before the encoder) | Velvet | `/matter-batch` §6, with Open 5 |
| A compressed `.blend` answers every grep with 0 | AssetTooling | `.claude/CLAUDE.md` §Codebase search, beside the NUL trap, on a second sighting |
| The Brief's outcome is seen in an app, and the Brief never named the act there (pick, load, drag) | P32 | `discovery.md` First human test: name the act in that app before the design |
| A replacement that reuses the old name was heard as keeping the old thing | SkinAndHair | `AI_WorkingAgreement.md` §A question: say the old is gone first, the name last |
| A foreign dirty line blocked a fast-forward of 42 commits; on the lead's go it was saved as a patch, checked out, merged, applied back | SkinAndHair | `.claude/CLAUDE.md` §Git, the converge row |
| A map made for an older version of the same mesh was reused for a bake | P33 | `execute.md` §Verify: compare the two maps corner by corner first; same faces is not same map |
| The seed commit rewritten whole by the Brief commit within the hour (2 runs call it dead weight, one lists it under *keep*) | Status, P35; Strand Hair keeps it | `discovery.md` Cold start step 1: one commit may seed and brief when no entry existed |
| Nothing says when local test articles and test compositions are cleared | P34 | `execute_close.md` row A, or `LOCAL_DELTAS`' licensed-material row |

**Stack facts from single runs, not yet in `docs/Learnings/`** (check the domain file first; add on a second sighting): a float32 mean along axis 0 of a large (M, k) array drifts by percent at 8K — take `dtype=np.float64` (P24) · Unreal's transmission needs a shadow-casting light, and parts hidden from a capture still cast shadows (P22) · a coat on the geometric normal glazes any relief beneath it (P22) · the look view at `--width 2048` asks Vulkan for one 4 GiB block and dies (P23) · a before/after view must take its LFS pictures as they stood at *before* (P23, fixed in `look.py`) · check placement by rendering a debug grid through `look.py --reference`, never in the atlas (P23) · a tree-wide `git grep -o '.{0,40}X'` runs for minutes over LFS and `.blend` files · a staleness key on a hand-bumped version reads stale pictures as fresh (key on a hash of the inputs) · a headless scene for a lead in Material Preview is lit with its studio HDRI, or the look-first render misleads the agent · the rig's seam line flags any periodic texture whose boundary lands on the tile edge · fit a light factor on a probe with no material model in it (a white mirror), not on a material · `rig.py <path.mtlx> --out <scratch>` is the cross-tool one-variable probe · Storm barely renders `transmission_color` · after a `VK_ERROR_DEVICE_LOST`, read `journalctl -k` for a new Xid before relaunching · a `Monitor` on a build's progress counter floods the conversation. *Drain 5 adds:* the same relief draws ~3.5× stronger normals at 8K than at 2048; 8K makers run in bands; a bleed works only the new ring (P24) · "photorealistic" and "matte, no shine" pull an image model toward CG: ask for an unretouched photograph (P25) · Krea 2 Turbo ignores its input at denoise 0.9 (byte-identical output), keeps features only to ~0.5; FLUX.2 klein reframes close-ups (P25) · a silhouette gate takes its background from the render's mask (P25) · ComfyUI's cached models hold most of the GPU: `POST /free` with `unload_models` (P25) · no SciPy in the project environment (P25) · **second sighting, promote when a fitting domain exists:** MediaPipe on a rendered mesh guesses any feature the render does not draw — snap each group to the mesh and measure symmetry (P25 ×2) · **three sightings:** a flat-colour render beside a map change separates the mesh's shading from the map (P25 ×2, P27) · `gen_skin_maps` reads `MATTER_SKIN_N` at import (P25) · anything smooth on hm08's atlas is built on 3D neighbours, not UV (P27) · join a new source to a fixed one with a local ramp, not a weakly anchored global solve (P27) · a field inverted against C outside the hold region carries C's per-channel scale (P27) · hm08 has no nipple or navel geometry finer than ~12 mm (P27) · AutomationTool runs `env` from `PATH`; a non-executable `~/.local/bin/env` breaks `package` (P26) · a Blender 5 `.blend` is zstd-compressed: every content grep reads 0 until `zstd -dc` (AssetTooling).

---

## Cut-candidate tally

A rule is cut when the flags say it is dead weight *across runs* — not on one complaint.

| Candidate | Flags | Runs | Status |
|---|---|---|---|
| `execute_close.md` rows that do not apply here (a Wave, an issue, the CI half of D), read to learn that | 3 | P12, P27 close, P35 close | Tally. Each row opens with its skip line since the re-sync. |
| `research.md` orient step 2, the Documentation Map read | 2 | master adoption, asset tooling | Tally. Neither run read it; neither missed it. |
| `quick-fix.md` §from an Issue, *remove the `status:*` label* | 1 | master adoption | Tally. This repo's issues carry no labels. |

**Byte budget, 2026-12-14** (before → after the re-sync and drain 6): `execute.md` 49,585 → 45,221 · `discovery.md` 34,866 → 34,700 ·
`research.md` 17,538 → 36,464 · `retro.md` 13,144 → 18,084 · `execute_close.md` 26,658 → 33,587 · `plan.md` 34,425 → 36,975 ·
`quick-fix.md` 14,000 → 14,834 · `AI_WorkingAgreement.md` 25,195 → 34,761 · `.claude/CLAUDE.md` 19,002 → 27,918 (loaded by every session) · `LOCAL_DELTAS.md`
21,169 → 25,921 · this file 60,106 → about 39,500. New, read only on their condition: `execute_look.md` 8,274 · `execute_workers.md` 7,320 ·
`execute_live.md` 16,841 (not read up front here) · `discovery_measure.md` 5,500 · `oversee.md` 7,190. **Drain 6's own adds are about
2.7 KB upstream and 4.8 KB in `LOCAL_DELTAS`.** `research.md` doubled upstream and is the next one to streamline, there.

---

## Held / deferred

| Item | Held until | Ready-to-apply fix |
|---|---|---|
| The rig baseline and scratch rule (tally, last row) | A run on the library machine confirms the `/tmp` quota and a home-disk scratch path | One clause in the `LOCAL_DELTAS` RUN row |

*(Drain 1's held `.claude/CLAUDE.md` patch landed 2026-10-11: the classifier that refused it accepted the edits in this session. Its *loop unit* item is closed: Phase11 took the shape, a phase whose deliverable is a running loop.)*

---

## Open — needs a lead ruling, not a refiner tweak

1. *(Closed 2026-11-01: drain 4 pushed on the lead's word, upstream to `b8562ba`.)*
2. *(Closed 2026-12-14: upstream streamlined `execute.md`, `discovery.md`, the Working Agreement and the rules file, and moved the web-service text to `execute_live.md`, which this project does not read up front.)*
3. **Should the refiner run the way the IMRSV refiner reports it does?** Its note upstream (`NOTE_FROM_IMRSV.md`, A and B): triage in batches of about twenty, default to decline, three bars, every wave ending at or below the bytes it started with, the lead picking from one screen. Drain 2 used the three bars and still grew every doc. *(Drain 4 ran in two batches of 18 and 10 and took IMRSV's question form; the byte rule was not adopted, and the drain grew.)* **Recommendation:** adopt it into `workflow-refiner.md` upstream, with the byte rule as written — it is the only counter-force on record that held. Its C to F and H were not taken.
4. *(Closed 2026-10-27: the stale staging folder was deleted on the lead's word; 18 lanes PASS on the machine with Unreal.)* ~~**This machine's gate is permanently red on two lanes** (`approval_binds_freeze`, `release_verify`; measured 2026-10-11). The cause is a git-ignored `library/staging/` from 2026-09-24. Three runs asked whether to rebuild or delete it; nobody has said. **Recommendation:** rebuild it (`stage_release.py build`) or delete it, so that a FAIL on this machine means something.~~
5. **Which machine regenerates the tracked `blender/asset_library/MatterLibrary.blend`, and when?** It is behind the tree, and a loader change of 2026-10-11 is not in it. One run held it back on this machine by its own inference. Since: SetAsks found it 27 articles behind and rebuilt it twice on the lead's ask; the Phase11 close rebuilt it by ruling; Stage's dev catalog was 7 days stale the same way. **Recommendation:** the library machine, at the end of every batch, with a Stage re-serve (`serve_to_stage.py --no-restart`); then `LOCAL_DELTAS` §Two machines and `/matter-batch`'s hand back say so, and the tallied *usable elsewhere* section lands with it. **Drain 5 data (three runs, 2026-11-14 → 11-15):** the file had gone 30 days stale before the 14th's rebuild; batch `261114-1` needed its own follow-up rebuild the same day (`ec2830f`); Velvet reached `main` without it (`3ce1029`); no check notices the lag (Open 17(b)). **Updated recommendation, ready to apply:** `/matter-batch` §6 (and `/matter-generate`'s keep) rebuilds the asset file in any commit that adds, renames or retires an article — `tools/conformance/check_asset_library.sh <scratch>`, copied in once it PASSes with the article count up by the batch's rows. *(Not applied: `.claude/skills/*` edits wait on Open 15.)* The tool halves are Open 17.
6. **Is asking before an Unreal launch still wanted when nothing else is using the GPU?** `LOCAL_DELTAS` §Two machines now says: check for a running engine, ask once for the batch only if one is running. That is the refiner's reading of a Phase06 instruction the lead later lifted for one session; confirm or correct it.
7. *(Closed 2026-11-01, drain 4: `execute.md` §STRENGTHEN — where the harness runs a context meter, its bands replace the ~400k number.)*
8. **The dormant `.github/workflows/gate.yml`**: keep it or remove it (carried from drain 1). **Recommendation:** keep. A data point since: a CI with both modules would have caught Phase12's break at the commit.
9. **Product and tool questions carried out of the disposed retros** (not methodology; as of each retro's date, not re-verified): what wrote 8×8 stub textures into `MatterLibrary/textures/` on 2026-09-23 and 09-27 · a committed tool to open the rig's character in the lead's Blender · the rig's seam measure against an interior boundary · a rig sweep row whose value is the article's own printing as a pass · the stand-in check for the masters builder as a gate lane · a `run_all.py` lane that warns when the masters have moved past the pinned runtime · the export add-on not enabled in the lead's Blender · the old author path in the library `.blend`'s history · `doubleSided` left free on a general go-ahead · eight articles whose new control has never been moved in a render · the lead's look at the rig's side view · the empty `docs/Planning/Phases/Complete/ignore/` folder · and from drain 1: does the publication scrub cover planning docs · a small test composition owned here · Blender's `colorSpace:name` in exports · real refraction in USDLiveView. And from drain 3: `wishlist.py review` (classify every `built` row) and `keep --clean`, the by-verdict review rebuilt ad hoc twice (P11 close) · why Unreal draws a white emitter at 0.75 of Storm and Blender, a warm one at 1.12 (batch `261004-1`; unchecked since Phase12's emission ports) · a Set's recorded release while it uses drafts (SM-Q5) · a gate form for a Set root that assembles part files (the platform's A8) · keep or redo on batch `261004-1`'s five rows (the maintainer's). And from drain 4A: `lfs.fetchexclude` for `MatterLibrary/hdris/` so contributors skip 1.1 GB they do not need (P14) · Identity's rename clause, GPA-Q2, before the platform builds on the bare-name key (P16) · re-serve the dev install when a new `matterlib-*-dev.*` tag appears (P17 Thumbnails) · the platform's *Character Library* is about poses; this repo's Phase18 is character materials (P18) · the ruler check advisory for a diagnostic grid; the `s100` thumbnail's "ok" read as keep (P19) · a committed sitting builder with a real light (P21) · a gate that any USD writer supplying a colour picture authors `colorSpace` (P21; Storm S10) · the rig printing which Unreal runtime it resolved, and the runtime carrying its own capability instead of a hand-set `RUNTIME_TINTS_SCATTER` (M7) · RD-P20-3 and RD-P20-4, taken at the agent's recommendation, never ratified · `hdris.py`'s own mtime staling every HDRI thumbnail · `check_determinism.py`'s regen-matches-committed mode, listed by purpose in `ToolingConventions.md` (P13). And from drain 4B: the fit makers re-encoding unchanged pixels into LFS churn (Learnings G2; CharSkins) · the look sheet's measurement as part of `look.py`, not a scratch script (2 runs, P22) · a `look.py` guard for `width × supersample > 3072` · a character test surface from the lead's grid idea (Phase23 Deferred) · `build_snapshot.py --publish` uploading in batches and asserting the release left draft · a dated note on `PlatformDependencies.md` P20 that Studio already builds from this repo's masters (P22) · Emily as the bar beside the look view, never committed (P22) · `LIPS` split by fit, the agent's call (P23) · structures read as a complexion, not a face: the lever for a different person is the mesh (P23). And from drain 5: `look.py --at <rev>` (or `--rev`) for the article, so a sibling's half-built article never blocks a sitting, replacing the `3d594fb` scratch driver whose default column draws the OLD maps (P25, P27 ×2) · `look.py`/`rig.py`'s makeup output folder named by composition, not `__makeup` (a second look overwrote the first; P26) · a committed view or sitting builder (again: Velvet's close Blender scene and the five-sphere comparison were scratch) · a throat-and-jaw camera in `look.py --body` (P27) · the provenance `skin.yaml` that every remake dirties (`evidence:` de-duplicated once; P25) · `unreal/build.sh package` under a clean `PATH` (P26) · the makeup slots have no published Unreal runtime; `unreal-runtime-v7` refuses format 5 (P25, P26) · MediaPipe and SciPy as project dependencies or `uv run --with` (P25) · should the Creator tint reach `fuzz_color` for every pile fabric (Velvet; phase-sized) · judge a tintable article tinted, not only for agreement (`/matter-batch` §3; Velvet) · batch `261113-1`'s review page (§7) never built · the wish list has no priority field; line order now carries RD-ATA-1 · the rebuilt `.blend` is smaller with one more article (assumed the 5.3 save) · `platform/compressed-texture-samplers` is unpushed, the only copy of the sampler work, and still holds pre-cherry-pick velvet commits · the reading beside the AI-skin ruling in `SkinMaps.md`, never put to the lead (P25) · the delit colour (RD-P27-5 overturned) accepted on an alignment verdict, not ruled (P27) · does a new `test_*.py`, which the tool-tests lane runs, count as a new standing gate (P26) · whether F-P25-23's camera-per-region pipeline earns a spec line (P25) · a channel from this library to OMF (P25) · *(Done 2026-11-15, a lead-directed quick fix: the Blender tests run with `--python-exit-code 1` and both still pass; a test past the timeout is a FAIL line and the gate goes on, through `_run_child`, which `asset_library_current` uses too.)* ~~**`tool_tests` passes a Blender test that raises:** Blender exits 0 when a `--python` script raises unless given `--python-exit-code 1` (measured 2026-11-15, Blender 5.3); `asset_library_current` passes it, `_tool_test_runner` does not, and adding it may turn a silently broken test red; and a test that runs past its 600 s timeout raises `TimeoutExpired` out of `run_tool_tests` and ends the whole gate with a traceback instead of a FAIL line (seen 2026-11-15 on a sibling session's uncommitted `test_hdri_cube.py`)~~ · **on the library Mac the USD-tools venv (`USD_TOOLS_ENV`) has no `OpenImageIO`, so `tool_tests` FAILs on `test_codec_ab.py`** (measured 2026-11-15; the test and the lane are unchanged since `e2ffaac`): install it there, or have the test SKIP naming the module.
10. **Owed content fixes (each a `/quick-fix`, not the refiner's lane; all still present 2026-10-11):** *(The leaked platform path in `261026_R_SyntheticSkinAndEyes.md` and the Phase03 doc's platform issue number (twice): removed from the tip 2026-11-15 on the lead's word; both stay in git history.)* · **the tip still names paths inside the platform's private docs repo** in three archived planning docs (`PreStandalone/Readme_2026-07.md`, `PreStandalone/build_plan.md`, `Research/260923_R_StandaloneSetup.md`) and three tool files (`assert_profile.py`, `lcd_usd_edit.py`, `golden/creator_table_lightweight.usda`): the lead's call whether a repo name and path count as private detail · the Roadmap's *Hair That Reads as Hair* entry still says *on cards now* after Phase09 finished cards · `docs/specs/Ontology/Taxonomy.md` still counts *4 Domains and 9 Classes* populated · `tools/conformance/codec_ab.py`'s comment *Hair = Masked's graph* · the docstrings of `tools/conformance/assert_profile.py` and `blender/addons/imrsv_lcd_export/lcd_usd_edit.py` cite the Creator Asset Profile at its old path in the platform's docs · `docs/Planning/Research/261101_R_PlatformSkinAndMakeupAsks.md` links to itself at a path that resolves to nothing (P24; the consumer's passes, so its next pass or a quick fix).
11. **Whose job is a ruling about the library made in a consumer's session?** Drain 3 landed this repo's half (orient sweeps the consumers, `LOCAL_DELTAS` §Separation). **Recommendation:** the consumer also leaves a ledger line on this side when it records one; that is the platform refiner's to adopt, and upstream's once a second producer has the shape.
12. **The deferred additions Phase11 left with no owning phase** (Edges01's curvature input; the library limits F-P11-9, -16, -17; soft coverage on Masked; the rig's surround and gem size): seed a *masters refinement* phase, or leave them in Phase11's ledger until a phase claims them? *(From the P11 close retro.)*
13. *(Closed: both closed into `Phases/Complete/`.)* ~~**Phase13 and Phase14 are numbered and still in `Phases/Future/`** (Phase13 being edited by a live session at drain time). Under the rule drain 3 sharpened, each moves to `Phases/` with its Roadmap pointer, by whichever session holds it. **Recommendation:** the next `/discovery` on each does it in its first commit.~~
14. **Where does a private measurement the library needs live** (the LFS spend, P14)? It cannot enter this public repo. **Recommendation:** the handback only; if it must persist, the platform's private docs, cited here by content.
15. **Are `.claude/skills/*` the refiner's lane?** `.claude/CLAUDE.md` §Lanes does not list them, and a run deferred a product edit to `/matter-batch` because a refiner's held edit sat in it (P17 Thumbnails). **Recommendation:** a skill is product tooling, which any verb edits for its own unit; only its hard rules and hand-back lines are method. One line in §Lanes.
16. **After Phase24, *Eyes in the Shader* or *Skin Layers* first?** The Roadmap runs Eyes first; OMF's input proposed Skin Layers on this subject first (P24 retro; raised in chat, unruled). The lead's.
17. **Adding one material runs an hour of gate** (Velvet ×2, 2026-11-13 and 11-15; the lead: *"why do we compress all textures just to add velvet?"*). *(Tool halves DONE 2026-11-15, a lead-directed quick fix: `run_all.py --only/--skip/--list`, SIGTERM cleanup, the corrected timing; the `asset_library_current` lane on the committed `MatterLibrary.blend`; the verifier's left-the-tree check and its Blender-version WARN.)* *((a) and (b) DONE 2026-11-15, a lead-directed quick fix: the encode cache `library/dds_cache/`, one `prove_tree` for the lane and `--determinism`, `--fresh` before a release, SIGTERM cleanup in `compress_textures.py`. Decided by the lead in its cleanup review: **no parallel encodes** — the encoder container already uses every core Docker gives it and the host shows no idle CPU, so the cold hour is the emulated encoder, not idle cores; **after an encoder upgrade, delete `library/staging/matterlib-dev/`** — the dev server re-makes a `.dds` only when it is older than its PNG, so it keeps the old encoder's files (kept over dropping that check); **an HDRI's cube is not cached** (about 2 GB for 59 skies, built once by the dev server anyway); **the tools that wrote through a fixed `<file>.tmp` (four, and the HDRI thumbnail a later review found) now use their writer's own name** — one helper, `tools/releases/atomic_write.py`, which the encode cache uses too; **no prune yet** — a changed texture's old entry stays (about 2 MB each), so delete the folder if it grows, or prune at the end of a full run if that becomes routine; **the warm run's copy-to-validate and staging's second hashing stay** (seconds).)* ~~**(a)** a content-hash cache, or a changed-since-a-revision scope, in the `compression` and `staging` lanes, so one `run_all.py` call covers adding an article without naming lanes or textures · **(b)** `compress_textures.py --determinism` (the one-article command the docs now name) still leaves its temp pair on SIGTERM — move the twice-compress-and-compare into one `compress_textures` function both callers use, with the signal handling there (not done 2026-11-15: a sibling session was editing that file)~~ **Still open:** **(c)** the method half: one named *one-article check set* in `/matter-batch` §6 and a branch landing (`--skip compression,staging`, the article's own textures, the asset-file rebuild), and the Blender version recorded once in `docs/ToolingConventions.md` for the verifier to compare against. Waits on Open 15.
18. *(Closed 2026-12-14 by the re-sync: `research.md` §Hard rule — a thread that makes, shows and fixes one result is building, and is offered as a phase.)*
19. *(Closed 2026-12-14: the `.gitignore` line is committed, `f5b0314`.)* Still wanted: `tool_tests` naming the unmounted drive instead of raising `FileExistsError`.
20. **Does *"4k is plenty right now"* (Phase27's body) bind Phase28's hands and feet and `SkinMaps.md`'s 8K set?** If yes, it belongs in a research `## Resolved`, since it reaches past one phase. The lead's.
21. *(Closed 2026-12-14, the lead: "strike the paused skin work line from the Roadmap". Phase28's own entry keeps its pause.)*
22. **`PlatformDependencies.md` is about 110 KB, past one read**, and every research on an ask opens it. **Recommendation:** a `/quick-fix` that moves the prose of `DONE` and `DROPPED` rows to an archive file, leaving the id, one line and the status.
23. **Is a new master token (`HairStrand`, `Skin`) discovery's call?** Both were minted that way, marked *unless the lead says otherwise*. **Recommendation:** yes, as now.
24. **Research findings with no Roadmap entry:** *Skins for the New Body*, *Eyes for the New Body* (`261211_R_SkinAndHairOnTheNewBody.md`), a second glow colour for darker skins (`SkinMaps.md`'s dated Todo). Is Phase28, on the old body, withdrawn? The lead's cut.
25. **The input note pushed into the retired body project's repository** is linked from two asks: leave it or remove it? **Recommendation:** leave it.

**Owed small tool fixes from drain 6 (each a `/quick-fix`):** `assemble_mtlx.py` takes a licence from a recipe under `MatterLibrary/local/` and refuses one that states none (5 hand repairs in 2 runs) — **later, the lead, 2026-12-14:** the one bought test skin is a short-lived placeholder and nobody outside sees it yet; do not offer it again unless another bought asset comes in or the first public release is being prepared · `tools/parity/drivers/unreal.py` checks a job's format before it launches the editor · a test that reads a shipped product picture makes its own (`test_g8_size.py`, now on the teeth picture) · the old-body skin makers still write the removed names: keep, park or delete (the lead's) · the card article `Hair_DarkBrown` reads as a plastic cap: remove it? (asked once, unanswered) · the served-library check with a local article present, read and never run (`PlatformDependencies.md` P39).

## Upstream queue

Portable fixes belong in [`PeteSmalls/agentic-engineering`](https://github.com/PeteSmalls/agentic-engineering),
not only here. Edit the local copy and upstream together so the re-sync is a no-op, then bump
the recorded SHA in `AGENTS.md` §Heritage — **and treat an unpushed upstream commit as not
landed: check `git merge-base --is-ancestor <sha> origin/main` in the upstream clone at the
start of each drain.**

- *(2026-12-14: drains 5 and 6 pushed, `effbbf9` and `070a64b`.)*
- **For upstream `workstation/README.md`** (2026-12-15, re-sync to `6283ef2`): it says to *copy* `apply_edits.py` and `agent_report.py` into each project, which no project here has done, so three carried rules pointed at a `LOCAL_DELTAS` row nobody wrote. This project names them in the clone instead (one copy, as OMF's plan for the Codex facts has it). Upstream picks one, and the carried rules could name the tool by its upstream path.
- **For the upstream namer** (`workstation/claude/hooks/session_name.py`), not checked against its rewrite since: `--next "/research <Topic>"` from a phase session named the phase's next session, not `R_<Topic>` (P25); optionally teach it `/matter-batch`.
- **A cross-repo session's retro** (MatterSitePipeline's question): friction with this repo's machinery is filed here; friction met in a sibling repo goes to that repo's inbox.
- **The upstream clone is a shared tree too.** Another project's refiner committed into it mid-drain on 2026-10-11, and files prepared from the earlier tip were written over three of its changes and pushed; `d271d0c` restored them. **`git rev-parse HEAD` in the clone immediately before writing any file prepared from an earlier read of it** — `git status` cannot show a commit that has already landed.

## Recurring themes

- **A claim recorded as checked when the check could not see it.** A dead check, a stand-in, a clipped comparison, a fixture that cannot carry the property, a stale footer, an unrun build. Twenty-odd items across both drains; now a rule at discovery, at execute and in quick-fix. Watch whether the discovery-time check holds.
- **The lead asked to approve instead of shown.** Four rebukes in five phases. The counterweight is now in `execute.md` and the close; watch for over-correction (a run that stops asking a real product fork).
- **Two machines.** Stale checkouts, a tool that does not run where the step runs, a gate that reads differently, a runtime owed and unrecorded, a tracked file with no owner. `LOCAL_DELTAS` §Two machines is new; it restates measured state, which is the kind of row that goes stale.
- **The lead's rulings live outside the spec.** Still true (the GPU instruction lived in a closed phase doc), though this batch had fewer misses.
- **Rows that restate tree state go stale.** Two more this batch. The learnings row no longer lists anything.
- **Research into a batch of quick fixes is now the common unit here**, not the phase: four inbound-ask docs in a week, and five of drain 3's six retros. The verbs were written for one fix at a time.
- **An agent's reading stored as the lead's ruling.** A gloss quoted as the ruling, a by-reference yes carrying unstated consequences, contract words standing in for the lead's model. The rule now sits in the Working Agreement, where every verb reads it; watch whether a gloss still gets quoted.
- **The library and its consumers drift apart between sessions.** Rulings, asks and ledger ids made on one side and not seen on the other. `LOCAL_DELTAS` §Separation now has orient sweep for them; Open 11 holds the consumer's half.
