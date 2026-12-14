# Running Matter Library workflows in Codex

Each skill in `.agents/skills/` runs its matching procedure in `.ai/commands/`. Use the same Brief, research record and phase execution log when switching agents. Read `.claude/CLAUDE.md` for the shared project rules on deliverables, workflow ownership, public content and Git.

| When a command calls for… | In Codex |
|---|---|
| A project slash command | Type its skill name with a dollar sign and the same arguments, e.g. `$execute 17`. The `execute_*.md` files are sections loaded by `execute.md`. |
| Naming a session | If the optional Agentic Engineering session namer is installed, run it from the repo root with the slash spelling, e.g. `python3 ~/.claude/hooks/session_name.py --next "/execute 17"`. Use the returned name as the thread title or give it to the lead if the client cannot set it. An unnamed verb can proceed. |
| Grep, Glob or Read | Use `rg`, `rg --files` and direct file reads on the relevant paths. |
| A question for the lead | Use the available question tool or ask in chat. Preserve the command's choices and decision point. |
| Entering and leaving plan mode | Follow the high-rigor plan's preflight, then keep the investigation read-only and draft outside the repo. Present the plan at step 4 and follow steps 5–6 to append it to the phase record and commit. Implementation belongs to `$execute`. |
| A fresh session at retro | Follow step 0 in `retro.md`, which owns when to ask and the Codex launcher. Use a fresh Codex thread rooted here unless the lead names another agent. If the client cannot start it, give the lead the title and exact first prompt, e.g. `$execute 17`. |
| An `evidence-reader` or a worker | Any read-only helper, or a sub-agent. With none, do the part in this session and say so. |
