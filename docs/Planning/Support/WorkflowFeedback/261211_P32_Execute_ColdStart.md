# Workflow Feedback — Phase32 Strand Hair / execute / cold start

| | |
|---|---|
| **Verb** | `execute` |
| **Unit** | Phase32 Strand Hair; it also opened Phase33 on the lead's order |
| **Mode** | cold start, one session, no resume |
| **Outcome** | done: three steps built, every click passed, the gate green. READY FOR CLOSE; the close waits for Phase33 (`ML_P33_E1`, running) |
| **Shape** | behavior-touching (a ninth master, a runtime loader, a look tool) |
| **Confidence** | Ran fully: build, try, strengthen. **Not exercised:** the close, the push, a serve to Studio, the packaged runtime's refusal of strands. |
| **Date** | 2026-12-11 |

---

## Items, ranked

### 1 — I told the lead two pictures matched on a number that could not have shown otherwise `[self-error-doc-could-prevent]`

**Grounding.** I reported the tint as exact, "0.01 of 255", in chat, the phase doc and a commit message. It was a signed mean, where opposite errors cancel. The per-pixel difference was 0.85. The conclusion survived only because I later drew one article twice and got 0.85 as well; two really different browns read 3.5. `execute.md` already says a comparison must be able to fail. It does not say what makes a picture comparison one.

**Proposed fix.** *"'These two pictures match' is three numbers: their mean ABSOLUTE difference, the same for one subject drawn twice (the noise), and the same for two subjects that should differ."*

**Where it'd live.** `execute.md` §Verify, the ad-hoc check row.

---

### 2 — A red lane with one known cause hid a second one for the whole run `[doc-gap]`

**Grounding.** `tool_tests` was red because a drive was not mounted. I told the lead three times that the drive was the reason. With it mounted, the same test still failed: it reads a skin picture that the quick fix earlier that day had deleted. That run had also recorded the lane as "red before and after", so its own breakage was invisible to it. The doc says a check that could not start is absent coverage. It does not say the stated cause is then only the first one.

**Proposed fix.** Two lines. *"A check that could not start proves one cause, never the only one: say 'stopped by X, unread past it'."* And for a run that deletes files: *"grep the tests for each deleted name; a test already red cannot tell you."*

**Where it'd live.** `execute.md` §Verify, the baseline row; `quick-fix.md`.

---

### 3 — Licensed test material has no written route, so it was raised as an obstacle `[doc-gap]`

**Grounding.** The lead asked for a licensed test skin. My first words were that it cannot go into the public repo. The lead's reply, as a note: we are testing, this keeps holding us back, the goal is proof in Studio. The route was there all along: a git-ignored folder in the working tree reaches every local tool, and Studio is served from that tree. Only the push is off the table.

**Proposed fix.** *"Licensed test material: put it in a git-ignored folder in the working tree, use it everywhere locally, say once that it is not pushed. Never open with the licence."*

**Where it'd live.** `LOCAL_DELTAS.md`, a row beside the "artifact a person reaches" one.

---

### 4 — Asking for a skin "in the library" meant picking it in Studio, and I wrote the Brief without that `[self-error-doc-could-prevent]`

**Grounding.** My Phase33 Brief described an article that waits for pictures, bound to six parts by hand. The lead added in the next message that they need to select and load the skin in Studio. That turned the design round: the entry must carry its pictures, and how one pick reaches six tiles became the first risk.

**Proposed fix.** For a Brief whose outcome is seen in an app: *"name the act in that app (pick, load, drag) before the design. 'It shows there' is not an act."*

**Where it'd live.** `discovery.md`, First human test.

---

### 5 — About 300k of context went before the first picture `[self-error-doc-could-prevent]`

**Grounding.** The core docs, the verb and the deltas are long, and I then read whole source files (the runtime, the driver, the builder) and two engine greps that returned full paths on every line. The first render landed near 305k. The session passed every click, then had no room for Phase33 and needed a hand-off.

**Proposed fix.** *"Reading code to change it: the functions the Brief's build map names, by symbol. A grep over the engine uses `-h` or a relative root."*

**Where it'd live.** `execute.md` §Before you touch anything, item 2.

---

### 6 — I gave the lead two numbers I had not measured `[self-error-doc-could-prevent]`

**Grounding.** "An hour or so" for remaking the library pictures, said three times, from 25 s × 124. It took 20 minutes: the hair pictures I timed were the slow ones. And the last handback split the unpushed commits as 22 and 13; this run made 11, and the rest were there before it.

**Proposed fix.** None needed beyond the existing re-measure row. Recorded as a repeat of it.

**Where it'd live.** Nowhere new.

---

## Keep these

- **"Fix the surface" before a sitting.** The probe's grey hair was the look view's lights, not the material. Finding that first saved a click on a false fault.
- **Testing the lead's own guess beside today's picture.** They said "thin"; the same head with thicker hairs and with three times as many settled it in one picture.
- **One labelled picture a question, with what *right* looks like printed on it.** Every click here was answered in one line.
- **Old build against new build, hashed,** to show the other masters did not move. It took one background job.
- **Opening the next phase with its Brief and starting its session** when the lead adds scope near the context limit.

## Dead weight

- The task-tracker line in §Keep the lead oriented: never used; three steps and a ledger were enough.

## Open questions

- The old card article `Hair_DarkBrown` reads as a plastic cap. The lead was asked whether to remove it and did not answer. Re-raise at Phase32's close.
- The pinned Unreal runtime has no `HairStrand`. Publishing a new one needs the lead's word, at the push.
