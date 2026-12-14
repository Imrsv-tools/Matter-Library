# Workflow Feedback — P35 / Execute + Close / Resume

*Not a continuation of `261214_P35_Execute_ColdStart.md`: a second, distinct run (`ML_P35_E2`). It confirms or answers three of that file's items, named below.*

| | |
|---|---|
| **Verb** | `execute → close` |
| **Unit** | `P35` (Skin on a Profile) |
| **Mode** | resume run 2, on the machine with Unreal |
| **Outcome** | done: the owed checks closed, test runtime v13 published, the phase closed and pushed |
| **Shape** | doc-only (no code or article changed); Unreal packaging and renders |
| **Confidence** | Ran fully: the owed checks, the publish, the close. Not exercised: Build of new code, a look sitting. |
| **Date** | 2026-12-14 |

---

## Items, ranked

### 1 — "End the turn and wait for the notification" hides a job that has hung `[doc-gap]`

**Grounding.** I backgrounded the runtime package and ended the turn, as `execute.md` rule 3 says. The harness's `rm` stand-in was spinning inside Unreal's link script: the job could never finish, so the notification could never come. About 20 minutes were lost, and the lead found it: *"is something happening?"*, later *"I think it hung again"*. The previous run's retro and its message to me had both named this exact hang before I launched. I read the warning and launched with nothing watching for it. The tripwire's only exception is a task reported stopped or killed, not one alive and stuck.

**Proposed fix.** Rule 3, beside the broken-signal exception: *"A job with a KNOWN way to hang is launched with a watch on that signature (a `Monitor` until-loop matching the stuck process or a log that has stopped growing, as well as the finish). And every long job is launched with its expected duration; at twice that, one look is owed, not forbidden."*

**Where it'd live.** `execute.md` rule 3 (portable).

---

### 2 — The box's queue can be held by a job that is only waiting `[doc-gap]`

**Grounding.** Following the previous run's item 2, everything here went through the claim script. The consumer's session then held the claim for about 10 minutes while its script waited, idle, for the machine to go quiet. My package sat behind it, and from the lead's side that looked like a second hang. One message to that session and it moved its wait outside the claim.

**Proposed fix.** With the §Two machines line the previous retro proposes: *"Wait for your own preconditions BEFORE taking the claim; hold it only while working. When queued, tell the lead who holds it and for how long."* The status command's *holder* line gives both.

**Where it'd live.** `LOCAL_DELTAS.md` §Two machines.

---

### 3 — A missed "before" picture can come from the published runtime `[doc-gap]`

**Grounding.** The previous retro's item 3 reports the before/after of the stone, eye and mouth as unobtainable without building the old builder again. It was obtainable: the pinned runtime IS the builder before the change. I packaged the tree (owed for the publish anyway) and ran one job through both packages, twice each. About a minute of rendering closed the deferral with equality to the last float, where the record had been resting on construction and partial numbers.

**Proposed fix.** `LOCAL_DELTAS.md`, the test-runtime row: *"The pinned runtime is also the baseline: a 'nothing else changed' claim about a master is one job through the pin and through a new package, two launches each, with a control that must move."* This softens the previous item 3; its rule (take baselines before the first edit) still holds where nothing published holds the old state.

**Where it'd live.** `LOCAL_DELTAS.md`, the publishing-producer row for the runtime.

---

### 4 — An open question in the phase doc was not in the handover's list of what was left `[self-error-doc-could-prevent]`

**Grounding.** Q-P35-6 (does the new slab draw makeup and a fade?) was *open; it is 35.2's first render*. The first render came and went, the question stayed open, and neither the ledger's deferrals nor the handover message listed it. I met it by accident while correcting the asks doc, whose Status said *unverified*. The close's row A reads the `DEFER:` lines, so it would have passed over it.

**Proposed fix.** `execute.md` §Keep the lead oriented, the *routed to a later step is a deferral* rule: *"The same for a row of the Brief's Open questions: one a step was to answer is closed by that step's ledger row, or becomes a `DEFER`."* And `execute_close.md` row A: the deferral ledger also walks the phase doc's Open questions table.

**Where it'd live.** `execute.md` · `execute_close.md` row A (portable).

---

### 5 — One question naming three acts got one complete answer `[doc-gap]`

**Grounding.** The previous retro's item 6 proposes splitting acts between `▶` and `Blockers`, because a sitting and a push in one line got an answer to only one of them. My `▶` was a single question naming push, publish and close, and the lead answered all three in kind. The difference: all three were lead-only acts on work already judged, with no verdict to give in between.

**Proposed fix.** Narrow that item's rule: *"Never put a verdict and an act in one `▶`. Several acts that follow from each other may share one question that names each."*

**Where it'd live.** `AI_WorkingAgreement.md`, the `▶` bullet (portable).

---

## Keep these

- **A record is a claim, and a result too clean is a claim too** (`execute.md` §Verify). Zero difference contradicted our own learning on launch-to-launch noise, so I checked that the two builds differ and that the control moves before recording it. It held, and the learning got a *Reevaluate*.
- **Confirm the check can fail.** My first search for the compiled budget matched nothing; read as *no problem found*, it would have closed the deferral on an empty grep.
- **Read what a process is before ending it.** The stuck helper was the harness's own delete guard. Reading both scripts showed that ending it leaves a file behind and deletes nothing, so the guard's purpose stood.
- **Commit attribution stated once in `.claude/CLAUDE.md`.** The harness asked for a co-author line twice this session; the file settled it.
- **The sibling's corrections by message.** Three exact edits with their anchors, applied in one pass.

## Dead weight

- `execute_close.md` is long for a phase whose rows B⁺, C and D's CI half do not apply here (no Wave, no issue, no CI). I read all of it to learn that. The skip lines help; they sit inside the cells.

## Open questions

- A second glow colour for the darker skins, and what a skin's maker can adjust, have homes (`SkinMaps.md`'s dated Todo, the asks doc) but no Roadmap entry. Whether to seed one is the lead's.
- The Roadmap still opens `## Active` with *"The skin work, Phase28 included, is paused (the lead, 2026-11-09)"*, after two skin phases have closed. Its wording is the lead's ruling, so I left it.
