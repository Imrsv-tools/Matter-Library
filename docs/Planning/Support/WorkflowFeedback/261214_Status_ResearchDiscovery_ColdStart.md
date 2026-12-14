# Workflow Feedback — Status audit and Phase34 / Research → Discovery / Cold start

| | |
|---|---|
| **Verb** | `research → discovery` (one session: a status audit, then a lead-directed hand-off into discovery of the phase it seeded) |
| **Unit** | research slug `WhereWeStand` (`WWS`), then Phase34 |
| **Mode** | cold start |
| **Outcome** | done: the audit parked and pushed; three lead rulings recorded; Phase34 seeded, numbered and at `BRIEF READY`; `ML_P34_E1` started on `/execute Phase34` |
| **Shape** | doc-only (one throwaway probe outside the repo) |
| **Confidence** | Ran fully: `/research` (audit, landing, graduation), `/discovery` (seed, Pass 1, Brief), `/retro` step 0. **Not exercised:** a second discovery pass, any render, any sitting. |
| **Date** | 2026-12-14 |

Not a continuation of another file.

---

## Items, ranked

### 1 — An open question carried from an earlier doc was put to the lead three times; the answer was in a file on the machine `[self-error-doc-could-prevent]`

**Grounding.** The research of 2026-12-11 left *"which pictures are the new eyes made from?"* as the lead's question. My audit repeated it as waiting for the lead. The platform's phase doc repeated it again, citing my audit. Its session then put it to the lead, and I put it to him twice more, each time ending on *needs input*. He answered with some heat that the meshes and the test materials were all there. Ten minutes of reading then showed the new character's eye meshes already bound the Genesis 9 eye picture: nothing had ever waited on him. `research.md` pushed me the wrong way here: *"If the lead can answer it in one line, ask — don't probe."* Discovery's fork test 1 (*ANSWERED?*) would have caught it, but it binds discovery, and the question was authored and re-carried in research.

**Proposed fix.** In `research.md` §Seeds decay: *"An OPEN QUESTION carried from an earlier doc is a seed too. Before repeating it as the lead's, open the artifact it is about (the file, the binding, the folder) and run discovery's fork test 1. A question three docs repeat is three copies of one unverified claim."* And narrow the *ask, don't probe* line to facts only the lead holds (ownership, intent), not facts a file on disk holds.

**Where it'd live.** `research.md` (portable).

---

### 2 — The sweep for what concerns this repo looked at commits and missed the session that mattered `[doc-gap]`

**Grounding.** `LOCAL_DELTAS.md` §Separation has the sweep: footers here, the consumers' active phase docs, their unpushed commits. I fetched each sibling and grepped its commit subjects for the library's name. The platform's umbrella repo showed nothing recent. But its docs are a submodule, and that day's skin phase lived there as local commits: a phase that names the library as *Primary*, lists a row owned by the library, and was in live discovery. I found it only because the lead pasted one of its questions. `ListAgents` would have shown the session by name in one call.

**Proposed fix.** One line in that sweep: *"The platform's docs are a submodule: list ITS unpushed commits and read its Roadmap's active entries. And list the live sessions (`ListAgents`) before the sweep: a consumer's phase opened today is in a session before it is in a commit subject."*

**Where it'd live.** `LOCAL_DELTAS.md` §Separation (local; the `ListAgents` half may be portable).

---

### 3 — Python with OpenUSD from a scratch script took three tries `[doc-gap]`

**Grounding.** The probe needed `pxr`. `conda run -n imrsv-usd-tools python` has no `pxr`. Sourcing `activate-usd-tools.sh` and running the system `python` segfaults. Only both together work. The recipe exists inside `tools/parity/strands.py` (`read_usd`), which I found afterwards.

**Proposed fix.** One line under `docs/ToolingConventions.md` §Entry points: the paste-ready form, `conda run -n imrsv-usd-tools bash -c 'source tools/usd-toolchain/activate-usd-tools.sh; python <script>'`, and that either half alone fails.

**Where it'd live.** `docs/ToolingConventions.md`, or a `docs/Learnings/` entry.

---

### 4 — A research run that graduates into discovery is not told to give a context reading `[doc-gap]`

**Grounding.** `research.md` §Lead-directed graduation says to name the lane entered. `discovery.md` gives the fresh-session rule only for the verb *after* `BRIEF READY`. I entered discovery in the same session at about 200k and reached the Brief past 330k. It worked, and the research context paid for itself (the rulings and the first findings were mine). This is a fourth report of the reading-cost theme; I add only the seam.

**Proposed fix.** In §Lead-directed graduation: *"Give the context reading with the lane you name. Stay when the research just done is the discovery's seed; offer a fresh session when it is not."*

**Where it'd live.** `research.md` (portable).

---

## Keep these

- **The premise probe on the real fixture** (`discovery.md`, fork test 1 and the fixture rule). Five overlays showed the eye picture fits, and the nail and mouth pictures do not. Without them the Brief would have promised a Genesis 9 mouth.
- **Telling the live sibling session the split by message.** It agreed within minutes and returned a fact no doc held yet: the master under the eye may be rebuilt.
- **Read back the commit by its own SHA, and push the tip by value.** Two other sessions' commits sat under mine; the range was read before the push and named to the lead.
- **Anchored edits that abort unless the anchor occurs once.** Every doc edit this run went through it; none landed in the wrong place.
- **Label paired output.** A `paste` of two greps mis-paired names and states by one row; the odd result was caught and re-read per line before it reached the doc.

## Dead weight

- **The seed commit's Roadmap move when Pass 1 follows in the same response.** The entry was written last in `## Future` by research, moved after Phase28 by the seed commit, and moved to `## Active` by the Brief, all within an hour. The middle position never had a reader.

## Open questions

1. **For the Refiner:** a finding must record its probe's exact invocation, and this repo is public while the inputs are licensed and named by private paths. I put the commands in a local README beside the probe and cited that path in the Brief, as Phase33 did. Is that the sanctioned shape? No doc says so.
2. **For the lead, already in the Brief:** the mouth keeps the library's own materials, and the reference panel is the source picture. Both are marked *unless the lead says otherwise*.
