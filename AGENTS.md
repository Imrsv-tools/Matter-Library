# Matter Library — Agents Entry Point

The Matter Library is a community, single-source MaterialX material library and toolset. Blender, Unreal-based apps such as IMRSV, and USD viewers consume its versioned releases.

**Start the session at the Matter Library repo root.** Run `git rev-parse --show-toplevel` if the project verbs are missing. In Codex, select `$howdy` from the skills menu or type it in the prompt. In Claude Code, use `/howdy`. Both run the same procedure in `.ai/commands/howdy.md`.

## Not running in Claude Code? (Codex and others) — do this before anything else

Only Claude Code loads `.claude/CLAUDE.md` by itself. **This file is the one your harness loads, and it survives its compaction, as do the lead's own messages; every doc you read and every output you printed is gone.** *(Measured on Codex, 2026-12: a 258k window that compacts itself near 244k, and every output cut near 40,000 characters.)* **Compacting is not a fault and not a reason to hand off:** one phase ran from start to close in a single session through five compactions. What keeps it safe is point 3, and a Resume rewritten at every step boundary.

1. **Read `.claude/CLAUDE.md` whole, first, in every session.** Its rules bind every agent, not only Claude: the handback, lanes, git, editing, search.
2. **Read a long doc in slices: one file a call, at most 30,000 bytes** (`head -c 30000 <file>`, then `tail -c +30001 <file> | head -c 30000`, and so on). **Output that says *truncated* is not a read:** fetch the missing part before you act.
3. **After a compaction, before the next act, read again, in slices:** `.claude/CLAUDE.md` · `.ai/commands/LOCAL_DELTAS.md` · `.ai/AI_WorkingAgreement.md` · the running verb's command doc and each companion file this run opened (`execute_look.md`, `execute_workers.md`, …) · **and the unit's own doc by its parts, never only its tail: the Brief whole** (`Outcome`, First human test, Not now, Decisions that bind), the last run's entry, the Resume block — for research, the Current picture, `## Resolved` and the Status. The doc is found by its number or name under `docs/Planning/`; companion files you cannot remember opening are the ones the command doc's own conditions select. The summary keeps the conversation, not the rules, and the Brief's decisions hold the lead's words on what your work is judged against. *(One phase's five re-reads all took the Resume and never the Brief.)*
4. **The context figures in the command docs are for a ~1M window.** On a smaller one, `execute.md` §STRENGTHEN 4 says what to do instead.
5. **Ask for a permission once, for the whole run:** name in your first message what the steps need (hosts, folders, commands), batch remote work into one job, and never ask command by command.
6. **End every message that ends a run or waits on the lead with the five beats:** `Completed` · `Next` · `Stopping` · `Blockers` (omit if none) · `▶`, one command or one question with its answer words. A plain answer to a question asked in conversation is the answer and its `▶` (`.ai/AI_WorkingAgreement.md` §The handback).
7. **A Claude-only mechanism is translated, not skipped:** `claude --bg` is your own way to start a session, an `evidence-reader` is any read-only helper. With no equivalent, do the work in this session and say so.

## Reading order

Read in this order:

1. `.ai/AI_Orientation.md` — identity, repo map, build/test entry points.
1b. `docs/specs/_Architecture.md` — **the canonical product contract** (what the library is, and the rules it keeps). Read before proposing architecture.
2. `.ai/AI_WorkingAgreement.md` — the engineering agreements.
3. `docs/Planning/Roadmap.md` — the phase registry.
4. `Methodology/AgenticEngineering_Workflow.md` §How we work — how work runs here.
5. `.ai/commands/howdy.md` — onboarding command behavior.

## Command shortcuts

Start a message with `$<verb>` in Codex or `/<verb>` in Claude to invoke a workflow (`$howdy`, `$discovery 17`); the rest of the message is the verb's argument. Bare words ("howdy", "research"), quoted examples and questions about commands are ordinary conversation.

The Codex skills in `.agents/skills/` and the Claude shortcuts in `.claude/commands/` are both thin pointers to `.ai/commands/` and its overrides in `.ai/commands/LOCAL_DELTAS.md`. Read [.ai/agents/AgentMechanics.md](.ai/agents/AgentMechanics.md) when running a workflow verb in Codex.

## Structural model (the one fact to internalize)

`.ai/` owns **agent operation** and stays **thin**. The full **`Planning/` surface** lives at **`docs/Planning/`**, alongside the durable **product** specs in `docs/specs/` (both in `docs/`, never in `.ai/`). The carried methodology blueprint lives in `Methodology/`.

**One repo, no submodules of its own.** Every commit is a single-repo commit. This repo is a **producer**: other projects consume its published releases, not its checkout. The IMRSV platform still registers it as a submodule during the transition; that is the platform's business, not a step here (`.ai/commands/LOCAL_DELTAS.md`). Full model: `Methodology/AgenticEngineering_DocumentationMap.md`.

## Codebase search (zero permission prompts)

In Codex, use `rg` and `rg --files` on named paths. In Claude Code, use Grep, Glob and Read. For parallel searches in Claude Code, use agents limited to Read/Grep/Glob/LS. The full Claude rule is in `.claude/CLAUDE.md`.

## Heritage

Methodology carried from [`PeteSmalls/agentic-engineering`](https://github.com/PeteSmalls/agentic-engineering) on 2026-09-23 (upstream `9f52c7f`); re-synced 2026-12-15 to upstream `999921c` (this project's seventh drain). **Check `git merge-base --is-ancestor 999921c origin/main` in the upstream clone before trusting it.** *(The 2026-09-27 re-sync recorded `c723ba4`, a commit that never reached upstream; its content was re-landed there as `691f3df`.)* Local divergences are recorded in `.ai/commands/LOCAL_DELTAS.md`. Frictions with the *portable methodology itself* are filed upstream; project-internal retros stay in `docs/Planning/Support/WorkflowFeedback/`.
