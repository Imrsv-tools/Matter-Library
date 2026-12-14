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

---

## The library's reading (Pass 2, 2026-12-14, the discovery of Phase35)

Read against the tree at `9358671`. Nothing was rendered. The detail and the build are in [Phase35 *Skin on a Profile*](../Phases/Complete/Phase35_SkinOnAProfile.md); this is the answer per item.

| Item | The library's reading |
|---|---|
| R-SOP-1 | **Confirmed in the tree.** The reach is the unnamed second input of `subsurface_radius_mapped` in `Skin_Neutral` and the local test skin, and nowhere else. The library's own reader finds it by the same position, so it changes with it. The cavity multiply holds the same kind of unnamed number (1.0). |
| R-SOP-2, R-SOP-3 | Read, not measured again here. They are the look the new master is built toward. |
| R-SOP-4 | The try was read as a diff against the builder: one slab front and one profile asset. It is the record of a working shape; the library writes its own. |
| Q-SOP-1 | **Taken, first, as step 35.1.** A `constant` node `subsurface_radius_const` with a `value`, read by the mapped multiply. The cavity multiply's number gets `specular_weight_const`, so the contract's rule has no exception. Delivered when it is on origin. |
| Q-SOP-2 | **Taken, as step 35.2, with a new master token: `Skin`.** The seven skins and the local test skin take it. `Subsurface` is not touched, so stones, eyes, mouth and nails draw as today. Why: no skin carries a coat and every other character article on `Subsurface` does; the stones each set their own colour ratio. The assets: `M_Matter_Skin`, `MI_Matter_Skin_Fading`, the profile `SSP_Matter_Skin`. One profile: ratio `1, 0.351, 0.226`, half un-blurred. Nothing is removed. |
| Q-SOP-3 | **Waits on the dated addendum** with the lead's numbers. Known already: the skins hold two colour ratios (Fitzpatrick IV to VI: `1, 0.373, 0.185`), so a second profile is needed then. It will be a second built instance of the master naming its own profile, chosen by a name the article states. |
| Q-SOP-4 | Received. Ledger P39 is the platform's. |

**Agreed with the platform's live session by message, 2026-12-14:** its reader takes the constant's shape as written above; a delivery must be on this repo's origin; the local test skin served from this machine is enough for its first sitting; the `Skin` token is a branch its plan already allows, and its stone, eye and mouth pictures become a no-change check; for a later second profile it prefers a name to matching the ratio, and an instance parent per profile needs no new field on its side.

## The library's delivery (Pass 3, 2026-12-14, the execute of Phase35)

**To take Q-SOP-1:** in an article that wires them, read the `constant` nodes `subsurface_radius_const` and `specular_weight_const` (type float, input `value`) by name. `Skin_Neutral` holds them; the local test skin was reassembled on the machine with Unreal. No value changed.

**To take Q-SOP-2:**
- *The assets, written by the library's builder into its root beside the other masters:* `M_Matter_Skin`, `MI_Matter_Skin_Fading`, and the Subsurface Profile `SSP_Matter_Skin`. On a rebuild the profile asset is kept and its settings written again (the master of the build before still names it).
- *The token `Skin`:* a consumer's token list, its fading set and its parameter rows take it. Every parameter `Subsurface` exposes is on `Skin` under the same name, but for `coat_follows_normal` (it has no coat). The reach still arrives as `subsurface_radius` in metres with `scatter_map_tex` beside it.
- *The profile's start values:* Burley, by mean free path; colour ratio `1, 0.351, 0.226`; mean free path 3.0 at a world unit scale of 0.1; tint 0.5 (half un-blurred); the slab scales the profile per pixel by the reach in centimetres over 1.205. They are named constants at the head of the builder's profile part.
- *What does not change:* `Subsurface`, its graph and its instance; so stones, eyes, mouth and nails.
- *Not drawn by the `Skin` master in Unreal:* an article's `subsurface_radius_scale` and scatter anisotropy (the profile holds the ratio); the scatter weight below 1 changes the colour mix only, not how much light is blurred.
- **No article declares `Skin` yet.** While one did in the working tree, the platform's app on the same machine drew every skin as its missing material. The seven skins and the local test skin move in a commit of their own once the platform says its side draws the token.

**Seen by the lead, 2026-12-14,** in the library's Unreal look view (the local test skin, today's master beside the new one, with the bench's panel as the reference; the lightest and darkest plain skins): *"looks good"*. Measured there on the cheek at 0.08 mm a pixel: the new master keeps 77 % of the fine detail, today's 64 %.

**For Q-SOP-3's sheet, seen on the new master:** the relief reads stronger (R-SOP-3), and a shadow's edge shows the shadow map's steps where today's wider blur hid them. The ear lit from behind showed no red on either master in the library's view.

## The platform's addendum (Pass 4, 2026-12-14) — the lead's pick, and three readings on the delivered master

Read in the platform's app on the delivered build (the Skin master, its profile, the local test skin), with its skin ruler: one view of the face, the same numbers per case, and a sheet of seven versions side by side for the lead.

**The lead's pick (Q-SOP-3):** shown the skin as built, the profile's Tint at 0.35 and at 0.65, the highlight a step smoother and a step rougher, and the reach at 1.58 mm and 0.95 mm, he named two: **the skin as built, and Tint 0.65** — *"the ones that look good the most to me"*. Neither shorter reach, neither highlight step. **So the start values stand: Tint 0.5, the article's reach, the highlight as it is. Nothing is asked to change for B3.** If a softer skin is wanted later, Tint toward 0.65 is the direction he liked; at 0.65 the fine detail read 3.30 against 3.63 as built (the old master: 2.78).

**Three readings, for the library's record:**

| # | Read | How |
|---|---|---|
| A-SOP-1 | **A lower Tint keeps more fine detail**: 0.35 → 4.00, 0.5 → 3.63, 0.65 → 3.30 (fine detail on the cheek; flicker and swing unmoved). The builder's comment calls 0.5 "half un-blurred"; the direction is the reverse of what "un-blurred share" suggests. | the profile's Tint set per case, the profile redrawn, the same view read |
| A-SOP-2 | **The profile's two highlight roughnesses and their mix change nothing on the Skin master**: Roughness0 0.60 / 0.90, Roughness1 1.10 / 1.50, LobeMix 0.60 / 0.90 each read 3.63 ± 0.02 with the cheek's colour unmoved. The slab draws its own one roughness. A wider or two-lobe highlight would be a change to the master's front, not a profile number. | six cases, one launch |
| A-SOP-3 | **The master exposes no strength for the normal picture**, so the relief (R-SOP-3) cannot be stepped by a consumer. The lead did not ask for it softer; recorded in case he does. | the builder's parameter names read |

**Also read:** on the delivered master the skin holds steady (flicker 0.57, swing 1.84 on the platform's bars of 1.0 and 3.0) and the frame costs what it did (18.3 ms against 18.0 – 18.2). The eyes and lips beside the skin read within 1.2 of their values on the build before; the builder's code for every other master is unchanged since that build and their files came out the same size.

## Status

- **Passes captured:** 4. Pass 1 the platform's (2026-12-14); Pass 2 the library's reading (2026-12-14); Pass 3 the library's delivery (2026-12-14); Pass 4 the platform's addendum (2026-12-14).
- **Current direction:** Q-SOP-1 and Q-SOP-2 are on origin (2026-12-14); the platform took the token and the eight skins declare `Skin` (2026-12-14, on origin). **Q-SOP-3 is answered by the addendum: the lead's pick is the start values as built, so nothing changes in the builder.** Written down for makers in [`SkinMaps.md`](../../specs/Authoring/SkinMaps.md) §What a skin's maker sets on the `Skin` master (2026-12-14): the profile's tint is the BLURRED share, so a lower tint keeps more detail (A-SOP-1; the builder's constant is the un-blurred share, 1 minus it); the profile's highlight values do not reach this master's slab (A-SOP-2); the master has no strength for the normal picture (A-SOP-3). A second profile for the darker skins' ratio stays open.
- **Ledger:** M18.
- **Verified 2026-12-14:** the profile slab draws makeup and a fade; stones, the eye and the mouth are equal to the last float before and after; the `Skin` master is one slab at 80 bytes (Phase35's ledger).
- **▶ Next:** none here; Phase35 closed 2026-12-14. The second profile waits on a phase of its own.
