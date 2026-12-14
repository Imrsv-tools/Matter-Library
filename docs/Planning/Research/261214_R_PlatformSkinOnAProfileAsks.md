# Research — The platform's asks for skin: the reach in a named place, and the skin on a Subsurface Profile (2026-12-14)

**Mnemonic:** `SOP` — reports `R-SOP-n` (for the ledger), asks `Q-SOP-n` (for the library).
**Mode:** an asks doc, written from the platform's side. It commits the library to nothing.
**Asked by:** the platform's lead, 2026-12-14, by accepting the plan that sends it. On the two looks it rests on: the skin with its real reach, *"Top middle looks good."*; the skin on a profile with half the light left un-blurred against three quarters, *"2 is better than 3 to my eye"*.
**Public repo:** needs and uses only. No consumer paths, code or tracker numbers.

**Read against:** this repo at `448e425` (its origin), and the working tree on the lead's machine at `124019a`:
- `docs/specs/Contract/LCDSchema.md` §Shine maps (*"`subsurface_radius = article's subsurface_radius × (1 + 4 × scatter_map)`"*, *"Needs the article's own `subsurface_radius`"*);
- `docs/specs/Authoring/SkinMaps.md` (the scatter picture: *"radius × (1 + 4 × map)"*);
- `docs/specs/Ontology/MasterSet.md` (the `Subsurface` master is also the stones', the wax's and the eyes');
- the article `Skin_Neutral_Clean_Base_s001_v01.mtlx` (the node `subsurface_radius_mapped`);
- the Unreal masters' builder (the `Subsurface` master, built on the engine's own function);
- `PlatformDependencies.md` (P38, P39) and `261214_R_WhereWeStand.md`;
- the library's *Known-Good Materials on the New Body* phase, which expects this doc and leaves the master's rebuild to it.

**Passes:** the reports and asks below are the platform's (Pass 1, 2026-12-14). The library's reading, the open questions and `## Resolved` belong to the doc.

---

## Reports — for the ledger

**R-SOP-1 — A skin that wears a scatter picture has never been drawn by the platform with its own reach.**
- In such an article the surface's `subsurface_radius` is not a written number. It is wired to the graph: the article's reach × (1 + 4 × the scatter picture).
- The platform's reader takes an article's value where a number is written, and reads a number inside a graph only from a node it can find by name (`base_color_const`, `roughness_const`, `metalness_const`).
- The reach has no such name. It is the second input of `subsurface_radius_mapped`, an unnamed literal (0.00241 in `Skin_Neutral`).
- So no reach is sent, the consumer's default stands (1.0, a metre: OpenPBR's own default), and the master multiplies it by the scatter picture as designed.
- Seen as: a dark, flat face that flickers and whose colour swings as the camera turns. With the article's own reach set by hand on the running skin, all of it goes (table below, rows 1 and 2).
- Two articles wire the reach today: `Skin_Neutral` and the local test skin on the lead's machine. The reach is the only article value lost this way: every other wired input was swept and is already met.
- The library's recipe has a home for the number (`subsurface_radius`). It is the built article that carries it unnamed.

**R-SOP-2 — Measured: what a skin on a Subsurface Profile gives.**
- One face, one view (three-quarter, 45 cm), the lead's look-dev lights, the Desktop view at full effects quality, the local test skin on the new body. 8-bit display values.
- *Flicker:* how much a pixel changes frame to frame with nothing moving. *Fine detail:* how far a pixel stands from its neighbourhood (5.00 with no glow at all). *Swing:* how much the cheek's colour changes as the camera turns in place.

| Arm | Flicker | Fine detail | Swing | Flicker with FXAA |
|---|---|---|---|---|
| Today's skin as the platform draws it (the reach never arrives) | 2.71 | 3.75 | 11.9 | 13.9 |
| Today's master with the article's real reach (the look the lead passed as the baseline) | 0.60 | 2.79 | 1.5 | 2.99 |
| No glow (control, never a candidate) | 0.48 | 5.00 | 1.5 | 1.99 |
| Profile skin, all light blurred | 0.55 | 2.83 | 1.6 | 3.07 |
| **Profile skin, half the light left un-blurred** | **0.45** | **3.62** | 1.5 | 2.29 |
| Profile skin, three quarters left un-blurred | 0.44 | 4.26 | 1.5 | — |
| Profile skin, the separable method, all light blurred | 0.65 | 2.94 | 1.5 | 3.38 |
| Profile skin with a second highlight wired on the slab (four settings) | 0.55 – 0.56 | 2.83 | 1.6 | — |

- The same arm repeated agrees to 0.01.
- Today's master blurs all the diffuse light whatever the scatter weight: weight 0.5 moves fine detail from 2.77 to 2.80. A correctly sized glow there costs about 45 % of the fine detail.
- A profile's un-blurred share gives the pores back, and that skin is the steadiest arm measured.
- The separable method is not steadier than the profile's default method. No change of method is needed.
- The second highlight is the profile's own (two roughness factors and a mix, at Unreal's defaults 0.75, 1.30, 0.85 in the try). A second roughness on the slab changed nothing.
- The try skin drew on the skinned body inside the platform's per-pixel material budget, with the skin's pictures, with no line down the face. Its reach still followed the article and the scatter picture per pixel.
- **Not measured:** the profile's reach against a path-traced reference (the platform does this next and reports the number); the eyes, teeth, tongue and the stones on a rebuilt master; a profile in a packaged app; the headset itself.

**R-SOP-3 — The skin's relief reads too strong once less light is blurred.**
- The lead on the no-glow control: *"the bumps on 4 look very unnatrual like the normal is turned way up"*. The same relief is what made the three-quarter arm read worse to him than the half.
- So the un-blurred share and the normal picture's strength are tuned together. The test skin's normal strength against its source was not measured.

**R-SOP-4 — A working try of the profile master exists.**
- A patched copy of the library's master builder, kept outside this repo on the lead's machine: the `Subsurface` master's own graph, its front replaced by one Substrate slab that names a Subsurface Profile. The roughness is on the slab; the reach is the profile's, scaled per pixel by the article's reach and scatter picture.
- It is the record of what R-SOP-2 measured. The lead can hand it over. It is a try, not a proposal for the builder's shape.

## Asks — for the library

**Q-SOP-1 — The reach in a named constant, and in the contract.**
- In every article that wires `subsurface_radius` through the graph, the article's reach sits in a node named `subsurface_radius_const` with a `value`, and the mapped multiply reads it. The name follows the library's own `<input>_const` convention.
- The contract says so where it gives the formula, as it does for the other named constants.
- The local test skin is rebuilt by the library's tool so it holds the same node.
- The platform then reads the reach with the reader it already has. Nothing else in an article changes: the number, the formula and what any renderer draws stay the same.
- This one is small and does not wait on Q-SOP-2. The platform's first look at the skin by its real path waits on it.

**Q-SOP-2 — Skin on its own slab with a Subsurface Profile.**
- The skin's master names a Subsurface Profile asset, built and shipped by the library's builder beside the masters.
- About half of the light is left un-blurred as the start (the lead's pick, above).
- The reach stays the article's, per article and per pixel, in metres, with the scatter picture's multiplier as today. A skin's colour ratio (`subsurface_radius_scale`) still means what it means today.
- **Stones, wax and the other non-skin articles on `Subsurface` draw as today.** A profile fixes the colour ratio and the un-blurred share per profile, so they cannot simply share the skin's.
- Whether that is one master taking a profile per kind, or a new master token for skin, is the library's decision. The platform resolves whatever token an article declares.
- The eyes, teeth and tongue wear the same master today. How they draw on a rebuilt one is not tested. The platform reads their pictures before and after and reports a difference with the pictures.
- The old build of the master goes when the new one lands: the platform keeps no switch between the two.

**Q-SOP-3 — What a skin's maker can set, written in the skin-making brief.**
- The profile's reach, its un-blurred share, and its two highlight roughnesses and their mix, as values a skin's maker sets. Skins that differ in the un-blurred share or the colour ratio need a profile each; how that is named is the library's.
- The strength a skin's normal picture is made to (R-SOP-3).
- The lead picks the numbers on a sheet the platform makes on the delivered master. They arrive as a dated addendum to this doc, with the reach from the path-traced reference.

**Q-SOP-4 — The served-library check and local test articles (the ledger's P39).**
- Read on the platform's side: its check has no rule about the `local/` folder. It fails on *listed, not in the checkout*, because its own list of the checkout leaves local articles out.
- The platform changes its check to count them, using the library's own list of local entries in its serve-to-Stage tool. No change is asked of the library. This is the report that P39 is the platform's and is being done.

**Not asked:** new eyes, nails or mouth materials (the library's *Known-Good Materials on the New Body*); real skins for the new body; an article that names its pictures per tile (the later half of P38: the platform's half, a body with several tiles wearing one skin, is being built on its side); any change to the stones' look.

**Suggested ledger row (the library's to write, under its next free id):** *skin on a Subsurface Profile, and the reach in a named constant (Q-SOP-1 … 3) — OPEN; Q-SOP-1 first.*
