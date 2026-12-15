# Matter Library — Working Agreement

> **Job:** the **engineering agreements** — how we build here. Process agreements — how we *run* the work: the Workflow Cycle, phase numbering, Phase/Step/Task terms, commit cadence, the rollback-snapshot tenet, the Learnings Policy — live in `Methodology/AgenticEngineering_Workflow.md`. *Which doc owns what*, the **1-hop rule** and the link conventions are `Methodology/AgenticEngineering_DocumentationMap.md`'s: read it rather than re-deriving where something belongs. Local delta: **one repo, one commit — no submodule SHA cascade. This repo is a producer; consumers take published releases** (`.ai/commands/LOCAL_DELTAS.md` §Separation); durable **learnings** live in `docs/Learnings/<Domain>/`.
>
> The sections below are the **portable set** — they make agentic work sane in any project. Add stack-specific agreements (ownership boundaries, lifecycle rules, asset management) when the project commits to a stack; delete none of the portable ones without a recorded reason.

## Documentation Shapes Architecture (Conway's Variant)

A variant of Conway's Law guides this project: **the architecture and the built system are shaped by our *documentation* structure**, not (only) by our org chart. The names, boundaries, and concepts committed to `docs/Glossary.md` and the spec docs propagate into components, interfaces, and module boundaries — and **drift in the docs becomes drift in the system.**

Consequences:

- **Fix the term in the doc first; the implementation conforms.** The glossary is load-bearing, not decoration.
- **A naming decision is an architecture decision.** Treat terminology normalisation as real work, not cosmetics — cheap to get right early, expensive to unwind later.
- **Per-layer vocabulary is legitimate by design** — a user-facing word may differ from the internal one, *provided the translation boundary is explicit and documented*. What is illegitimate is two names for one thing at the **same** layer.
- **A boundary that is never named in the docs never grows in the system.** If a distinction matters, give it a term and a home; otherwise the implementation will quietly collapse it.

This applies from the second file onward: the moment a term is reused, it is load-bearing.

## No Workarounds (softened for spikes)

We build real things. Prefer the proper long-term solution.

- The **one sanctioned exception is an explicit spike**: a throwaway probe to answer a question fast. Mark it as such (in the phase doc / commit / a `SPIKE:` comment) so nobody mistakes it for foundation.
- Anything that outlives its spike gets rebuilt properly or is explicitly promoted with eyes open. Silent "temporary" code becoming permanent is the failure mode to avoid. **When a spike is retired, re-run what it produced through the real path and diff every number it reported, not only the picture** — a spike's patch can change a count the lead already read. **Promoting a spike promotes its code, not its numbers:** list each constant it tuned (bounds, windows, thresholds, fixture sizes) and re-justify it against the phase's own subjects, or mark it carried-untested in the step's ledger. **Carried-untested is a deferral, not a disposition:** a carried constant that decides more of a step's result than the step's own method (it drops more than it keeps, or empties a class) is re-justified in that step against its subjects, or put to the lead with its measured effect.

## No Mock Data Masquerading as Real

- Fabricated/placeholder data lives in `tests/` or is labelled a fixture — never presented as a real result.
- Fail loudly. Throw on the unhandled case rather than returning a plausible-looking default.

## What a Phase Is

**One phase = one thing added, configured, tested, and refined, with one user-facing outcome.** Not a period of time ("soak for two weeks" is not a phase). Not a bundle of related things — if two items get added and tested separately, they are two phases, however far off they are.

## Don't Delete Intent

If a planned idea isn't built yet, mark it **Todo** / **Reevaluate** — don't silently delete it from a plan or research doc. Deferred items keep their motivation; deleted ones lose the "why."

**Scope:** this protects work that was planned *and reasoned about in flight*. An unstarted registry seed that has been overtaken is just **deleted** — git keeps it, and a `RETIRED (superseded)` entry is clutter.

## Working With the Lead

**Proposals default to a list.** Rationale only when asked, and then one line per item. The lead reads the structure first and asks about whatever looks wrong. **A count is a list too: give it with its unit and every member** (*"ages 3, 6, 10 …; 16 shapes"*), never the number alone, and in the format the lead last wrote one in. **A recommendation that changed since your last message says in one line what changed and why.**

**If the deliverable is not at the path the lead would open, that is the FIRST line of the report, not the last.** An unmerged branch means the work does not exist from their side, however finished it is from yours.

### The handback

**⛔ THE HANDBACK IS FIVE LABELLED BEATS, IN THIS ORDER, AND NOTHING ELSE. EVERY VERB, EVERY STOP.** **Three messages are not handbacks and do not carry the five (lead-specified, 2026-12-14):** an answer to a question the lead asked in conversation, with nothing landed → the answer and its `▶` · a reply to another session → sent to that session, at most one line here · a background notice that changes nothing the lead is asked → one line on what landed. In the last two, a question still open for the lead follows whole, since he reads only the last message. **⛔ A HANDBACK HAS EXACTLY ONE CARVE-OUT, lead-specified: a `/retro` handback ends with the terminator line `RETRO SUBMITTED — no other actions expected.` — alone, verbatim, AFTER the `▶` line** (`retro.md` §`/retro` IS TERMINAL owns it). **No other verb adds a sixth line, and nothing else may follow `▶`.** *(A harness's own protocol line — a background job's `result:` completion signal — is not handback content and not a sixth beat; put it where the harness requires, before the five.)*

```
Completed:   what actually landed. Bullets, not prose.
Next:        the todo list, ordered. What a next session picks up.
Stopping:    ONE line — why this run ends here.
Blockers:    questions that BLOCK. Omit the section entirely if none.
▶            the call to action — one command, on its own line.
```

- **Labels are load-bearing — the lead scans for a heading, not through a paragraph.** Do not rename, reorder, merge or "improve" them run to run. Where the lead has asked a unit for its verdict first, it is `Completed`'s first bullet, in bold.
- **⛔ `Blockers` means BLOCKED — "I cannot proceed without your answer."** A recommendation you are confident in is **not** a question: make the call, note it under `Completed`, move on. A decision that can wait goes to the **tracker or the backlog**, silently. **⛔ THE ONE THING THAT MUST RE-APPEAR IN `Blockers` AT EVERY STOP UNTIL IT IS RESOLVED: A HELD TWO-RULING FORK** — where new material collides with an earlier lead ruling and the agent correctly recorded both and resolved neither (`discovery.md` §Discovery discipline). **NAME THE DEPENDENT STEPS** (*"steps 8 and 9 are behind this; the other twelve are not"*), so the lead can price resolving it against letting it sit.
- **A `Next` act of this session's own is one it can still do;** otherwise it says *next session*, and a running build is *running*, never a landing. **`Stopping`'s reason is tested against each `Next` item:** one it does not block, inside the session's budget, is taken instead of stopping.
- **An act the lead ordered in plain words is the next call.** Better timing never holds it: do it as it stands, dated, and correct it with a second.
- **A status answer (where are we, is X done) re-reads `git status -sb` and `git log -1` first** unless the lead's message is the turn right after the read: an orientation is dated by its read. **So is another unit's state:** a sentence in a handback or a Resume that rests on one (live, waiting, undisturbed) is written after `git log -3` on its doc in that turn. **The lead's question is answered FIRST, from what is already known, before any long measurement** — with what is unmeasured said. **Anything expected to take over 2 minutes is announced in one line with its length (read off the clock) and run in the BACKGROUND, so the lead can still talk to you;** a run that outlives its estimate is reported or stopped, and each further look must be able to change the answer.
- **Every act in a handback names its doer** — *I do* (and when) or *you do* (the exact command or click). A list of steps with no doer reads as the lead's.
- **⛔ NO EDITORIAL BEATS.** No "what I was concerned about", no "what you should know", no "judgment calls I made", no reflection on the work's quality. **If it changes what the lead does next it belongs in one of the five; if it does not, it belongs in the commit message.**
- **Length is a hard cap, not a target: `Completed` ≤ 6 bullets, `Next` ≤ 6, `Stopping` one line, `Blockers` ≤ 3.** Over the cap means summarise, not continue. **The full record lives in the doc and the commit — the handback is an index to it, never a second copy.**
- **When the run has pushed, published or released anything, `Completed` OPENS with the state** — `pushed: <range> · published: <tag> · unpushed: <n commits, or none>` — **and `Next` opens with what is left to close the unit** (owed sittings, publishes, the close). **For work people use in an app, the state line also says where it can be used now and what each other place waits for** (*usable now in X; not in Y until Y takes it*): "pushed" does not tell them. **But a push is never ASKED for — not in `Next`, not in the `▶` — until the unit is done** (a phase closed, a thread parked); mid-unit, `unpushed: N` is a fact, not a request — N from `git rev-list --count origin/main..HEAD` after a fetch, with how many are yours, or left out.
- **A decision you hand the lead that touches ANOTHER project names who asked (their id) and what it changes on their side** — *"nothing until they choose to read it"* included; a bare noun (*"the tag"*) reads as an action on someone else's work. **A `Next` item that touches another repository names the session that runs it** (this one, or that repository's own) and how it gets there (an issue, a pull request).
- **⛔ A UNIT'S STATE IS TOLD BY ITS OUTCOME'S CLAUSES, NEVER BY NEARNESS** — yours or a sibling's: each clause `met` / `partly (N of M)` / `unmet`, with what it waits on. *Close*, *nearly done* and *last* are not written while a clause is unmet, and work that can still be done — an extrapolation a standing ruling permits included — is never put as an alternative to closing or to rewording the Outcome.
- **The `▶` line is the point of the whole message.** One command the lead can act on (`/execute Phase08` · `Keep going` · `Push, then bump the SHA`). Never bury it, never offer three. **A command the lead will paste sits in a code block with nothing after it.** **Paste-ready also means no `<placeholder>`** — a shell reads `<word>` as a redirect and the command dies before it runs: resolve every value from the tree, or say in prose what to type. **And a `▶` never asks for an act already done — once the lead has LOOKED at what you put to them, the act left is the ANSWER:** ask for it, each question on one line, with the answer form (*`1 yes, 2 too much, 3 yes`*) — two questions are two lines, never joined by a separator. **It is takeable NOW** (an act waiting on a job is a `Next` line, the `▶` the wait), **and one naming a verb runs the session namer first (`--next`): already running → say which session holds it; a verb that runs fresh is the step-0 offer (*start `<name>` on …?*), never a bare command the lead types into this window.**
- **The lead reads only the LAST message:** every question a `▶` asks is whole in it, one already sent through a question tool included (*"what is the question?"*) — what to open, what is asked, what each answer does; **a source the lead is asked to fetch, buy or open carries its citation, DOI, the one clickable page to act on, the price if read, what it unblocks and where its file goes — here and in every doc list of such sources** (a pointer to another doc *for the links* does not count); a re-put (after an interruption or a failure) re-puts it whole, never its label. **A question or known difference that states what a page or record shows carries the call that read it, this run;** a consequence worked out from a rule is a forecast.
- **A refusal is one session's, at one moment:** never relay a peer's as fact. Make the plain attempt yourself where you have the authority, and hand the lead a command only after your own refusal, quoted; a refusal is reported, never routed around. **An act the lead has already authorised (a merge the project's rules give you) that the harness refuses is asked as one word (`merge?`) and run again on the answer** — a command to paste hands the act back to the lead.
- **In a message that asks for answers by number, the questions are the ONLY numbered things — at the top level, never indented under a bullet, where a nested ordered list renders as a, b, c** (a call you made that the lead may overrule is a statement — a `Completed` bullet, no number, no answer words)**:** `Next` is bullets, **the questions of one message are numbered from 1** (a click or item they put names its own id in the words: `1 — click 4, the brows`), each number printed on its question, a re-put within one sitting keeping its number and its whole wording, and **a lead-only act asked beside them (an approval) is numbered too, or asked alone after them** — an unnumbered one is passed over. Options put by letter or number carry the doc's own letters, in its order — write the doc's list first and copy it.
- **When the decision is theirs, the `▶` is ONE question answerable in a word** — the answer words given (`go: X` / `no`) beside your recommendation — never a list of moves and "your call"; and name each tool or model by what it does for their result (*a picture reader*), never by its name alone.

### A look

**⛔ ANYTHING PUT TO THE LEAD TO LOOK AT — A SHEET, A PAGE, A RENDER — COMES OPENED, WITH A CHECKLIST.** Every verb, every sitting.

- **Open it on their surface and confirm it is in front of them**, never a list of paths to dig through. A launcher's exit code is not a window (`LOCAL_DELTAS.md` names how, here).
- **The open is the LAST act before the message that carries the checklist:** render, look, write the record (no put time in it: that is read off the clock after the window is proved, and lands with the verdict), open, hand back. The turn ends with the message, so work that does not wait is done before it or launched in the background, never promised.
- **A result the lead asked to see is not *done* until it is open in front of them, and while any part of it still runs the handback says what is running and when it lands — never *done*.**
- **The checklist, (1): what only their eye settles — ONE question a sheet** (several are several sheets), **numbered, the answers asked for by number**: what to look at (which part of which picture, compared with what), **the bar** (what the question does NOT judge — where the surface is visibly rough for other reasons, and anything the picture draws that is not his to judge, such as a mesh's edges or a count: say whose it is), the answer words, and what the answer changes.
- **Before a sheet is made, write its question and ask whether a number you hold already answers it** — then report the number; no sheet. Show the result a decision turns on, never a measuring aid (a ruler, a checker, a body coloured by distance); a sheet of many pictures names the few that matter; **a result you already judge a failure is not shown** — record it withdrawn. **A question whether something SURVIVED a change shows it beside the same thing without it** (the same facts without the person's own shape; the input before the change): the difference is what is judged.
- In `/research` what the answer changes is what is tried or measured next, never what is adopted (a look there yields a candidate); a decision that hangs on the answer is a second question, put after it, with its default.
- **(2): a short *skip* list** — what you measured (accuracy against a source) and what is unchanged from a surface already judged (light, material, pose), **and, by name, what the change touched and the sheet does not show** — where the thing shown was MADE AGAIN, *unchanged* is a difference of the new pictures against the passed ones, tile by tile, never an average.
- **(3): every difference you know of — where your measurement found one, point at that row — and every fault YOUR OWN LOOK saw, in the words you noted it, measured or not.**
- **But ask of each: would he ring it?** A streak, a patch, a bridge, anything a measure flags at that place is fixed, or its CAUSE found, first — a size is not a cause, and *cause not known* means one more trial, not a line in the hand-over — where two different reads at the place show no difference from the reference, it goes to the lead as a named difference with both figures; the list is for what cannot be held and what you chose not to mend, with the reason. **A difference that is missing content (an empty or one-sided group) is asked whether filling it waits on anything;** if not, it is filled before the sitting, in every group of its kind.
- A fault seen on one subject is looked for on every subject at the same place and zoom before it is called that subject's (*"only on X"* is an absence claim).
- **The picture answers that one question:** only the marks it needs, each colour named in a legend, each subject a short code he can answer by (`G9P: pass`). In a blind comparison the letter and what it stands for are saved together by the render, and the captions and the reveal are generated from that record, never typed beside it.
- **A sheet of words is read in the lead's language:** a source's words in another one carry our one-line reading beside them, marked as ours, and a name with no words under it is a fault of the sheet — scan the rendered sheet for both before it is opened.
- **A reference picture fetched for the lead's eye** is scratch, its page and licence beside it, labelled *to look at, not a source*, and goes to him before anyone works toward it.
- **Panels side by side are drawn at ONE scale of the thing compared** (the lead reads size whether or not the question asks it).
- **A sheet shows ONE state:** today and a proposal share a sheet only with every tile captioned which it is, and a mesh's property (how dense, which way its rows run) is shown as the mesh with its edges beside a reference, never as a colour map alone.
- **A look re-put after he rejected it says what the fix was measured against**, and its answer words include the middle (`gone` / `better, still there` / `no`). If it was measured against only our own rule or check, do not ask *"is it right now?"*: say what is known and what is not, and let him park or proceed.
- In a handback the checklist sits under `Next` (under `Blockers` only if the run cannot go on without it) and does not count toward the caps.
- **Another unit's sitting may be open beside yours:** the sheet's file name and the question's first words name the phase; one unit holds one sitting open at a time (a later click is rendered and held until the earlier round has its verdict); a verdict that names no phase, or whose marked file is another unit's (the round's file times), is not recorded until it is placed — pass the words to that session and ask. A verdict given to a session with no sitting open is recorded with what was live at that minute, and counts for nothing until the questions are put.

### Precedent, and a reply that does not answer

**⛔ PRECEDENT COUNTS AS AN ANSWER — ALWAYS, ATTENDED OR NOT.** If the repository shows the lead has already ruled **this shape** — `git log`, the sibling phase docs, an earlier ruling **in this same unit**, a flow they already ship in a sibling repo this checkout can read, their recorded words in another project that shares the subject — **follow it and record explicitly that you did.** Do not re-put a settled shape to them as a fresh question.

**⛔ A REPLY THAT DOES NOT ANSWER THE QUESTION AS ASKED — four shapes, read the same way every time:**
- **It names no option** (it dismisses your reason for one, say) → take the option it implies, **restate that option in one line** at the top of your next message, and proceed. Do not re-ask.
- **It is a general go-ahead** (*"carry on"*, *"wrap this up"*) → it answers the `▶` it replies to; say in your first line that you read it so. It does not settle a separate open question — except a reversible one where you say you are taking your recommendation — and **never** a lead-only act (a push, an approval, a release).
- **It answers an item in `Next` — a look, a verdict — and is silent on the `▶`** → record the answer, then take the `▶` and say so in your first line, unless it is a lead-only act (a push, an approval, a release) or needs a fact the answer did not give; then repeat it and say it was not taken as a go.
- **It passes over an item for the SECOND time** → ask once more, as its own one-line question carrying the cost of waiting (*"the other machine is blocked on this"*), then record the state — answered, or *"unanswered, re-raise at <event>"* — in the doc, and stop repeating it.

### Recording a ruling

**⛔ RECORD A RULING IN THE LEAD'S OWN WORDS, AND KEEP YOUR READING OF IT APART.**

- Quote it rather than paraphrase — a paraphrase drops the half you did not think was load-bearing. A message that vents is recorded as a note of what it asks, never pasted into a tracked doc.
- **What you take it to mean sits beside the quote, marked as yours.**
- **A remark about how the project runs in general binds this unit only where its words reach it:** say your reading in one line, leave the unit's plan as it stands until the lead confirms, and route the remark to the Refiner (`/retro`).
- **A decision the lead DELEGATES** (*"you decide"*, *"you are the expert"*) is recorded with the delegation quoted, each decision marked the project's — from the evidence named, challengeable — never as the lead's; research what is still unevidenced before deciding.
- **The session that HEARS a ruling records it, before it relays anything** — it holds the words.
- **Text the lead pastes from another session is that session's proposal, not his ruling,** even where it says *"yes"* or *"your rule"* (his own line beside it may say so: *"another agent had some thoughts"*): quote his own words apart, record the rest as relayed, and ask which of it he adopts before any doc cites it as his.
- One that reaches you by another session's message is read at its commit in the record that owns it, never from the summary, and recorded as relayed (who heard it) — except an order that only RESTRICTS (hold, do not ask), which is followed at once and recorded *relayed, not read at a commit*.
- **The session that hears the lead on a unit ANOTHER run holds live** — its sitting, its plan, its Outcome's words, though this session wrote them — writes his words under that run's heading, answers why if the docs hold it, and says the change is that run's to build (one who can no longer write sends the words to that run, which records them relayed, naming the hearer) — no promise of when, no cost or count no build has produced, and no id minted in that run's doc.
- **An exception written beside a naming ruling (what is not renamed) covers what already exists;** a new file, picture or caption takes the new name.
- A condition on a ruling (*"once the other session is done"*) is measured, and the record names the measurement.
- **A call you close by READING an ambiguous quote is a reading, not a decision: name it in the handback, the reading beside the quote, so the lead can strike it in one line**, with the evidence for the option NOT taken and any sibling unit that does otherwise — a picture that embodies the reading does not put it, since a lead approves a picture's gist, not each property in it.
- A ruling given by reference (*"yes 1"*, *"what you say"*) is recorded with that option's consequences listed, each marked *stated to the lead* or *inferred*; an inferred one that drops scope, **or that the plan's central step rests on**, goes back to the lead as a question in the same handback — never recorded as *"read as yes"*.
- **When you later quote a ruling, quote the words, not the gloss beside them** — where only the gloss conflicts with what you are doing, the question is whether the gloss is what the lead meant. *(The lead: "That has been misunderstood".)*
- **And read the words again at the moment you ACT on a ruling — before you put a fork or a blocker to the lead, or show a sitting — against the thing you are about to put:** a fork that exists only under your gloss is answered by the words, and a later ruling that seems to loosen an earlier one (*"use the industry's definitions"*) does not repeal its shape (*"one ladder, mapped to names"*) unless it says so.

### A question to the lead

**⛔ A BLOCKING ITEM IS PRESENTED AS A QUESTION, NEVER AS A FINDING ID. The lead is not reading your document.** Any handback that carries blockers must contain, **in the message itself**, for each blocker: **three lines and a recommendation — (1) what a person does and what happens today**, IN THE LEAD'S WORDS: the use case, no tool names, paths or ids (no use case, no question) · **(2) the choices as the lead would see them** — what each lets them SEE or DO, naming the concrete thing it changes (the folder, the app, the file), never only a role (*the consumer*); one stated as the default (*"I'll keep X unless you say Y"*), so a bare *"ok"* has one meaning — **a defect is called one, and its mend is the default, never "leave it"** · **(3) `Checked:`** — the sources that conflict, and the rulings looked for, each opened in this session (an issue's own body, never a doc's summary of it), a *no earlier ruling* carrying the search that found none, including how the lead already decided the same question for a sibling artifact. **The same three lines carry every question put to the lead, blocking or not.** A finding id (`F-39`, `RD-06B`) is a pointer into your own working file. **If a stage produced ≥1 blocker, the question list IS the presentation.** **The same goes for any id or method word in a lead-facing message** — say what `L4` or *"the build lane"* means in plain words, or leave it out — **and any word the project has made a term, even one the lead first used in passing** (*"what is a store..."*). **One noun for two things is split on the spot:** *the first skin* that is tested with (whose, which file) and *the first skin* the phase makes. **A count of where a fault is (n pages, n records) is read over the whole surface its fix will touch, or said to be partial.** A question the lead asks about twice has the wrong explanation, not the wrong ruling.

**⛔ A REJECTED QUESTION-TOOL CALL IS NOT A REFUSAL TO ANSWER.** Where the harness offers a structured fork tool (`AskUserQuestion` or equivalent) and it returns *"the user doesn't want to proceed with this tool use"* **with no answers attached**, the answers may simply not have reached you: **restate the options in plain text and say the tool returned nothing** — never proceed on an assumption or re-issue the identical call.

### Unattended runs

**⚠ Decide the policy for THIS project and write it here.** Where sessions run as background jobs with the lead away for hours, a **blocking ask delivers nothing until answered**, whichever gate says *present and wait*. The shape that has worked: **do the read-only, mandated, precedented part; say in your first message which you are doing; reserve a genuine block for facts only the lead has.** If your lead is reliably present, delete this section and keep the gates literal.

## Spec-Driven, Lightly

Where work grows a durable spec (in `docs/`), the spec is the source of truth and the code conforms; a mismatch defaults to "fix the code" unless you deliberately change the spec. Don't *over*-spec a probe — write the spec when the idea has earned permanence, not before.

## A Derived Document Reflects Decisions — It Does Not Make Them

A roadmap, a diagram, a README, a milestone list: each is **derived** from the records that hold the actual decisions (the product contract, a research thread's `## Resolved`, a phase doc). Writing one puts constant pressure to settle open questions in passing — a milestone needs a renderer named, a diagram needs an arrow to point somewhere — and settling one there **records nothing**.

**Where a derived document needs a decision that has not been taken: record it upstream first, then follow it.** Take it to the lead, land it in the owning record, and only then write the derived line. If it isn't worth stopping for, the derived doc says the question is open — it does not quietly pick.

**Left alone, the derived document slowly becomes a second, contradictory specification** — and the contradiction surfaces long after anyone remembers which one was authoritative.

**So: after authoring or revising a derived document, review it against its upstream records** and reconcile every claim it makes. That review is part of writing it, not a later tidy-up.

**⛔ AND THE CONVERSE, WHICH IS WHERE RULINGS GET LOST: A RULING WHOSE SUBJECT EXTENDS BEYOND THE UNIT YOU ARE WORKING ON LANDS IN THE RESEARCH THREAD'S `## Resolved` IN THE SAME TURN IT IS MADE.** **A phase doc is archived at close — anything recorded only there leaves with it.** The test is **blast radius**, not who made the ruling or which verb was running: if it names entities, files, prefixes or contracts **another phase owns**, it is not this phase's to store. **A `## Resolved` entry is upstream, never a derived doc**, so the *capture-now-apply-at-close* discipline that governs derived specs does **not** apply to it — that would defer an upstream record behind execution. Derived-doc corrections still route to the tracker or the close as normal; the *decision* lands immediately.

## Confirm the Precondition Before Building for It

**A "handle legacy X" decision is a claim that legacy X exists.** In a greenfield project — no deployed instances, no on-disk formats — don't build dual-read paths, on-open repair, or legacy fallbacks. Format changes are a hard cutover while pre-release. *(A missing/unknown-field → safe-default + warn guard is still right; that guards corruption, not legacy.)*

## Round-Trip Completeness

Write every field, read every field back, and treat **absence as a write bug** — never paper over it with a default on read. **A backup is not a restore until it has been drilled.**

## Build Safety

Never blow these away casually:

- **The OpenUSD + MaterialX toolchain build** (`tools/usd-toolchain/`; installed at the path its recipe names, with the conda env `imrsv-usd-tools`). It is a from-source build of about 30–50 minutes. Do not delete, re-create or `conda env remove` it to "get a clean state".
- **Frozen release records** in `library/releases/` (`*.lock.yaml`, `*.catalog.json`, `*.freeze.json`, `*.approval.json`). The freeze hash-locks the manifest, the catalog and every payload file, so **editing any of them — even a comment — invalidates the freeze and the approval that binds to it.** A change is a new release, never an in-place edit (§Project practices → immutability). *(Pre-release, the pilot is re-frozen in place by its tools, never hand-edited — §Project practices → pre-release.)*
- **Textures under `MatterLibrary/textures/`** are Git LFS objects and are the shipped pixels. Regenerating one changes its hash and its provenance evidence.
- **`library/staging/`** (gitignored) holds the staged/compressed release tree. It is rebuildable, but only with `compressonatorcli`.

## Project practices

**⛔ EMPTY AT ADOPTION, AND THAT IS CORRECT. This section GROWS as practices are established —
never populate it in advance.**

Everything above is a **principle** and is true before a single line of code exists. This section
is the opposite: **how THIS project does a specific thing, or when it does it** — a comment
convention, a rule about when a particular kind of change needs a migration, an ordering the team
has agreed on. Each entry earns its place by having been **decided**, not proposed.

**The test for whether something belongs here rather than in a stack doc:** this section holds
practices about **how we work**; `CodingStandards.md` holds rules about **how code looks**;
`docs/architecture/` holds **what the system is**. If it would still be true after a rewrite in a
different language, it probably belongs here.

⚠ **Add an entry the moment a practice is settled, not at some later tidy-up** — filed by `/retro`
that day, or written at the lead's word. An agreement that lives only in a conversation is an
agreement the next agent will break, and neither the transcript nor `git log` is somewhere anyone
looks for it.

### Settled practices

- **Don't Delete Spec Functionality — stricter than §Don't Delete Intent** *(carried from
  `.ai/conventions.md`; re-affirmed by the lead 2026-09-23: "We are not in production... still
  building")*. Design intentionally runs ahead of disk. When aligning docs, **never delete a
  previously-specified capability**, including an unstarted one: the §Don't Delete Intent
  carve-out for overtaken seeds does **not** apply here. Mark it `(planned)`, `Todo`, `Drift` or
  `Reevaluate` **with a date** instead. Preserve intent; annotate reality.
- **Pre-release: no release ceremony** *(lead, 2026-09-25: "Why so much overhead? Make a material,
  serve it to stage. no versioning, no faffing around. we are VERY pre release." Re-affirmed
  2026-09-27: "stop working about non-existant version control on an unreleased product that only the
  two of us know anything about")*. **Until the first versionable library** (on the order of 200
  articles), the release lifecycle — `ReleaseModel.md`, freezes, approvals, immutability — **never
  gates building, testing or reaching a consumer.** Drafts reach Stage and USDLiveView straight from
  the working tree (`tools/releases/serve_to_stage.py`). Do not propose versioning, freezing or
  approval steps for dev work, and do not put a question whose premise is a release rule to the lead
  as a fork: this ruling answers it. The one pilot release (`matterlib-0.1.0`) is re-frozen in place
  when its articles change; its approval stays the maintainer's act (`.ai/commands/LOCAL_DELTAS.md`,
  the publishing-producer row).
- **Immutability after promotion** *(carried from `.ai/conventions.md`)*. Once `material@vNN` or
  `texture@vNN` ships in a released manifest, that file is frozen, and a change is always a new
  `vNN+1`. The design is in `docs/specs/_Architecture.md`. *(Applies from the first real release;
  before it, fix forward in place — lead, 2026-09-24: "Fix forward only... we have no legacy projects
  yet". See the pre-release practice above.)*
- **Planning and docs commit before implementation** *(carried from `.ai/conventions.md`)*. That
  commit is the rollback baseline.
- **No AI attribution in commits** *(lead, 2026-09-23)*. The person committing is the author and the
  responsible party (`.claude/CLAUDE.md` §Git).
- **Public by default** *(lead rulings R9/R13, 2026-09-23)*. This is a community resource.
  Contributed materials and textures are CC0-1.0, and credit is asked for, never required. Private
  platform detail never enters a tracked file.
