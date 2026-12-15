# Workflow Feedback — P36 / Research and Discovery / Cold start

| | |
|---|---|
| **Verb** | research → discovery |
| **Unit** | Materials in use → Phase36, Hair That Reads as Hair |
| **Mode** | Cold start |
| **Outcome** | Done. The lead adopted the sequence, the Roadmap numbered it and Phase36 has a Brief. |
| **Shape** | Doc-only, with diagnostic code and output beside the Brief. |
| **Confidence** | I ran the intake, remeasured saved frames and tested the USD reader and camera selection on real grooms. No fresh Studio render, implementation or verdict. |
| **Date** | 2026-12-15 |

## Items, ranked

### 1 — The handoff question should name the new task explicitly `[doc-gap]`

**Grounding.** I asked “Start Phase 36 execution, including the off-screen GPU tests on disposable copies?” The lead replied `$retro`. The retro command's step 0 takes the recommended choice. The Codex launcher requires an explicit request for a separate task. My question named the work but omitted the separate task, so I had to ask about the launch again. The handoff is in `3f1824f`.

**Proposed fix.** Where a separate task is intended, ask “Start a new Codex task named ML_P36_E1 for `$execute 36`, including the off-screen tests on copies?” Keep a handoff awaiting launch until the launcher can act on the reply. A session name alone is no proof of a launch.

**Where it'd live.** `.ai/agents/AgentMechanics.md`, the fresh session row.

### 2 — Two saved pictures from one run can have different exposure `[doc-gap]`

**Grounding.** In [the long-hair spike](../../Research/261215_R_Spike_LongHairBands.md), the wrapped tail's measured change at row 334 went from 33.45 to −1.80 between images. I mentioned possible instability. [Discovery F-P36-2](../../Phases/Phase36_HairThatReadsAsHair.md#what-we-found) found the exposure change in the capture log. I corrected the interpretation in `b257634`. The original measurements stand.

**Proposed fix.** “Before treating saved stills as repeats, match each image to its camera and exposure in the draw log. If settings changed, use the pictures as separate observations. Measure repeatability with the same warmed draw across launches.”

**Where it'd live.** `.ai/commands/LOCAL_DELTAS.md`, the Studio stills row, alongside the instruction to work on a copy.

### 3 — I left the research handoff behind when opening discovery `[self-error-doc-could-prevent]`

**Grounding.** Asked “Adopt this proposed order in the roadmap?”, the lead said “yes and number”. Asked “Start Phase 36 discovery?”, the lead said “yes”. I recorded both decisions. The Brief at `c9b47f9` moved hair to Active, but [Materials in use](../../Research/261215_R_MaterialsInUse.md) still said every phase was seeded and discovery was next. I reconciled the current picture, dated the historical statement and corrected the footer at `6e0a449` and `b257634`.

**Proposed fix.** In discovery's commit checklist, link back to the existing “Lead-directed graduation” rule in `research.md`. When research hands directly to discovery, check its Current picture and Status for a pending action the Brief just completed. Refer to the Roadmap for live order.

**Where it'd live.** `.ai/commands/discovery.md`, “Where discovery commits land”.

## Keep these

- **Check local commits as well as incoming work.** The Oxford request was already in the checkout at `aea43dd`. An incoming-only check would have missed it.
- **Run the peer on the actual inputs.** [The camera probe](../../Phases/Phase36_HairThatReadsAsHair_probe.txt) found an empty close-up selection on both tails. The earlier reference, bob and short cut all produced cameras. This separated a tool failure from the visible defect.
- **Keep private fixtures local.** The committed probe and output let the next run see what failed. The private command list stays beside the fixtures.

## Dead weight

None.

## Open questions

- **Awaiting launch.** The next task is `ML_P36_E1`, first prompt `$execute 36`, from the [Phase36 Brief](../../Phases/Phase36_HairThatReadsAsHair.md). Its discovery record locates the private reproduction instructions. Start with fixed-exposure repeats. The repair owner is still unknown.
- **Refiner.** The old Roadmap wording flagged in backlog Open 10 is now historical context in Phase36's “Not now”. The live entry covers long and short strands.
