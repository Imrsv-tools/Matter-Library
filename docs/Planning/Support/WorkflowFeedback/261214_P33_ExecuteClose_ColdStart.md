# Workflow Feedback — Phase33 A Skin That Wears Pictures / execute → close / cold start

| | |
|---|---|
| **Verb** | `execute` → `execute_close` (the close covered Phase32 too) |
| **Unit** | Phase33; Phase32's close |
| **Mode** | cold start, one session, no resume |
| **Outcome** | done: the lead picked the skin in Studio, *"Looks right"*; both phases closed and pushed (`ffef39a`); Issue #9 answered; the platform has since adopted the strand hair |
| **Shape** | behavior-touching (an article, the assembler, the serve tool) |
| **Confidence** | Ran fully: build, try, the close, the push, the note to the platform. **Not exercised:** the compression lane; the platform's served-library check, read and not run (item 5); the skin on legs and feet. |
| **Date** | 2026-12-14 (the run was 2026-12-11) |

---

## Items, ranked

### 1 — A fact in the hand-off was true of an older file, and I baked on it `[self-error-doc-could-prevent]`

**Grounding.** The notes said the colour pictures were already on the body's tiles. I reused that job's own map for all five layers. The first render had a smooth forearm and hard edges at the wrist and shoulder: the character's map had moved since, for the arms, part of the head and the nails. A ten-line comparison of the two maps found it at once; it came after the bake, the compose and a render instead of before. The Brief had marked the pictures' encodings "not checked" and said nothing of the map.

**Proposed fix.** *"Reusing a file made for another version of a mesh: compare the two maps corner by corner before the first bake. Same faces is not same map."*

**Where it'd live.** `execute.md` §Verify before edit, as one row; or `docs/Learnings/` if judged local.

---

### 2 — Studio can be judged by an agent, and no doc here says how `[doc-gap]`

**Grounding.** `LOCAL_DELTAS.md` says a character's look is judged in Studio. It does not say an agent can take the picture. I found the way by grepping the platform's source: start its Stage by script, add a character and pick a material over its text interface, then launch Studio with `imrsv.dev.stills`, which opens a composition, writes stills and quits, about 25 seconds each. That caught two faults of my own scene before the lead saw it: magenta hair and washed-out light.

**Proposed fix.** A row: *"To see a material in Studio yourself: the platform's `run-daemon.sh` and its `set_prim_material`, then `run-game.sh -ExecCmds=\"imrsv.dev.stills <copy> <camera>\"`. It writes to the composition, so use a throwaway copy."* The probe scripts are in `~/Documents/Unreal/Probes/ML_Gen9Skin/`, except the two that drive Stage, which went with the job folder.

**Where it'd live.** `LOCAL_DELTAS.md`, the "artifact a person reaches" row.

---

### 3 — "Pushed" and "published" did not tell the lead what they could use `[doc-gap]`

**Grounding.** My handback opened with the required state line and listed the hair as a later platform step. The lead still asked twice: are the colours published and pushed so they work on strands now, then whether the master exists and Studio only needs to add it. The answer was one sentence about Studio. The format asks for the state of the repository, not of the thing.

**Proposed fix.** After the state line, for work a consumer uses: *"Usable now in: Studio on this machine. Not yet: strand hair, until Studio builds in the master."*

**Where it'd live.** `AI_WorkingAgreement.md` §Working With the Lead, the state-line rule.

---

### 4 — About 450k of context went before Studio drew anything `[self-error-doc-could-prevent]`

**Grounding.** The third run in a row to report this. The first bake came at about 310k. The largest single reads were the platform's sources and phase doc, whole sections at a time, to answer one question: how does a pick reach six tiles? An open issue in the platform's tracker, filed the same day, held most of the answer, and I opened it after that reading.

**Proposed fix.** *"A question about what a consumer's app does: search its open issues first, then its code by symbol."*

**Where it'd live.** `LOCAL_DELTAS.md` §Separation, the "asked what a consumer does" line.

---

### 5 — I checked that publishers cannot see a local article, and not who checks the served list `[self-error-doc-could-prevent]`

**Grounding.** The serve tool now adds local test articles to Studio's list. I tested the publishing side. I had also printed the platform's check that the served list equals the checkout, in the same session, and did not connect the two. It must fail while a local article exists. Found while writing this; now `PlatformDependencies.md` P39.

**Proposed fix.** None to the rule: `execute.md` §Verify already says to grep for what reads a changed shape. Its examples are all readers in production; add *"and every check that compares it"*.

**Where it'd live.** `execute.md`, the "data VISIBLE / SHAPE" row.

---

### 6 — The assembler stamps every article CC0, a licensed one included `[doc-gap]`

**Grounding.** The licence is a constant in `assemble_mtlx.py`. My local skin came out declaring CC0-1.0 and was served that way for a few minutes. I corrected the file after assembly, by a line in the local install script, so any other route to rebuild it brings CC0 back.

**Proposed fix.** A small tool fix: a recipe under `MatterLibrary/local/` must state its own licence, and the assembler refuses one that does not.

**Where it'd live.** A quick fix in `tools/converters/assemble_mtlx.py`.

---

### 7 — A note to another session needs a channel when that session is Codex `[doc-gap]`

**Grounding.** The lead said to send the platform's session a note. It runs in Codex, which this harness can neither list nor message. I filed an issue in the platform's tracker, named the waiting step and gave the lead one line to paste. The platform closed the issue with the result three days later, so it worked.

**Proposed fix.** *"A note to a consumer's session: message it if it is listed; else an issue in its tracker naming the step that waits, and one line for the lead to paste."*

**Where it'd live.** `LOCAL_DELTAS.md` §Separation.

---

## Keep these

- **"Settle this FIRST; it decides the article's shape"** in the Brief. It ended in one article on one map before any picture was made.
- **The first-click target.** The lead had Studio open on the skin about 22 minutes after the session started.
- **"Can the surface show the thing judged?"** It is why the hair came off and the lights came down before the sitting.
- **The close word as the push word**, with the exact range and what stays private said beside it.
- **The filtered stage for a shared `.gitignore`.** Another session's line stayed out of my commit.
- **A test beside the structure:** local articles live where no publisher looks, and a test holds it.

## Dead weight

- `execute.md`'s three rules against prompt storms: this session never prompted, and they sit first in a long file.

## Open questions

- **Does the served-library check really fail?** Read from its code, not run (P39).
- **Nobody has told the body's project about the moved map** beyond the note in Issue #9's answer, which is closed.
- **The test skin's normal strength and gloss were set by eye in two lights.** The lead passed it there; daylight and the headset were not tried by this run.
- The probe folder, the test character and the `Skin_Test` composition stay on the machine. They can go when a real skin exists for the new body.
