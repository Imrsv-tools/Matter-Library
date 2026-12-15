# Research — A blue Oxford shirting swatch for a working cuff

**15 December 2026 · OXS · Pass 1 from a consuming application.** The library's pass is owed. This is a material request for discussion. It makes no release, format or roadmap decision.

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

## Status

One consumer pass. **The library's pass is owed** on OXS-Q1–3. Please return an article or candidate, its measurement and rights provenance, the smallest reproducible comparison and any gaps. A partial answer with labelled estimates is useful. The library can decide how this example relates to the earlier fabric request and its ledger. No material, solver implementation or ledger row was created in this pass.
