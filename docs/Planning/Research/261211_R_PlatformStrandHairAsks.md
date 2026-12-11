# Research — The platform's asks for strand hair: a strand hair master and its first articles (2026-12-11)

**Mnemonic:** `STR` — reports `R-STR-n` (for the ledger), asks `Q-STR-n` (for the library).
**Mode:** an asks doc, written from the platform's side. It commits the library to nothing.
**Asked by:** the platform's lead, 2026-12-11, *"send"*. On the look of strand hair: *"Seems liek the entire point of the phase doesn't it?"*
**Public repo:** needs and uses only. No consumer paths, code or tracker numbers.

**Read against:** this repo at `d8d9df7`:
- the Unreal masters' builder (its `Hair` master: matte, default lit, masked, two-sided, made for cards);
- `docs/specs/Ontology/MasterSet.md` (*"Strands stay planned"*);
- the Roadmap's *Hair That Reads as Hair* (*"on cards now and on strands later"*);
- `260928_R_HairAndNailRendering.md` (H5, *"a strand master whose article would not be `open_pbr_surface`"*);
- `PlatformDependencies.md` (no row names strands).

**Passes:** the reports and asks below are the platform's (Pass 1, 2026-12-11). The library's reading, the open questions and `## Resolved` belong to the doc.

---

## Reports — for the ledger

**R-STR-1 — The platform now shows head hair as strands.**
- The app draws a character's head hair as many thousands of real hairs, on the Desktop and in the headset. It shows the hair and never edits it.
- The people it is for are made on the new human mesh (the Open Morphology Foundation's), not the older MakeHuman body.
- Card hair stays as it is for the people and hairstyles that have it. Brows and lashes stay cards.

**R-STR-2 — Strands cannot use the card Hair master.**
- Unreal draws strands only with a material on its **Hair shading model**, flagged **used with hair strands**, with an opaque or masked blend.
- The library's `Hair` master is default lit on purpose: the lead's ruling for cards. It cannot draw strands, and nothing else in the library can either.

**R-STR-3 — The look is the point of the platform's work.**
- The lead: the look of strand hair is *"the entire point"*. The platform does not draw strand hair in Unreal's own default hair material as its look.
- Each strand hairstyle is shaded by a library material bound by name, as every character material is.

## Asks — for the library

**Q-STR-1 — A strand hair master in the Unreal masters.**
- Hair shading model, usable on hair strands and on a skinned character, opaque or masked.
- It is built by the library's own builder and adopted by the platform as the other masters are.
- The platform's renderer settings for strands (eight hair samples a pixel on the Desktop) are the platform's own.

**Q-STR-2 — The first strand hair articles.**
- A natural range to start, named like the card articles, so the platform binds one by name on a hairstyle.
- How many, and which, is the library's call.

**Q-STR-3 — The colour control.**
- The app's one hair colour row writes `base_color_tint` on every visible hairstyle, and on the brows and lashes. A Creator expects it to colour strand hair too.
- Can the strand articles take `base_color_tint`?
- The card articles are authored light, because the tint only darkens. Whether strand articles follow that, or carry colour another way (pigment), is the library's design.

**Q-STR-4 — What a USD viewer shows.**
- A strand article's shader in MaterialX is the library's ruling. Its research notes that a fibre model would be the first article not on `open_pbr_surface`.
- The platform asks only that a USD viewer opening a composition still draws the hair in a sensible colour.

**Not asked:** any change to the card `Hair` master, its articles or the dither. No strand geometry is asked: the hair itself comes from the project that makes the body.

**Suggested ledger row (the library's to write):** *M16 — strand hair master and articles (Q-STR-1 … 4) — OPEN.*
