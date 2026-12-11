# Matter Library — Agents Entry Point

The Matter Library is a community, single-source MaterialX material library and toolset. Blender, Unreal-based apps such as IMRSV, and USD viewers consume its versioned releases.

**Start the session at the Matter Library repo root.** Run `git rev-parse --show-toplevel` if the project verbs are missing. In Codex, select `$howdy` from the skills menu or type it in the prompt. In Claude Code, use `/howdy`. Both run the same procedure in `.ai/commands/howdy.md`.

Read in this order:

1. `.ai/AI_Orientation.md` — identity, repo map, build/test entry points.
1b. `docs/specs/_Architecture.md` — **the canonical product contract** (what the library is, and the rules it keeps). Read before proposing architecture.
2. `.ai/AI_WorkingAgreement.md` — the engineering agreements.
3. `docs/Planning/Roadmap.md` — the phase registry.
4. `Methodology/AgenticEngineering_Workflow.md` §How we work — how work runs here.
5. `.ai/commands/howdy.md` — onboarding command behavior.

## Running the workflow

Plain `howdy` also starts onboarding. Where the workflow names a slash verb, Codex uses the corresponding repo skill, for example `$research material previews` or `$discovery 17`. The words after the verb are its arguments. Read [.ai/agents/AgentMechanics.md](.ai/agents/AgentMechanics.md) when running a workflow verb in Codex.

## Structural model (the one fact to internalize)

`.ai/` owns **agent operation** and stays **thin**. The full **`Planning/` surface** lives at **`docs/Planning/`**, alongside the durable **product** specs in `docs/specs/` (both in `docs/`, never in `.ai/`). The carried methodology blueprint lives in `Methodology/`.

**One repo, no submodules of its own.** Every commit is a single-repo commit. This repo is a **producer**: other projects consume its published releases, not its checkout. The IMRSV platform still registers it as a submodule during the transition; that is the platform's business, not a step here (`.ai/commands/LOCAL_DELTAS.md`). Full model: `Methodology/AgenticEngineering_DocumentationMap.md`.

## Codebase search (zero permission prompts)

In Codex, use `rg` and `rg --files` on named paths. In Claude Code, use Grep, Glob and Read. For parallel searches in Claude Code, use agents limited to Read/Grep/Glob/LS. The full Claude rule is in `.claude/CLAUDE.md`.

## Heritage

Methodology carried from [`PeteSmalls/agentic-engineering`](https://github.com/PeteSmalls/agentic-engineering) on 2026-09-23 (upstream `9f52c7f`); re-synced 2026-11-01 to upstream `b8562ba` (this project's fourth drain: batches A, B and a late P24 retro). **Check `git merge-base --is-ancestor b8562ba origin/main` in the upstream clone before trusting it.** *(The 2026-09-27 re-sync recorded `c723ba4`, a commit that never reached upstream; its content was re-landed there as `691f3df`.)* Local divergences are recorded in `.ai/commands/LOCAL_DELTAS.md`. Frictions with the *portable methodology itself* are filed upstream; project-internal retros stay in `docs/Planning/Support/WorkflowFeedback/`.
