# Workflow Feedback — P35 / Discovery / Cold start

| | |
|---|---|
| **Verb** | `discovery` |
| **Unit** | `P35` (Skin on a Profile) |
| **Mode** | cold start; the lead numbered and opened the phase in one invocation |
| **Outcome** | done — seed commit, then BRIEF READY (lane `build`), the asks doc's library pass and footer, ledger M18 |
| **Shape** | doc-only |
| **Confidence** | Ran fully: `discovery` (seed, Pass 1, Brief, the cross-session questions), `retro` step 0. **Not exercised:** any build or render; `AI_Orientation.md` and `AI_WorkingAgreement.md` were not read whole (said in the phase doc). Item 5 is inferential on the handback's beat order. |
| **Date** | 2026-12-14 |

---

## Items, ranked

### 1 — A fact that must stay out of the public doc is sent to "the handback", which the next session never sees `[doc-gap]`

**Grounding.** The First human test must name the reference the lead already judged. Here it is a consumer's local picture, whose path is private. `LOCAL_DELTAS.md` §Separation says such an address *"goes in the handback"*. The phase doc therefore says *"Its path is in the handback, not here"*. The executor is a fresh session (`ML_P35_E1`); it reads the phase doc, not my handback. The same held for the platform's barrier names and its live session's name. I caught it at `/retro` step 1 and sent all three by `SendMessage`.

**Proposed fix.** In that bullet: *"…its address goes in the handback **and to the next session** (its launch prompt or a message): a fresh session cannot read a handback."*

**Where it'd live.** `LOCAL_DELTAS.md` §Separation (the private-repos bullet); possibly `discovery.md` §Hand-off if it is portable.

---

### 2 — "Record a ruling in the lead's own words" met "never the consumer's id" on the lead's own sentence `[doc-gap]`

**Grounding.** The lead's kickoff sentence named the platform's phase, two barrier ids and two step numbers. I quoted it verbatim in the phase doc, as `discovery.md` §Discovery discipline asks. The pre-commit id grep (`LOCAL_DELTAS.md` §Separation) flagged my own quote; I rewrote it as a note before the commit. Neither rule says which wins.

**Proposed fix.** One clause beside the id-grep rule: *"A lead quote that carries a consumer's ids is recorded as a note of its meaning, marked as a note; the ids go to the next session by message."*

**Where it'd live.** `LOCAL_DELTAS.md` §Separation (local: it exists because the repo is public).

---

### 3 — The ledger no longer fits in one read `[doc-gap]`

**Grounding.** `docs/Planning/PlatformDependencies.md` is about 42k tokens in 79 lines; the Read tool stops at 25k, at row P29. I needed the next free `M` id and rows P38 to P40, and got them with `sed -n … | cut -c1-420`. A row such as P20 holds five dated addenda. Every discovery and every `/research` on an ask lists this file.

**Proposed fix.** A refiner or lead call, not a working verb's: move the prose of `DONE` and `DROPPED` rows to an archive file, keeping the id, one line and the status; or say in `LOCAL_DELTAS.md` how to read it (*"the last M id: `grep -o '^| M[0-9]*' | tail -1`"*).

**Where it'd live.** `LOCAL_DELTAS.md` (the read recipe) or a lead-directed quick fix on the ledger.

---

### 4 — `/retro` step 0 says ask; a standing lead instruction says start it `[doc-gap]`

**Grounding.** `retro.md` step 0: *"ask ONE question … On Yes, start it"*. The lead's recorded feedback of 2026-10-27 (agent memory, from a P22 retro): he expected the next session started at the retro without asking. This session runs in the background, where a question may wait unseen. I started `ML_P35_E1` without asking, on the older instruction, since its first step needs nothing from him.

**Proposed fix.** In step 0: *"Where the next verb needs nothing from the lead first, start it and say so; ask only when a lead act comes first."* Or the opposite, stated. Either way one rule.

**Where it'd live.** `retro.md` step 0 (portable: upstream).

---

### 5 — The seed commit of a phase opened "in the same breath" was rewritten whole minutes later `[doc-gap]`

**Grounding.** Cold start step 1: the stop is *"a COMMIT boundary"* even when the lead opens discovery in the same invocation. I wrote a 30-line SEEDED doc and a Roadmap entry at the head of `## Future`, committed (`7e8a8b5`), then replaced the whole doc and moved the Roadmap entry to `## Active` in the Brief commit (`08d3a48`). The seed's question list was written from an hour of reading already done; nothing read it between the two commits.

**Proposed fix.** *"When the same invocation opens Pass 1 and no entry existed before, the seed commit may be the Brief commit: say in its body that it seeds and briefs."*

**Where it'd live.** `discovery.md` Cold start step 1 (portable).

---

## Keep these

- **"Whatever FINGERPRINTS a file the build map changes … is a control too"** (`discovery.md`, Risk lane). It sent me to `showcase.masters_hash`, which hashes the shared article reader: step 35.1's one-line reader edit makes every thumbnail stale and blocks the next snapshot. Found in discovery, priced, not scheduled.
- **"List each sibling clone's unpushed commits … read in place"** (`LOCAL_DELTAS.md` §Separation). The lead said *read its phase doc at origin*; the doc was 24 commits short of its origin. Without the rule I would have reported it missing.
- **The live-session channel** (`discovery.md` §Working in a shared tree). Four questions to the consumer's session closed the token fork, the constant's shape, the delivery rule and the asset names in one exchange, before the Brief.
- **"Enumerate the peer surfaces"**. It found the cavity multiply's unnamed number beside the reach, and that coats split the `Subsurface` articles, which decided the token.
- **`.claude/CLAUDE.md` §Git's read-back.** Both commits reconciled against the intended file list and counts.

## Dead weight

- The seed-and-stop commit when discovery opens in the same invocation (item 5).

## Open questions

1. **Lead:** RD-P35-2 mints a master token (`Skin`) as discovery's call, marked *unless the lead says otherwise*. Phase32 minted `HairStrand` the same way. If a new token should always be a lead ruling, that belongs in `MasterSet.md` or the working agreement.
2. **Refiner:** the Roadmap's `## Active` still opens with *"The skin work, Phase28 included, is paused (the lead, 2026-11-09)"* above an active skin phase. Phase32 to Phase35 ran on the lead's word since. I left it and noted it in the phase doc; whether to strike it is the lead's.
