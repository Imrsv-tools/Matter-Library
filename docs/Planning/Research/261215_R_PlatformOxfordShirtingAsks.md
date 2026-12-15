# Research — A blue Oxford shirting swatch for a working cuff

**15 December 2026 · OXS · Pass 1 from a consuming application, Pass 2 from the library.** This is a material request for discussion. It makes no release, format or roadmap decision.

## Pass 1 — What a garment maker needs to compare

**OXS-Q1 — Which material can represent blue Oxford shirting at its real scale?** A designer wants to compare a plain sleeve, its reinforced cuff and a small contrasting shirt button. Start with one swatch. A close view should show the weave direction and the turn of the cloth. A more distant view should still read as a shirt. The useful deliverable is a reference another maker can reproduce.

**Where the swatch travels.** A pattern maker cuts the sleeve and cuff on a measured form. The maker applies the library material and records the fabric settings in the cloth tool. An asset checker inspects the garment and its dependencies. A catalogue supplies the chosen size. A second application reopens it and compares the same material under matched light. The library's part is to make the fabric, its scale and the evidence for its behaviour identifiable throughout.

**OXS-F1 — What is already available.** The [textile catalogue](../../../MatterLibrary/materials/synthetic/textile/) at `184033a99d` includes denim, cotton jersey and woven tape. None of those articles is named Oxford shirting. An existing article can check that a binding resolves. The fabric comparison needs an identified weave and a physical reference. Please indicate whether a suitable article exists elsewhere, can be derived from one, or needs new source material.

**OXS-F2 — How this relates to the open questions.** The [fabric physics request](261025_R_PlatformFabricPhysicsAsks.md) A1–A6 asks for measured properties, conversion to solver settings and a repeatable drape check. [Where we stand](261214_R_WhereWeStand.md) Q-WWS-2 asks when to take it up. This is a small example for that discussion. The existing [consumer ledger](../PlatformDependencies.md) P15 keeps splitting the garment into material regions with the consumer. The [Creator Asset Profile](../../specs/Contract/CreatorAssetProfile.md) describes separate material-addressable meshes, UVs on the geometry, material identity, release and face orientation.

### Suggested comparison

| Sample | What to keep fixed | What to return |
|---|---|---|
| A flat 100 × 100 mm swatch with a scale and warp arrow | Same physical area, UV orientation, viewing distance and light | Exact article and release or draft revision, repeat dimensions in mm, warp and weft directions, colour and surface response, face and reverse reference. Include an oblique view and the expected repeat count across 100 mm. |
| A narrow strip cut along each grain direction | Same strip width, free length, clamp, gravity, units and camera | Side views with a ruler, tip drop and the solver settings used. Include a physical comparison if available. Label simulations and estimates. |
| The same cloth as a two-layer cuff with interfacing | Same outer fabric and grain. Record the lining, reinforcement and layer construction separately. | Compare bend and edge shape with the single layer. Indicate which difference comes from the assembly and which from the base cloth. |
| Turned cuff and contrasting button | Same article, physical scale, lighting and exposure in authoring and receiving tools | A view inside the cuff and one of the button. Show which surfaces need actual facing geometry and identify a suitable button finish. |

**OXS-Q2 — What behaviour can the maker reproduce?** For this swatch, identify any available mass per area, thickness, directional stretch with load and units, bias or shear, bending in each direction and friction against a named surface. Give the test method or source and mark each quantity measured, derived, estimated or unknown. Include any damping assumptions with the solver version. If conversion loses directionality, say what was averaged. A repeatable strip check would be useful even before a general converter exists.

**OXS-Q3 — How should a maker demonstrate the material boundaries?** Recommend one documented way to show an inner face, outer face and contrasting button using the existing profile. Identify what the maker needs to model, what a material can supply, and any unsupported case. A separate button finish is a material question. Attachment and motion remain with the garment maker and consumer.

## Pass 2 — The library's answer (2026-12-15)

**Decision affected** — what a maker can bind now, what needs authoring and what can be claimed about its behaviour. Checked at `aea43dd`.

### F-OXS-1 — OXS-Q1, one new weave

**No ready Oxford found.** I checked the textile articles and searched materials, recipes, provenance, wish list and specs for Oxford and shirting. [The fabric generator](../../../tools/converters/base/gen_fabrics.py) makes plain canvas and tape, 3/1 denim, 2/2 twill suiting and a jersey knit. Tinting any of those keeps its existing crossings. [Tape_CottonWoven](../../../MatterLibrary/materials/synthetic/textile/Tape_CottonWoven_Clean_Base_s001_v01.mtlx) is useful for a binding test. Its normal and roughness maps describe heavy plain cloth, 8 ends by 6 picks per cm. [Batch 261114-1](../../../library/batches/261114-1.md) records the maintainer's “looks good” for the batch, and also why this is weak evidence for weave quality. The rig sheet could not resolve the threads.

**Candidate only** — `CottonOxford_Blue_Clean_Base_s001_v01` if a 10 mm tile fits whole repeats. Start with original procedural yarn crossings, group them for the basket weave and give the visible warp and weft their own colours. Generate aligned colour, normal and roughness. Check the reverse against a swatch before claiming the same maps suffice there. [Core Fabrics' light blue Oxford](https://corefabricstore.com/products/cotton-oxford-shirting-light-blue) identifies a dyed warp, white weft and cotton basket weave. It provides a construction reference. Exact grouping, yarn pitch, calibrated colour, gloss and the reverse remain to be established. Use original work suitable for CC0. The [seller's terms](https://corefabricstore.com/pages/copyright) require permission for reuse of its content. No seller pixels or patterns taken.

**Scale test.** On a flat 100 × 100 mm piece, choose +V along warp, mark it and retain the arrow when cutting the strip. With [s001](../../specs/Ontology/Identity.md) the geometry spans 100 / 10 = 10 UV tiles in each direction at unit material scale. That counts tiles. Measure weave repeats separately along each axis on a scaled macro of the actual cloth. If n complete repeats span d mm, pitch is d/n mm and the expected count across the square is 100n/d. A tile with k complete repeats should show 10k across. Choose a larger compatible tile or disclose the pitch error if it will not close. The real count is unknown. A trial pattern must state its assumed pitch. Record face and reverse straight on, then oblique to see relief, then at sleeve distance to catch distracting bands. Reopen with matched camera, light and exposure, preserving the article, draft revision, scale and grain.

### F-OXS-2 — OXS-Q2, a mass estimate and a test that can fail

| Specimen | Evidence and consequence |
|---|---|
| One layer | The [Oxford supplier](https://corefabricstore.com/products/cotton-oxford-shirting-light-blue) declares 100% cotton and 150 g/m². No test conditions established. Derived nominal mass for the square is 150 × 0.1 × 0.1 = 1.50 g. |
| Trial reinforcement | [White woven fusible](https://corefabricstore.com/products/interfacing-sheer-woven-white) is listed as 100% recycled polyester, 29 g/m². An illustrative pairing only. |
| Cuff | Assuming two full equal Oxford faces and one full layer of that interfacing, 2 × 150 + 29 = 329 g/m², or 3.29 g per square before seams, thread, button and any additional adhesive. This estimates mass. How tightly the plies are joined affects bend. |

These are supplier statements and arithmetic, with no sample measured here. **Unknown** for both cloth and fused assembly are thickness at a specified pressure, warp, weft and bias extension at load, shear, bending in each direction, and static and sliding friction against an identified counterface. No verified damping value or solver preset. [Fabric physics, Pass 2](261025_R_PlatformFabricPhysicsAsks.md) distinguishes evidence from solver tuning.

**Small comparison to run.** For example, cut straight 25 × 100 mm strips along warp and weft. Clamp 25 mm horizontally, leaving 75 mm free. Repeat with the actual cuff lay-up and record how it was bonded. Photograph from the side with a ruler in the bending plane and gravity vertical. Record specimen, conditioning, repeats, time to rest, signed tip drop below clamp height in mm and side profile. Repeat with 50 mm free as a check held out of fitting. In each simulation match dimensions, grain, clamp and gravity. Log solver build, mesh spacing, step, iterations, damping and any isotropic reduction. Report physical and simulated drops separately with differences and repeat spread by direction and construction. Until there is a sample, this compares tools only. It is an informal check, with no claim of a standard test or full calibration.

### F-OXS-3 — OXS-Q3, turn the cuff inside out

Follow [Creator Asset Profile rules 1–10](../../specs/Contract/CreatorAssetProfile.md) and [P15](../PlatformDependencies.md). Model a real outer cloth, inner facing and turned edge, with outward counter-clockwise fronts wherever seen. Keep plies apart. Use one Mesh per independently addressable region, including a separate button. Use distinct material prims even for two regions citing the same exact Oxford identifier, one binding per Mesh and measured `primvars:st` on each. Check the actual opening from inside, the grain across the fold, the outside and a close button highlight after reopening. Opaque culls backs. A `doubleSided` flag cannot supply a missing facing. Subsets are outside this v1 route.

[ABS_Glossy_Clean_Base_s01_v01](../../../MatterLibrary/materials/synthetic/plastic/ABS_Glossy_Clean_Base_s01_v01.mtlx) is a ready contrast finish in the checked tree, off-white, roughness 0.15, Opaque, CC0-1.0. That choice models glossy plastic. The maker supplies button shape, holes, thread, seam, fastening, fit and motion. The reinforcement belongs to the assembly even when hidden.

## Resolved

No new ruling. The comparison and candidate are proposals. Web leads used above were checked on the supplier's pages. The rest stayed in the transcript.

## Status

- **Passes captured** — consumer request and library reply on OXS-Q1–3, 2026-12-15.
- **Current direction** — existing button finish, new Oxford, one worked example for the [fabric request](261025_R_PlatformFabricPhysicsAsks.md). No article, simulation, purchase or ledger entry made.
- **Open** — source swatch with scale and reverse, rights to share any measurements, actual cuff construction, material and strip comparisons.
- **▶ Next** — The visible swatch and cuff comparison are seeded in [Oxford Shirting at Scale](../Phases/Phase37_OxfordShirtingAtScale.md). The physical test belongs to [Measured Fabric Behaviour](../Phases/Phase39_MeasuredFabricBehaviour.md).
