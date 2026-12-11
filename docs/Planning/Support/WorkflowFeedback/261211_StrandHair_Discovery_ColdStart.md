# Workflow Feedback — Strand Hair / discovery / cold start

| | |
|---|---|
| **Verb** | `discovery` (seed and Pass 1 in one run) |
| **Unit** | Phase32 Strand Hair (unnumbered until the hand-off) |
| **Mode** | cold start |
| **Outcome** | done: Brief ready (`7c328e0`), numbered (`6634ea6`), `ML_P32_E1` building |
| **Shape** | behavior-touching (a new master) |
| **Confidence** | Ran fully: discovery, the premise probe, the hand-off. **Not exercised:** the Brief's steps; `ML_P32_E1` is the test of them. |
| **Date** | 2026-12-11 |

---

## Items, ranked

### 1 — A "cannot" in the research would have sent the first look to the wrong place `[doc-gap]`

**Grounding.** The research said the library cannot draw strands, so the first look is Studio's. The lead had also ruled that nothing goes to Studio before the hair is done. Together those left no place to judge the hair. About 25 minutes of probing in a scratch copy of the library's own Unreal project drew 32,000 hairs, and the first click moved home. `discovery.md` says to grep an inability claim; grep agreed with the claim, because it was true of today's code. Only asking *"how big is the missing piece?"* broke it.

**Proposed fix.** Beside the absence/inability rule: *"A 'cannot' about our own tool is a size, not a wall: say what is missing and how long it would take, before routing the first human test around it."*

**Where it'd live.** `discovery.md` §Discovery discipline; a line in `research.md`.

---

### 2 — One picture of a state gave a wrong answer; the repeat fixed it `[self-error-doc-could-prevent]`

**Grounding.** At half fade the hair was gone, and I told the lead so mid-run. The next run had hair at 25 % and none at 2 %. A third run, each setting twice in a fixed order, showed the truth: the fade does nothing, and the first use of a new material draws no hair. Learnings Unreal U7 already records that first-use fault for other parts.

**Proposed fix.** *"A probe whose result is an absence (nothing drawn, nothing moved) is run twice in one launch, with a known-good setting before and after, before it is written or said."*

**Where it'd live.** `discovery.md`, the premise-probe bullet.

---

### 3 — Reading took about 320k of context before the first probe `[self-error-doc-could-prevent]`

**Grounding.** I read a 97 KB phase doc of the consumer's nearly whole, when its live block and one step held what I needed, plus whole spec and log sections in wide parallel calls. The build could not then run here. The read list says what to read, not how much.

**Proposed fix.** *"Another project's phase doc: its live block, its Resolved table and the step that consumes from you, by grep. Not the whole file."*

**Where it'd live.** `discovery.md` §Read, or `LOCAL_DELTAS.md` §Separation.

---

### 4 — A ready phase with no number cost a round trip `[doc-gap]`

**Grounding.** The `▶` gave a file path and prose about putting a number in its place. The lead: *"Number it next and we can start it."* The number was never in doubt: next free is 32.

**Proposed fix.** *"An unnumbered phase at BRIEF READY: the `▶` is one line, 'Number it Phase<next free> and start it?'. A yes numbers, moves the doc and starts the session."*

**Where it'd live.** `discovery.md` §Hand-off.

---

### 5 — The machine's one-heavy-job claim is not written here `[doc-gap]`

**Grounding.** The consumer's docs record that overlapping Unreal builds once took the desktop down, and its `box-claim.sh` serialises heavy jobs. I found it only by reading their phase doc, and ran every build under it. `LOCAL_DELTAS.md` gates on a running editor only, which does not see a compile. The box was free each time, so it was not tested under contention.

**Proposed fix.** In the GPU row: *"a build or an Unreal launch also goes through the platform's `box-claim.sh run`."*

**Where it'd live.** `LOCAL_DELTAS.md` §Two machines.

---

### 6 — A refused job cost seven minutes of shader compiling `[doc-gap]`

**Grounding.** The probe's job asked for a fade under the look view's job format. The runtime refused it, correctly, but only after the editor's first launch had compiled its shaders.

**Proposed fix.** The driver checks a job's format against what it asks for before it launches anything.

**Where it'd live.** A small tool fix in `tools/parity/drivers/unreal.py`.

---

## Keep these

- **The seed as its own commit, then straight into Pass 1** — it fitted an unnumbered phase the lead had opened.
- **"A premise probe runs against this project's artifact"** — the probe used our builder and our look view, so its code is what step 1 copies.
- **Keeping cited evidence outside the job folder**, with its commands beside it.
- **The fresh-session rule at hand-off**, and the session namer.

## Dead weight

None.

## Open questions

- The skin items the lead accepted went to `ML_P32_E1` by message and into the research doc; the message was not confirmed read when this was written.
- *Skin on Six Tiles*, *Skins for the New Body* and *Eyes for the New Body* are still only in the research doc. Their Roadmap places are the lead's.
- The test hairstyle shows scalp at the crown. That is its maker's to fix, and nobody has told them.
- The probe folder is 2 GB. It can go when Phase32 closes.
