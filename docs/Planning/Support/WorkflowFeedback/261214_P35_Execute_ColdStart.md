# Workflow Feedback — P35 / Execute / Cold start

| | |
|---|---|
| **Verb** | `execute` |
| **Unit** | `P35` (Skin on a Profile) |
| **Mode** | cold start (`ML_P35_E1`), on the machine with Unreal |
| **Outcome** | suspended — both deliveries and the skins' move to the new master are on origin; one click passed; two checks and the close are left to `ML_P35_E2`, which is running |
| **Shape** | behavior-touching |
| **Confidence** | Ran fully: Build, Try (one sitting), part of Strengthen, three pushes on the lead's word. **Not exercised:** the close, the runtime publish, the thumbnails. |
| **Date** | 2026-12-14 |

**Three corrections are owed to the live Phase35 run** (`ML_P35_E2` was started before this file was written, so the phase doc is its to edit; also sent to it by message). They are in §Open questions.

---

## Items, ranked

### 1 — On the machine with Unreal, saving an article is publishing it to the consumer's app `[doc-gap]`

**Grounding.** The Brief's order for 35.2 moved four skin articles to the new `Skin` token *before* the click. On that machine the served dev install is links into this working tree. Within minutes the consumer's app drew every skin as its missing-material stand-in (a flat white face), measured and reported by the consumer's live session, not noticed by me. I put the articles back, set the master in the look view's job instead, and split the delivery: builder and token lists first, the articles last, after the consumer said it draws the token. `LOCAL_DELTAS.md` §Two machines says the served install *is* the consumer's runtime, but as a fact about serving, not as a rule about what an uncommitted edit does.

**Proposed fix.** In §Two machines: *"On the machine with Unreal an article edit is live in the consumer's app at the next read, committed or not. An article must never state something the consumer cannot draw yet (a new master token, a new input): teach the tools first, judge the look by setting it in the look view's job, and move the articles in a last commit after the consumer says it takes it."* And in `discovery.md`'s step-order check: a step that adds a token orders *the consumer takes it* before *an article declares it*.

**Where it'd live.** `LOCAL_DELTAS.md` §Two machines (local); the ordering line may be portable (`discovery.md`).

---

### 2 — The shared box has a queue, and nothing in this repo names it `[doc-gap]`

**Grounding.** `LOCAL_DELTAS.md` gates a launch on `pgrep -lx UnrealEditor`. That check passed, and my editor-target build and two master commandlets still collided with the consumer session's builds: it saw them only by `ps`, held its own job, and asked twice that mine go through the box's claim script (the consumer's repo holds it). Phase33's local README mentions the script for one render; no doc here says builds and commandlets use it too. Once everything went through it, the two sessions queued with no messages.

**Proposed fix.** §Two machines: *"Every Unreal build, commandlet and render on the machine with Unreal runs under the box's claim script (name the path in the handback, not here), with `--wait`. `pgrep` is the fallback when the script is absent."* Note beside it that a harness background task ends at its time limit, so a long `--wait` belongs in a detached launch.

**Where it'd live.** `LOCAL_DELTAS.md` §Two machines.

---

### 3 — A baseline the step's evidence compares against must be taken before the first edit, and the Brief did not list it `[self-error-doc-could-prevent]`

**Grounding.** The Brief's 35.2 evidence was *"a stone, an eye and the mouth before and after, by number within the tolerance"*. I rebuilt the masters with the edited builder before taking any *before* picture. Getting one afterwards means building the old builder again and rendering twice on a shared GPU, so the check ended as a numbered deferral resting on construction, the consumer's partial measurement and the lead's eye. The Brief's *Not verified, execute's first act* listed the gate's and the exporter check's baselines only.

**Proposed fix.** `execute.md` §Before you touch anything: *"Walk the step list's evidence lines; every one that says before/after, unchanged or within tolerance names a baseline. Take each before the first edit, or say at kickoff that it will be argued by construction."*

**Where it'd live.** `execute.md` (portable).

---

### 4 — The harness's delete guard spins inside Unreal's link script `[doc-gap]`

**Grounding.** Building the editor target from the session, the link script's `rm` of a temporary file resolved to the harness's `rm` stand-in, which ran at 99 % CPU for two minutes on one file, twice (two files). The module had already linked. I ended each process by PID and the build reported success. A sibling session saw it first.

**Proposed fix.** A `docs/Learnings/ClaudeCode/` entry: the symptom (`ps` shows `.claude/rm-guard/…/rm <a build intermediate>` at full CPU under `Link-*.sh`), that the linked module is already in place, and that the lead can run the build from his own shell for a clean finish.

**Where it'd live.** `docs/Learnings/ClaudeCode/`.

---

### 5 — Reassembling a local test article rewrites its licence line `[doc-gap]`

**Grounding.** The assembler stamps `CC0-1.0` on every article. The local licensed test skin carries *"Licensed, this machine only"*, set by hand. I reassembled it four times this run and restored the line by hand each time; the first time I caught it only because I diffed the file. No tool or doc names the step.

**Proposed fix.** Either a line in `ToolingConventions.md` §Entry points beside the local-articles row (*"reassembling one resets its licence line: set it back"*), or a recipe-level `_local` flag the assembler honours. The second is a code change for a quick fix.

**Where it'd live.** `docs/ToolingConventions.md`; a quick fix for the tool.

---

### 6 — My `▶` carried two acts, and the lead's one-word answer covered one `[self-error-doc-could-prevent]`

**Grounding.** The first handback's `▶` asked for a verdict on the pictures *and* the word to push. The lead answered *"looks good"*. The working agreement's rule (a general go-ahead never covers a lead-only act) kept me from pushing, correctly, at the cost of a second round trip. The rule that a `▶` is one command exists; a sitting plus a push reads as one thing from inside the run.

**Proposed fix.** `AI_WorkingAgreement.md`, the `▶` bullet: *"A sitting and a push are two acts. Put the sitting in `▶` and the push in `Blockers`, worded so one word answers each."*

**Where it'd live.** `AI_WorkingAgreement.md` §Working With the Lead (portable).

---

## Keep these

- **Confirm a control can fail** (`execute.md` §Verify, the ad-hoc check row) — my *scatter off* control drew the identical picture (weight 0 changes nothing on a profile slab), and the ×5 control barely moved. Both flags sent me to an exaggerated-profile probe before the sitting, which showed the profile does scatter and that the picked numbers are simply a small glow.
- **Compare the set, not the tally** — every gate run was diffed line by line against the baseline; the only differences were the skins' token and one box line (the consumer's app running).
- **Say before the sitting what the surface cannot show** — the ear view showed no glow on either master; the sheet said so on the picture and the lead judged what it could show.
- **Push your tip by value after reading every line of the range** — two sibling commits sat under mine on the first push and a consumer's commit between mine on the third; each was named to the lead first.
- **Read back the commit** — every commit's file list and count was reconciled; one unverified sentence (*"inside the default budget"*) was caught in the ledger before its commit because the row had to name what was measured.

## Dead weight

None.

## Open questions

**Corrections owed to the live Phase35 run (`ML_P35_E2`), in `docs/Planning/Phases/Phase35_SkinOnAProfile.md` and two docs beside it:**

1. *The second and third pushes are not in the ledger.* After the row **35.2, the articles**, whose Next cell reads *"push, asked once; …"*: the push happened on the lead's word (*"push"*, 2026-12-14); origin holds the articles' move, the platform's addendum and the sittings' record. Nothing is unpushed but this retro.
2. *`docs/Planning/PlatformDependencies.md`, row M18:* the words *"(the same day; push owed)"* are stale: it is on origin. *Runtime owed* still stands.
3. *`docs/Planning/Research/261214_R_PlatformSkinOnAProfileAsks.md` §Status:* *"(2026-12-14, push owed)"* and the `▶ Next` line (*"the push of the articles' move and of the addendum"*) are stale: both are on origin; Next is the phase's close.

**For that run, not corrections:** the look-view script and the four click sheets are local, beside Phase33's view, in a folder named for this phase; the view sets the master in the job, so it also works with articles on either token. The consumer's session reported that its app build had been copying this repo's git-ignored local test articles; the fix is the consumer's and was put to the lead there.

**Unsure:** whether item 1's ordering rule is portable. It needs a consumer that reads the working tree live, which is this project's arrangement on one machine.
