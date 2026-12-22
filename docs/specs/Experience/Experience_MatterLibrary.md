# Experience — Matter Library

> **Brought home 2026-09-23** (Phase01 step 1.3) from the IMRSV platform docs. **This repo is now the authority** for this spec; consumers point here.

**Status:** partial product direction. Much of the release and experience mechanics is still being built (the lead, 2026-09-23: "not in production… still building"). The Blender half of the Creator Golden Path is real (see §Shipped).

## Intent

The Matter Library is a **community-driven, versioned material library**. Its job is to give Creators high-quality, industry-standard materials that travel across Blender, Unreal-based apps, and USD/MaterialX-aware tools, without forcing every composition or model asset to carry heavy repeated texture payloads.

Its content is CC0: contributions are freely and fully distributable, contributors are credited, and consumers are asked to credit the Matter Library. The dependable experience starts with a **curated, versioned release**. Community submissions feed future releases through review and curation.

> **Drift (2026-09-23):** the platform version of this doc framed the library as "the official, versioned material library for IMRSV" and "a fixed official library… distributed by IMRSV". Rulings R1/R9 re-frame it as a community resource that IMRSV (and others) consume. The ideas below are carried in full; only the framing moved.

## Core Product Promise

A Creator can author a model with Matter materials, bring it into a consuming application, refine the look there, and share or play the result, without manually managing large texture folders.

The material identity stays stable across the chain. The heavy material data lives in an installed Matter Library release. Compositions and model assets carry material intent and small refinements, not duplicated texture libraries.

## Why It Exists

Materials are both an appearance system and a distribution strategy.

- Compositions stay lightweight because common textures are not repackaged into every composition.
- Consuming apps can update more often without forcing users to re-download the whole material library.
- The Matter Library can update on a slower cadence, because it is large, curated and shared by many consumers.
- Models authored in Blender use the same material identities that downstream apps understand.
- External MaterialX/USD workflows remain part of the pipeline instead of a separate import/export dead end.

## Creator Golden Path

> The **Creator Golden Path** is the end-user *consumption* flow below. It is distinct from the **Authoring Golden Path** ([`../Authoring/AuthoringGoldenPath.md`](../Authoring/AuthoringGoldenPath.md)), the pipeline for *making* Matter materials. Don't blur the two.

**The Blender leg — owned by this repo:**

1. A Creator makes a model in Blender.
2. The Creator assigns materials from the Blender-friendly Matter Library (the Asset-Browser library).
3. The Creator makes simple predefined refinements where supported: tint, dust, scratches, patina, wear.
4. The Creator exports the model with the Matter exporter, producing an [Open Matter Creator asset](../Contract/CreatorAssetProfile.md).

**Downstream — owned by each consumer:**

5. A consuming app (for example IMRSV Studio) adds the model.
6. It recognises the Matter identity and resolves it against an installed release.
7. It renders the material with its own runtime representation, not with texture payloads exported beside the model.
8. The Creator can refine the material there with the same bounded controls (the [Creator tier](../Contract/LCDSchema.md)).
9. The composition saves those choices and refinements.
10. Other instances resolve the same identity from their installed release.

*Consumer-side (IMRSV): the Studio/Theater steps, panels and recovery flows — see [Consumers](../Consumers.md).*

The point of the golden path is not universal ingest. It is a controlled, high-quality chain for content made the Matter way.

## Library Shape

The Matter Library should be understandable as a product, not only as a folder of files.

- **Curated release:** the versioned material set a manifest pins ([ReleaseModel](../Distribution/ReleaseModel.md)).
- **Material identity:** the stable name/version a composition or model uses to refer to a material ([Identity](../Ontology/Identity.md)).
- **Material payload:** the MaterialX definition, textures, previews and prepared runtime data installed with a release.
- **Blender-friendly library:** the authoring-side representation Creators use while modelling (shipped: the Asset-Browser library).
- **Consumer runtime representation:** the form each consuming app uses to render efficiently. Consumer-owned; for IMRSV see [Consumers](../Consumers.md).
- **Source MaterialX representation:** the portable material definition used by compatible tools.

A curated release is the dependable baseline. Other layers can exist, but they should not weaken the promise that a composition built against a release can be resolved later.

## Creator Roles

### Creator consuming materials

The main experience is simple: install a Matter Library release, use its materials while modelling or composing, and trust the consuming app to resolve them. This Creator should not need to understand MaterialX graphs, texture packaging, masters or file repointing. They should see material names, previews, scale and version information, and useful refinement controls.

### Creator contributing materials

A Creator may submit new materials or source textures. Submissions dedicate them under CC0 (see `CONTRIBUTING.md`) and do not immediately become part of a release: they move through review, cleanup, compatibility checks and release curation first.

### Maintainer (founding author)

Before community contribution is flowing, maintainers build the first curated library by running the [Authoring Golden Path](../Authoring/AuthoringGoldenPath.md) under the shipped-pixel rule. This is production infrastructure, not an end-user experience; it is named here so the chain is complete.

### Library curator

Curators decide which submitted materials enter a release, prepare the required representations, and protect compatibility across releases. This matters, but it should not distract the first usable chain: import, resolution, refinement and playback against a release.

## Versioning And Updates

The library will be large, so updates should usually be additive and diff-friendly.

> **Two version axes (don't conflate):** a **material** carries its own version (`vNN`, in its name); the **library release** is versioned separately as a semver set, and a release pins which `vNN` of each material it includes ([Identity](../Ontology/Identity.md)). **The manifest is the authoritative catalog:** a release is a lockfile, not a copy of files ([Manifest](../Contract/Manifest.md)).

- Releases are versioned.
- Existing compositions keep resolving against the materials they were authored with.
- Texture removal should be rare or avoided, because old compositions may depend on those assets.
- Quality upgrades need compatibility care: changing a base texture can alter the look of existing compositions.
- A consuming app should be able to tell the Creator when a required release or material is missing (consumer-owned behaviour).

The exact mechanics belong in the release specs. The experience requirement is that library updates never make older compositions silently wrong.

## Share And Export

Sharing and exporting are different experiences.

- **Share** with someone who has, or can install, the required release: the composition stays lightweight.
- **Export** for use outside that ecosystem: package the material payloads the composition needs. The exporter's **complete-portable** form does exactly this.

The Creator should not have to guess which mode they are in.

## Shipped

The Blender half of the Creator Golden Path is real (2026-07-17):

- **Installed Blender Asset-Browser library.** It offers **every Creator-selectable article in the working tree, each tagged with its status** (`draft` / `candidate` / `approved`; the asset's description says what that means) *(since 2026-09-27, Phase07 step 7.2; lead: "I would rather have everything in and 'uncalibrated' yet then a bunch of magenta")*. *(Superseded, kept: "It offers all **11 Creator-selectable articles** of `matterlib-0.1.0`." A new article could never reach Blender that way.)* **The library's Import Method must be Append (Reuse Data)** *(measured 2026-09-27, Blender 5.2.2)*: a newly added library defaults to "Pack", which links the material read-only, so every Creator slider is greyed out. **Since Phase07 (closed 2026-09-27) it holds 35 articles**, including the 19 character candidates (skin I–VI, lips, nail, sclera, iris, pupil, cornea, enamel, gum, tongue, cotton, denim, leather, hair) under `biological/{tissue,keratin,bone}` and `synthetic/textile`. **The hair article drops onto a card mesh as a solid card:** its strands are the mesh's own cut-out map ([LCDSchema §Cut-out map](../Contract/LCDSchema.md#cut-out-map-the-meshs-supplied-at-binding)), and **a Blender control for supplying a mesh's map is *(planned)*.** Today the rig's loader supplies it (`load_article.build(..., cutout_map=)`). **Since Phase08 (closed 2026-09-28) it holds 56 articles:** it adds `Hair_Natural` on the **Hair** master (an interim; a light fibre the tint takes to every natural colour), lips and nails for each of the six skin tones (`Lips_`/`Nail_FitzpatrickI…VI`, paired with the skin by name), and the wardrobe fabrics, each authored light so the tint reaches its colours: `Rubber_Natural` (`synthetic/polymer`), `Leather_Natural`, `Denim_LightWash`, `Canvas_Natural`, `Satin_Natural`, `Felt_Natural`, `StretchKnit_Natural`, `WoolSuiting_Natural`. *Offered, not ruled (2026-09-28):* a Blender helper that sets `uv_scale` from a mesh's measured UV density when an article is dropped on it ([LCDSchema](../Contract/LCDSchema.md) §Notes has the rule), so skin on a MakeHuman atlas does not draw its pores as furrows. **Since Phase09 (closed 2026-09-30) it holds 57 articles:** it adds **`Eye_Natural`** (one article for the whole eyeball, on Subsurface, with a wet coat), and `Hair_Natural` is now **matte and reads its hairstyle's picture**. Both take a mesh's **picture** (`base_color_map`, [LCDSchema §Base colour map](../Contract/LCDSchema.md#base-colour-map-the-meshs-picture-supplied-at-binding)) from the library's fit set when the rig binds them; **dropped from the Asset Browser onto a mesh, the eye is a plain eye colour and the hair its light colour, never magenta**, because a Blender control for supplying a mesh's picture is, like the cut-out's, *(planned)*. It excludes the system material `IMRSV_MissingMaterial` via the `creator_selectable` catalog field (default `true`; `false` only on the system material — see [RuntimeCatalog](../Contract/RuntimeCatalog.md)).
- **Blender representation = the faithful Blender masters** *(since 2026-09-27, Phase05 step 5.5)*. Each article is a `MatterLCD_<id>` node group built from its `.mtlx` by `blender/masters/load_article.py` on one `ML_<Master>` group per master (`blender/masters/build_masters.py`), which copies the MaterialX maths: the UV placement, the tint, the clamped roughness bias, up to three wear layers gated by the maskset, the TwoLayer blend, the cut-out, emission, transmission (thin and thick) and subsurface, and since Phase07 coat, fuzz and specular anisotropy (masters v6), and since Phase08 an `ML_Hair` master with soft coverage and a translucency part (masters v7). Since Phase09 the loader multiplies a mesh's supplied picture into the article's base (`load_article.build(..., base_color_map=)`, masters unchanged at v7). Since Phase10 a **deposit** wear layer (dust) covers the surface in its own colour, the Creator's `overlayN_color` (masters v8; MasterSet §Overlay semantic), and a colour the Creator sets travels in the export like any other Creator port (Phase10, closed 2026-10-01). Since Phase12 step 12.2 (2026-10-05) the **see-through colour** of a thin see-through article that declares it is a Creator control: the group's `transmission_color` swatch starts at the article's own colour (masters v9), and a colour the Creator sets travels in the export as `inputs:transmission_color`, connected from the article's nodegraph like any other Creator port. Since step 12.3 the same holds for a **solid** see-through article: its master works the absorption out from the swatch inside the group (masters v10), so a gem's body takes the colour set. Since step 12.4 a **light's colour and brightness** are Creator controls too: the group's `emission_color` swatch and `emission_luminance` value start at the article's own, the brightness has no maximum, and both travel in the export (masters v11). Since step 12.5 (2026-10-05) every see-through article declares the see-through colour (nine) and every light the light pair (three: `Neon_Signage`, `LED_WarmWhite`, `LED_CoolWhite`) *(was, earlier the same day: "today `Glass_Clear` and `Diamond_Brilliant` … and `Neon_Signage` and `LED_CoolWhite`; planned, the others")*. The wear sliders **move the picture**. The group's inputs are the article's Creator travel ports defaulting to its own values, so the exporter's sparse deltas are unchanged (an untouched material exports nothing). Parity with USDLiveView's renderer is measured, not assumed: `tools/parity/rig.py` (Phase05). *Still not shipped:* MaterialX-native Blender import (Blender's USD importer converts only UsdPreviewSurface; the masters are built by code instead).
- *Superseded 2026-09-27, kept for history:* "**v1 Blender representation = a catalog-driven Principled-BSDF proxy.** Each article is a `MatterLCD_<id>` node group generated by **one generic recipe→proxy mapper** (no per-article branches). Overlay/maskset sockets are **exposed but unwired in v1**, a documented limitation." The lead retired the 2026-07 "recognizable, not faithful" directive for creators' library (2026-09-26: *"the goal indeed is to get things actaully working"*); `tools/generators/matter_proxy.py` was retired then and removed 2026-12-22 (git history keeps it).
- **The Matter exporter** (**File → Export → IMRSV LCD USD**, `blender/addons/imrsv_lcd_export/`; historical name kept) emits two forms:
  - **lightweight** (default): bare `@Name.mtlx@` references, library-resolved, with no `.mtlx` or textures beside the asset;
  - **complete-portable** (explicit checkbox): each required `.mtlx` and texture materialised **once**, with portable relative references, so the package opens without the library installed.

  Both conform to [CreatorAssetProfile](../Contract/CreatorAssetProfile.md).
- **The exact Matter identity travels on `assetInfo:identifier`**, independent of Blender's display name, which removes the old `_001` suffix heuristic.
- **The library fills by a standing loop, not by phases** *(Phase11, closed 2026-10-14)*. The maintainer runs `/matter-batch` over the wish list (`library/wishlist.yaml`): each row is built, checked side by side in USDLiveView's renderer, Blender and Unreal by the parity rig, refined up to 3 rig runs, and committed as `draft` with a batch summary. The maintainer keeps or sends back each row; a keep sets the article's status (`approved` when all three tools moved alike, `candidate` otherwise), which the Asset-Browser library shows. At the close, 29 of the 35 built rows were kept (14 `approved`, 15 `candidate`) and 6 went back as redo rows.

> **Resolved (Phase02, 2026-09-23):** targets are **Blender 5.1+** (R6). The add-on declared 5.1.1; it enables and registers its exporter on the lead's Blender 5.1.0 (measured headless), so it now declares `(5, 1, 0)`.

## Future Layers *(planned)*

Part of the larger direction, but they should not drive the first usable chain:

- personal saved material variants
- community scoring or popularity signals
- contributor reputation and credits surfacing
- material submission tools
- curator/admin conversion tools
- promotion of community materials into releases
- **agentic material generation**: an agent-run generate → decompose → assemble → QC loop that proposes *candidate* articles for human judgement (lead, 2026-09-23; `docs/Planning/Research/260923_R_StandaloneSetup.md` Pass 8) *(Shipped, maintainer side, Phase11, 2026-10-14: the wish list and `/matter-batch`, judged in all three tools by the parity rig, kept or redone by the maintainer; see §Shipped. The contributor-facing half is still planned.)*
- optional Blender add-ons or assisted export tools

## Open Experience Questions

- What is the first curated release that goes to users (after the `0.1.0` pilot)?
- How visible should library versioning be to Creators?
- How should a consuming app explain that a material is missing, unsupported or from a newer release?
- When a shared composition needs a release the user does not have, what is the recovery path?
- Which contribution workflow is worth designing first, once the core chain works?

## Related Docs

- [`../_Architecture.md`](../_Architecture.md) — the system architecture and component map.
- [`../Ontology/Identity.md`](../Ontology/Identity.md) · [`../Contract/Manifest.md`](../Contract/Manifest.md) · [`../Authoring/AuthoringGoldenPath.md`](../Authoring/AuthoringGoldenPath.md).
- [`../Consumers.md`](../Consumers.md) — where each consumer's side of this experience is specified.

## History

- 2026-06 — the experience was first written inside the IMRSV platform, as IMRSV's official material library.
- 2026-07-17 — the Blender leg shipped: the Asset-Browser library, the proxy mapper, and both exporter forms.
- 2026-09-23 — brought home and re-framed as a community resource consumed by IMRSV and others (R1/R9).
- 2026-09-27 — creators' Blender library moved from the "recognizable, not faithful" proxy to the faithful Blender masters (Phase05 step 5.5, on the lead's 2026-09-26 ruling); the wear sliders now move the picture, and the parity rig measures the Blender look against USDLiveView's renderer.
- 2026-10-01 — dust shows in its own colour, which the Creator can change (Phase10), alike in Blender, USDLiveView's renderer and the library's Unreal masters (`unreal-runtime-v3`).
- 2026-10-14 — the library fills by a standing loop over a wish list, judged in all three tools (Phase11); the first 29 articles are kept.
