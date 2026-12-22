# Matter Library — Glossary

**Status:** Active. Created at bootstrap, not "when it settles" — the moment a second doc reuses a term, that term is load-bearing (`.ai/AI_WorkingAgreement.md` §Documentation Shapes Architecture). **Use the established term, or fix it here first.**

> **Shape.** Term + **one-line** definition + pointer — never the spec (`Methodology/AgenticEngineering_DocumentationMap.md` §Glossary entry shape). Detail lives with its owner; the moment an entry needs a paragraph, it is mis-homed.
>
> **Source of truth.** Where this file and an authoritative spec disagree, **the spec wins and this file is the bug.**
>
> **Heritage.** Most Matter terms were first defined in the IMRSV platform's glossary. They are carried here with **the same words** (a carried term is never renamed) and re-glossed to stand alone. Terms marked **(consumer-side)** belong to a consuming application such as IMRSV; they appear only where this repo's contract touches them. *The owning specs live under `docs/specs/` (brought home 2026-09-23, Phase01 step 1.3).*

---

## The library

| Term | Definition |
|---|---|
| **Matter Library** | A community, CC0 MaterialX material library of elemental "matter" materials (stone, metal, glass, …) plus the tooling to author, curate, version and publish it. Consumers such as Blender, IMRSV and USD viewers use its published releases. → `docs/specs/_Architecture.md` |
| **Matter** | Real-world physical material as the organising idea: the library catalogues *what things are made of*, not objects. → `docs/specs/Ontology/Taxonomy.md` |
| **Article** | One material in the library: a single `.mtlx` file plus the textures it references. → `docs/specs/Contract/MaterialXTemplate.md` |
| **Source collection** | The volatile, community-contributable tier: every article in `MatterLibrary/`, whatever its status. → `docs/specs/_Architecture.md` |
| **Versioned library** (curated library) | The controlled tier: the articles a library release pins, curated by maintainers. → `docs/specs/_Architecture.md` |
| **Contributor** | Anyone who submits a material or texture, dedicated under CC0. Credited, but retains no rights (lead, 2026-09-23). → `CONTRIBUTING.md` |
| **Maintainer** (curator) | Someone who promotes articles into a library release. → `docs/specs/Contract/Manifest.md` §Governance |
| **Pilot release** | A release that was built and approved to prove the machinery, not to ship to users. `matterlib-0.1.0` is one (lead, 2026-09-23: "not in production"). → `docs/specs/Distribution/ReleaseModel.md` |
| **Realm** *(planned)* | A possible level above Domain, e.g. Matter vs Buildings, for use if a non-matter compound library ever lands. → `docs/specs/Ontology/Taxonomy.md` |

## Identity and naming

| Term | Definition |
|---|---|
| **Domain** | The top level of Matter's taxonomy (natural · engineered · synthetic · environmental · utility · biological; `biological` added 2026-09-27). Character and HDRIs are groups with taxonomies of their own (**Group**). Carried in the folder path only, never in a filename. → `docs/specs/Ontology/Taxonomy.md` |
| **Class** | The second taxonomy level inside a Domain (stone, metal, glass, …; 20 defined, `ceramic` added 2026-09-23; added as the matter needs them). Folder-only. → `docs/specs/Ontology/Taxonomy.md` |
| **Group** | One of the three kinds of entry the library holds, each browsed by its own taxonomy: **Matter** (by Domain, then Class), **Character** (by species, then part) and **HDRIs** (by *when*, then *sky*). The lead's word is *concept*; the library's is *group*. A material's group is in its own file (`imrsv_metadata`; none means Matter), never worked out from its domain. Not the website's Dig *group* (one result and one count). *(2026-10-14, Phase15.)* → `docs/specs/Ontology/Taxonomy.md` §Character, `docs/specs/Contract/SiteFile.md` §Groups |
| **Character material** | A material made for a character's body (skin, eyes, hair, nails, teeth, mouth): the **Character** group, browsed by species, then part, under `materials/character/<species>/<part>/`, and shown in a human context, never on the rig's cubes. A generic biological material (a generic skin pattern) is Matter. *(2026-10-14, Phase15; the lead, RD-DS-1, RD-DS-4.)* → `docs/specs/Ontology/Taxonomy.md` §Character |
| **Matter filename grammar** (Material · Variant · Condition · Detail) | `Material_Variant_Condition_Detail_sNN_vNN.mtlx`; `Condition` defaults to `Clean`, `Detail` to `Base`. → `docs/specs/Ontology/Identity.md` |
| **Qualified Matter name** (Matter identity) | An article's filename stem. It *is* the material's identity: compositions carry the name and consumers resolve it. → `docs/specs/Ontology/Identity.md` |
| **Name budget** | A filename stem is ≤63 characters of `[A-Za-z0-9_]`, so the name survives Blender's USD export unchanged. → `docs/specs/Ontology/Identity.md` |
| **Scale tag** | The `s###` token for real-world scale in meters per UV tile (`s0001`…`s100`, `sUKN` for unknown). → `docs/specs/Ontology/Identity.md` |
| **Material version** (`vNN`) | One article's (or texture set's) own version, driven by the contributor. Never conflated with the library release version. → `docs/specs/Ontology/Identity.md` |
| **Two version axes** | Material `vNN` (per asset) vs library release semver (the whole set). They are separate, and a manifest pins which `vNN` each release includes. → `docs/specs/Ontology/Identity.md` |
| **Off-grammar article** | An article allowed outside the filename grammar because it is a system material (`IMRSV_MissingMaterial`). → `docs/specs/Contract/Manifest.md` |
| **MaterialX** / `mtlx` | The open ASWF shading standard and file format the library is authored in. Written `MaterialX` for people and `mtlx` in machine names; `Mtlx`/`Materialx` are banned. → `docs/NamingConventions.md` |

## Masters and the LCD contract

| Term | Definition |
|---|---|
| **Matter master** | The rendering class every article declares (Opaque, Masked, TranslucentThin, TranslucentThick, Subsurface, TwoLayer, Emissive, and since 2026-09-28 **Hair**: hair fibre on cards, softly covered by the mesh's cut-out and lit through, Phase08; and since 2026-12-11 **HairStrand**: hair drawn as real strands, Phase32). A renderer that partitions shader space (e.g. Unreal) implements one template per master. → `docs/specs/Ontology/MasterSet.md` |
| **Master set** | The versioned collection of masters. It defines what an article can *be*: a template instance, not arbitrary node soup. Its rules (what each master takes, requires and forbids, its Blender parts and the carriers an article of it must have) are data in `tools/converters/masters.py`. → `docs/specs/Ontology/MasterSet.md` |
| **Master token** | The master's name as data (`Opaque`, …, plus `system` for the missing-material fallback). The library pins the token; each consumer maps it to its own asset. → `docs/specs/Ontology/MasterSet.md` |
| **Class routing** | A Class's *typical* master (e.g. stone → Opaque). Since 2026-09-23 it is a default only: every article declares the master that fits its material (e.g. marble → Subsurface, lace → Masked), and consumers resolve from that declared token, never from the Class. *Drift (2026-09-23): IMRSV still routes by Class in code; R14 moves the per-article token into release data.* → `docs/specs/Ontology/MasterSet.md` |
| **`IMRSV_MissingMaterial`** | The library's system fallback material: the deliberate "broken material" look rendered when an identity cannot resolve. Its token is `system`. The historical name is kept. → `docs/specs/Ontology/MasterSet.md` |
| **LCD** (Least Common Denominator) | The shared **parameter vocabulary**: only parameters every target renderer can take are exposed, with one meaning and one range, so a Creator's settings travel between tools as a starting point that nods the same way. **Not a shared ceiling:** each master makes the article look as good as its engine can (lead, 2026-09-28: *"LCD is not about making everything look equally bad"*). → `docs/specs/_Architecture.md` §Design principles · `docs/specs/Contract/LCDSchema.md` |
| **LCD schema** | The two-tier parameter set, OpenPBR-named: the **author tier** plus the **Creator tier**. → `docs/specs/Contract/LCDSchema.md` |
| **Creator tier** | The 15 end-user-adjustable ports (stable per version; `overlay3_density` added 2026-09-25, `overlay1_color`…`overlay3_color` 2026-10-01, `transmission_color`, `emission_color` and `emission_luminance` 2026-10-05): `base_color_tint`, `uv_scale`, `uv_offset`, `uv_rotation`, `overlay1_density`, `overlay2_density`, `overlay3_density`, `maskset_blend`, `roughness_bias`, a deposit's colour `overlay1_color`, `overlay2_color`, `overlay3_color`, the colour seen through see-through matter, `transmission_color`, and a light's colour and brightness, `emission_color` and `emission_luminance`. → `docs/specs/Contract/LCDSchema.md` |
| **Author tier** | The parameters an author sets and a Creator does not, including each master's defining property (cutoff · IOR · absorption · subsurface · layer blend · emission). → `docs/specs/Contract/LCDSchema.md` |
| **Carriage lane** (A / B) | Where an author-tier value lives in the `.mtlx`: **A** on the shader node under its OpenPBR name (OpenPBR has an input for it); **B** as a named author-tier interface input on the nodegraph (OpenPBR has none — the Masked cutoff and the TwoLayer layer-2 set). → `docs/specs/Contract/LCDSchema.md` |
| **Cut-out map** (`cutout_map`) | A **mesh's** own transparency (a hair card's strands), supplied when a Masked article is bound: a value on the bound Material connected into the article, by the Carrier rule. It is **never part of the article** (D1), so one hair article dresses any card mesh. It is sampled on the mesh's primary UVs. With none supplied, the card is solid, never magenta. It is the first piece of what the character research calls a **fit**: body-bound data kept beside the substance, never inside it. Added Phase07, 2026-09-27. → `docs/specs/Contract/LCDSchema.md` §Cut-out map |
| **Base colour map** (`base_color_map`) | A **mesh's** own picture (a hairstyle's strands, an eye), supplied when an Opaque, Masked, Hair or Subsurface article is bound, the way a cut-out map is, and **multiplied** into the article's base colour before the tint: `base_color_const × base_color_map × base_color_tint`. It is the picture's normalised structure, so the article's colour and the tint set the colour. Never part of the article (D1); with none supplied, the article reads as its own colour. Added Phase09, 2026-09-30. → `docs/specs/Contract/LCDSchema.md` §Base colour map |
| **Approved human mesh** (mesh version) | The one human body every character is built from: today MakeHuman's hm08 on the Manny skeleton. A skin map is made per mesh version and fits every body shaped from it; a new mesh gets its own skin-map spec (lead, 2026-10-14). Its body is the part mesh `MakeHuman_Body_v01` (2026-10-15, Phase18). → `docs/Planning/Research/261014_R_SkinMaps.md` RD-SKM-1 |
| **Part mesh** | The mesh one Character part is painted on (a set of teeth, both eyeballs, the body's skin, the tongue), named `<Family>_<Mesh>_vNN` and listed with its parts in `tools/converters/groups.py` (`PART_MESHES`): `MakeHuman_Body_v01`, `MakeHuman_Eyes_v01`, `MakeHuman_Teeth_v01`, `MakeHuman_Tongue_v01`. A Character article painted for one declares it as `fits`. A contributor gets it as a **kit** (`tools/converters/fit/make_kits.py`; `kit__<id>.zip` on each dev snapshot): the mesh with its UVs, its layout and islands pictures, and a README. *(2026-10-15, Phase18.)* → `docs/specs/Ontology/Taxonomy.md` §Character, `CONTRIBUTING.md` §3.1 |
| **Mesh version** | A part mesh's `vNN`, which **is its UV layout**: a new layout is a new version; a new shape on the same layout is the same version (MakeHuman's six teeth shapes share one). Pinned by the layout's hash (`uv_sha256`). *(2026-10-15, Phase18, RD-P18-1.)* → `docs/specs/Ontology/Taxonomy.md` §Character |
| **Skin map** | A colour picture of a body's skin on the approved human mesh's UV layout, carried by the fitted skin article as its own `base_color_map` (RD-P18-9, RD-P21-1) and by its tone's lips; one per skin tone (RD-SKM-3), stored as a multiplier so the skin's average is its measured tone (RD-P21-3). **None ships since 2026-12-11**: the base mesh is moving to a new body, and the six drawn for `MakeHuman_Body_v01` (Phase21, 2026-10-20) were removed. ~~a fit-set picture supplied when the skin article is bound~~ *(superseded by RD-P18-9, F-P21-5)* → `docs/specs/Authoring/SkinMaps.md` · `docs/Planning/Phases/Complete/Phase21_SkinMaps.md` |
| **Shine map** | A picture of the skin's **surface**, not its colour, on the approved human mesh's UV layout: roughness (oilier and drier areas), relief (a normal map of furrows, pores and lines), cavity (the shine lost in creases) and scatter (where light passes through thin parts). Linear data, each through its own author-tier input (`roughness_map`, `normal_map`, `cavity_map`, `scatter_map`) on Subsurface; its neutral value draws the skin as it was without it. **One set serves every tone** (RD-P22-2), made in 3D by `gen_skin_shine.py`. *(2026-10-27, Phase22.)* → `docs/specs/Authoring/SkinMaps.md` §Shine maps · `docs/specs/Contract/LCDSchema.md` §Shine maps |
| **Skin structure** | **One person's skin, apart from its tone**: a seed plus a few named maker parameters (sun exposure, mottling, flecks, flush) from which the pigment maps are computed once, so the same person exists at every tone. Named on the Material token (`Skin`, `Skin2`, `Skin3`), with the tone as the Variant, so a tone change keeps the person and lips and nails still pair by tone. *(2026-10-27, Phase23, RD-P23-4; `Skin2` and `Skin3` removed 2026-12-11.)* → `docs/specs/Authoring/SkinMaps.md` §Several skins per tone |
| **Skin subject** | **One person's complete skin set, at one measured tone**: colour and its own shine maps (8K on hm08's layout), the lips worn on the skin, and a nail, made by the maker from a row of numbers (tone, fit, placed face colour, shine levels) measured on a research reference that never ships. Named by a Variant for its tone (`Tone34`), never a person. Unlike a **skin structure**, it is not offered at every tone. *(2026-11-01, Phase24, RD-P24-1 … 8; `Tone34` removed 2026-12-11, its nail kept.)* → `docs/specs/Authoring/SkinMaps.md` §One subject's set at 8K |
| **Pigment map** | A melanin or a blood amount per texel, placed on the body in 3D, that a skin model turns into the skin map's colour. **Internal to the maker:** what ships is the baked colour (RD-SKM-3). *(2026-10-27, Phase23, RD-P23-2.)* → `docs/specs/Authoring/SkinMaps.md` §Pigment, not paint |
| **Makeup layer** | A character's makeup and the marks a Creator adds, **merged into one layer**: two pictures on the mesh's own layout, colour + coverage (`makeup_color_map`) and a target roughness + coverage (`makeup_finish_map`), plus `makeup_amount`, on the Subsurface master. Supplied when the skin is bound, never inside the article; no picture = coverage 0 = the bare skin. *(2026-11-02, Phase26.)* → `docs/specs/Contract/LCDSchema.md` §Makeup layer |
| **Piece** (makeup piece) | One bit of makeup or one mark a Creator adds (a lip colour, a gloss, an eyeshadow, a tattoo): a library entry, `Makeup_<Kind>_<Variant>_vNN`, with a record and one picture, that carries colour, finish or both. A list of pieces is a **composition**; the **reference merge** (`merge_makeup.py`) turns it into the makeup layer. A skin's own freckles and moles are the skin's, never pieces. *(2026-11-02, Phase26.)* → `docs/specs/Authoring/MakeupPieces.md` |
| **Fitted piece** | A piece that is a coverage shape on one mesh's atlas (a greyscale picture at the mesh's map size), made in 3D on the body and baked per layout: a lip colour, a gloss, an eyeshadow. *(Phase26.)* → `docs/specs/Authoring/MakeupPieces.md` |
| **Placed piece** | A piece that is a square **stamp** (RGBA: a colour multiplier and coverage) with a size in metres, laid anywhere on the body by a point, a size and a turn: a tattoo, a mark. *(Phase26.)* → `docs/specs/Authoring/MakeupPieces.md` §The merge |
| **Fit set** | The pictures a mesh family's own UV layout carries (cut-outs, base colour maps), **held by the library** and supplied when an article is bound, never inside it: `MatterLibrary/textures/fit/<family>/` (MakeHuman first), written by `tools/converters/fit/`, scale tag `sUKN`. The library prepares them so consumers only consume (MAP-RD1). Added Phase09, 2026-09-30. **For the Character group, a picture a contributor paints for a part mesh is not fit set but an article's own** (`base_color_map`'s value, with `fits`; the lead, RD-P18-9, 2026-10-15); the fit set keeps the hairstyles' and the nine eyes' pictures, still supplied at binding. → `docs/specs/Contract/LCDSchema.md` §Base colour map |
| **Render-role texture** | A fixed per-article texture node, `overlay1_tex` / `overlay2_tex` / `overlay3_tex` / `maskset_tex`, loaded **linear** (`lin_rec709`). It is not Creator-adjustable. → `docs/specs/Contract/LCDSchema.md` |
| **Overlay** | A tiling surface effect (dust, scratches) packed as a *data* texture (normal XY · roughness bias · mask density), never an albedo bitmap. → `docs/specs/Ontology/MasterSet.md` |
| **Maskset** | A packed multi-mask data texture (up to 4 masks) driving blends such as paint or rust. → `docs/specs/Ontology/MasterSet.md` |
| **Modulator rule** | Overlays and masksets *modulate* the base material; their packed channels are never mixed over base colour. A **deposit** is the one overlay that covers, in a declared colour (2026-10-01). → `docs/specs/Ontology/MasterSet.md` |
| **Deposit** | An overlay that lies ON the surface (dust today; later dirt, soot, pollen) and so covers it where it lies, in its own colour, the Creator's `overlayN_color`: the base colour goes to that colour, and metal, light through, scattering, coat and fuzz go to none. Damage and gloss overlays (scratches, scuffs, edge wear, fingerprints) are not deposits. → `docs/specs/Ontology/MasterSet.md` §Overlay semantic |
| **TwoLayer blend** | The master whose single OpenPBR surface blends two layers per channel by the maskset (e.g. rust on steel). → `docs/specs/Ontology/MasterSet.md` |
| **`object_fade`** | How far a whole object (a Character, Prop or Set) has faded **out**, written by a consumer on the object (Unreal: Custom Primitive Data slot 0), never by an article: 0 = fully there (also an unset slot), 1 = gone, negative = the copy fading in. Every master **dissolves** by it: in every frame each pixel is kept or dropped whole against a blue-noise screen threshold, which moves frame to frame only on a view that averages over time (TSR), where it reads as an even fade. (Phase29; 4 × 4 until 29.3.) → `docs/specs/Ontology/MasterSet.md` §Object fade |
| **Masked instance** (`MI_Matter_<Token>_Fading`) | A solid master (Opaque, TwoLayer, Emissive, Subsurface) with its blend mode overridden to masked and its clip to 0.5, and nothing else: what a consumer draws a part with while its object is part-present, and swaps back from at full presence. (Phase29.) → `docs/specs/Ontology/MasterSet.md` §Object fade |
| **Opacity floor** | `MIN_TRANSMISSIVE_OPACITY = 0.05`: the translucent masters never drop below it, so an article can state honest physics (`transmission = 1.0`) and still present a surface. The fix lives in the master, never in the article. → `docs/specs/Ontology/MasterSet.md` |
| **`imrsv_metadata`** | The optional nodedef in each `.mtlx` carrying hints (master, scale tag, meters-per-tile, domain, class). The historical name is kept. → `docs/specs/Contract/MaterialXTemplate.md` |
| **Parity** | Whether one article's **parameters move every tool the same way** (the rig's "Moved" column): the nod a Creator's settings carry between MaterialX/USD, Blender and Unreal. **Not pixel sameness:** each tool renders the article as well as it can, and a picture-to-picture ΔE is a diagnostic for real bugs, not a bar (lead, 2026-09-28; `_Architecture.md` §Design principles). *(Superseded 2026-09-28: "how closely renders match … target ΔE < 2 where the master allows".)* Measured by the parity rig, `tools/parity/rig.py` (since 2026-09-27). The rig's **character job** (`rig.py --character`, Phase07) renders MakeHuman's CC0 body split into one part per substance, with one article bound per part. → `docs/specs/Tooling/CompressedDistribution.md` · `tools/parity/JOB_FORMAT.md` |

## Releases and distribution

| Term | Definition |
|---|---|
| **Manifest** (library lockfile) | The authored YAML (`matterlib-X.Y.Z.lock.yaml`) pinning each article's and texture's version and status. It is the authored source of truth for a release. → `docs/specs/Contract/Manifest.md` |
| **Status lifecycle** | draft → candidate → approved → deprecated → retired, per material/texture version. → `docs/specs/Contract/Manifest.md` **Before a release** (since Phase07, 2026-09-27) an article's status lives in its **recipe** (`status`; missing = `draft`) and **never in the `.mtlx`**, so promoting an article never changes its frozen file. **candidate** = passed USDLiveView's renderer and Blender in the parity rig; **approved** = Unreal agrees too. It reaches people through the dev install (`serve_to_stage.py`) and as a Blender asset tag. |
| **Immutability after promotion** | Once `material@vNN` ships in a release, that file is frozen; a change is always a new `vNN+1`. → `docs/specs/Contract/Manifest.md` |
| **Carry-forward** | The next release's manifest keeps the same pins for unchanged articles: no copying, no churn. → `docs/specs/Contract/Manifest.md` |
| **Library release** | A curated, semver-versioned set of articles pinned by a manifest (`matterlib-X.Y.Z`). → `docs/specs/Distribution/ReleaseModel.md` |
| **Runtime catalog** | The machine-readable JSON (`matterlib-X.Y.Z.catalog.json`) projected from the manifest and shipped with every release. It is versioned by its own `schema_version`. → `docs/specs/Contract/RuntimeCatalog.md` |
| **Projector** / projection | The tool (`tools/converters/project_runtime_catalog.py`) that validates the manifest and deterministically projects it to the runtime catalog. → `docs/specs/Contract/RuntimeCatalog.md` |
| **`creator_selectable`** | A catalog flag: whether an article is offered to end users in pickers (the missing-material fallback is not). → `docs/specs/Contract/RuntimeCatalog.md` |
| **Site file** | `matterlib-<release>.site.json`: everything the library's website shows about each article (its plain name, controls with ranges, sources, licence, the parity verdict per control, its pictures and its download), published beside a release or a **dev snapshot**. The presentation layer; the **runtime catalog** stays the engines' lean file. An absent field means *not known yet*, never a default. → `docs/specs/Contract/SiteFile.md` |
| **Dev snapshot** | A GitHub pre-release (`matterlib-X.Y.Z-dev.N`) of the working tree, with its **site file**, rig pictures, a zip per article and `SHA256SUMS`, for the website's staging before the first real release. Not a release. → `docs/NamingConventions.md` |
| **HDRI** | A library entry of a second kind, beside materials: one high-dynamic-range picture of a whole surrounding (2:1 latitude-longitude, Radiance `.hdr`, 4096 × 2048) that lights a scene and is seen behind it. A scene's USD `DomeLight` names it by its bare file name, `<Name>_<Variant>_vNN.hdr`. The platform's app calls one a *Sky*; the library's word is HDRI. → `docs/specs/Ontology/Identity.md` §HDRI names |
| **Thumbnail** | A published showcase picture of an article: rendered at its best on a subject that suits it, labelled with its renderer, never stored in git. *Shipped (Phase17):* Cycles, `tools/thumbnails/make_thumbnails.py`, with 1024 px PNG masters in `library/thumbnails/` (git-ignored), published as baseline JPEG, and served at 512 px in the dev install. Not a **preview** (the review render, `tools/preview_generators/`) and not a rig picture (a diagnostic). An **HDRI**'s thumbnail is different: it is made from the HDRI itself, tone-mapped (Phase14, `tools/releases/hdris.py`). → `docs/Planning/Phases/Complete/Phase17_Thumbnails.md` |
| **Site file** *(planned; name not chosen)* | The file the library publishes beside each release for its website: what a person sees about each article. The runtime catalog stays the engines' file. → `docs/Planning/Research/261014_R_TheLibrarysSite.md` RD-WS-4 |
| **Library service** *(planned)* | The permanent server the library's work runs on (the rig, the build loop, thumbnails, the console), with its code in this repo, run by IMRSV. → `docs/Planning/Phases/Future/PhaseTBD_LibraryService.md` |
| **Scale grid** | A diagnostic article per scale tag (`Diagnostic_ScaleGrid_Clean_Base_<tag>_v01`, `s0001` – `s100`, plus the `sUKN` hatch), in `utility/virtual`, shipped in releases. A neutral grey background in every grid; only the lines carry colour, and a line's colour is its length in every grid (four levels: the tile's edge, then each tenth below it). Swap a scene's materials for them (the [scale view](specs/Contract/LCDSchema.md#scale-view-the-swap-rule-a-scale-grid-tests)) and a wrong UV scale is obvious: grid lines that do not match their neighbours' (RD-SP-1 – 4, RD-P19-3). A grid dragged on by hand draws one tile per UV unit, so the mesh's UVs set its size (RD-P19-4). UVs in metres, so that any material maps to its real size, is *UVs in Metres* (planned). → `docs/Planning/Phases/Complete/Phase19_ScaleGrids.md` |
| **HDRI** *(planned, as a library entry)* | A scene's lighting picture, chosen from the library by name like an article; the library is the only place it comes from. → Phase14 in `docs/Planning/Roadmap.md` |
| **Staging** (staging tree) | The built release payload, with PNG + compressed textures, under `library/staging/`. It is rebuildable and never committed. → `docs/specs/Distribution/ReleaseModel.md` |
| **Freeze** (freeze record, hash-lock) | `*.freeze.json`: the hashes of the manifest, catalog, `.mtlx` files and textures, combined into one `payload_digest`. → `docs/specs/Distribution/ReleaseModel.md` |
| **Release approval** | `*.approval.json`: the external record that promotes a frozen release to activation-eligible. It never edits the manifest. → `docs/specs/Distribution/ReleaseModel.md` |
| **Release activation** | Choosing which approved release an install serves, by writing the **active-release selector** (`active-release.json`); distinct from approval. → `docs/specs/Distribution/ReleaseModel.md` |
| **Install root** | The versioned folder layout a consumer installs a release into (`releases/matterlib-X.Y.Z/` + the selector). → `docs/specs/Distribution/ReleaseModel.md` |
| **Rollback / pilot recovery** | Re-pointing the selector at a prior approved release (**rollback**), or, audited break-glass only, at an installed but unapproved pilot (**pilot recovery**). → `docs/specs/Distribution/ReleaseModel.md` |
| **Release bundle** *(planned)* | The one self-contained, hash-locked, published artifact per release that every consumer installs instead of reading this repo (lead ruling R14, 2026-09-23). → `docs/Planning/Research/260923_R_StandaloneSetup.md` Pass 9 |
| **Master contract** *(planned)* | The master set, parameter names, texture roles and per-article master token, published **as data** in the release (R14). → `docs/Planning/Research/260923_R_StandaloneSetup.md` Pass 9 |
| **Release pin** (`imrsv:matterlibRelease`) | The key a USD composition uses to record which library release it was built against. The historical IMRSV-branded name is kept. → `docs/specs/Contract/CreatorAssetProfile.md` |

## Authoring and provenance

| Term | Definition |
|---|---|
| **Recipe** | The per-article JSON (`tools/converters/recipes/`) an article is generated from. Articles are generated, not hand-edited. Its fields (types, ranges, defaults) and the gates G1–G9 it must pass are `tools/converters/recipe.py`'s; `recipe.load` reads one. → `docs/specs/Tooling/AuthoringHarness.md` |
| **Assembler** | The deterministic MaterialX-SDK script (`tools/converters/assemble_mtlx.py`) that writes an article from its recipe and textures. → `docs/specs/Tooling/AuthoringHarness.md` |
| **Authoring Golden Path** | The reference pipeline for *making* materials: generate a tileable albedo → decompose to PBR maps → assemble the `.mtlx` (+ QC). Distinct from the Creator Golden Path. → `docs/specs/Authoring/AuthoringGoldenPath.md` |
| **De-light / tileability** | The two QC checks on generated textures: baked-in lighting removed, and seamless at 2×2 / 3×3 tiling. → `docs/specs/Authoring/AuthoringGoldenPath.md` |
| **Provenance** | The recorded origin and licence of every shipped texture, with `evidence: {url, sha256}` for third-party sources. → `docs/specs/Contract/Manifest.md` |
| **Shipped-pixel rule** | No pixel ships in a release unless its provenance is recorded and it is CC0-dedicable (lead ruling R13). → `docs/specs/Authoring/AuthoringGoldenPath.md` |
| **CC0-dedicable** | An input that can be released under CC0-1.0 with no rights retained, e.g. ambientCG or in-house procedural textures. → `LICENSE-CONTENT.md` |
| **Wish list** | Every material the library wants, one row each, with where it stands (`queued` · `built` · `stuck` · `kept` · `redo`): `library/wishlist.yaml`. A row is `build` (make it) or `rejudge` (an article already on disk: rig and review only). It says `kept`, never "approved"; a keep writes the article's *Status lifecycle* word. → `docs/ToolingConventions.md` |
| **Batch** | One run of the material-making loop (`/matter-batch`) over the next few wish-list rows: each built, rigged in all three tools, refined up to 3 rig runs, and committed as `draft`, with one summary in `library/batches/` that the maintainer reviews to keep or redo each row. **A standing process, never a phase** (Phase11, RD-MP-13). → `docs/ToolingConventions.md` |

## Creator assets and Blender

| Term | Definition |
|---|---|
| **Creator** | An end user who applies Matter materials to their own work, in Blender, IMRSV Studio or elsewhere. |
| **Creator Golden Path** | The end-user *consumption* flow: assign in Blender → export → use downstream. Here, the Blender leg belongs to this repo and downstream steps belong to each consumer. → `docs/specs/Experience/Experience_MatterLibrary.md` |
| **Open Matter Creator asset** | A USD asset, exported from Blender, that binds Matter materials by name in one of two forms: **lightweight** (references a library `.mtlx`) or **complete-portable** (carries its own copy). → `docs/specs/Contract/CreatorAssetProfile.md` |
| **Blender Asset-Browser library** | The generated `blender/asset_library/MatterLibrary.blend`, which offers each `creator_selectable` article as a proxy. → `docs/specs/Experience/Experience_MatterLibrary.md` |
| **`MatterLCD_<id>` proxy** | The Principled-BSDF node group standing in for an article inside Blender, generated from its recipe. → `docs/specs/Experience/Experience_MatterLibrary.md` |
| **IMRSV LCD USD exporter** | The Blender add-on (`blender/addons/imrsv_lcd_export/`) that writes Open Matter Creator assets. The historical name is kept. → `docs/specs/Contract/CreatorAssetProfile.md` |
| **Golden** | A committed reference output a conformance check compares against (`tools/conformance/golden/`). → `docs/specs/Contract/CreatorAssetProfile.md` |

## Validation and compression

| Term | Definition |
|---|---|
| **Structural gate** | `tools/validators/run_all.py`: the lanes every article, manifest and release must pass. → `docs/specs/Tooling/AuthoringHarness.md` |
| **Determinism gate** | The check that the same inputs always produce byte-identical outputs (articles, catalogs, compressed textures). → `docs/specs/Tooling/AuthoringHarness.md` |
| **BCn** / compressed role | GPU block-compressed textures (BC7 / BC5 / BC4) chosen by a texture's role (colour, normal, single-channel). → `docs/specs/Tooling/CompressedDistribution.md` |
| **Codec A/B** | The ΔE2000 comparison of each PNG against its compressed twin, gating that compression stays visually faithful. → `docs/specs/Tooling/CompressedDistribution.md` |
| **OCIO parity config** | The colour-management config used so every parity render is judged under the same view transform. *Reevaluate (2026-10-14): nothing calls its builder, and the parity rig compares with no tone curve (`tools/parity/JOB_FORMAT.md`); whether to retire it is open (`docs/Planning/Research/261013_R_PlatformTrackedItemsAsks.md` TI-F5).* → `docs/specs/Tooling/CompressedDistribution.md` |
| **Parity rig** (the rig) | `tools/parity/rig.py`: renders one article side by side in USDLiveView's renderer (Storm), Blender (Cycles) and Unreal at its real tile size, with a 10 cm ruler, into one sheet; `--sweep` moves each Creator slider and scores whether every tool moved alike. Not a **preview** (Storm only, not to scale). → `docs/ToolingConventions.md` |
| **Moved verdict** (keep by verdict) | The rig's per-slider judgement, read from its scorecard by `wishlist.py verdict`: did every tool move alike. A row whose sliders all did can be **kept by verdict**, without a sitting; the rest go to the lead's eye (Phase11 close, RD-MP-13). → `docs/ToolingConventions.md` |
| **USD validation toolchain** | The pinned OpenUSD + MaterialX build (`tools/usd-toolchain/`) used to preview and check articles the way a USD consumer sees them. → `docs/specs/Tooling/USDValidationToolchain.md` |

## Consumer-side terms (IMRSV)

*Kept only because this repo's contract touches them; each consumer owns the definition in its own docs.*

| Term | Definition |
|---|---|
| **`M_MasterMaterial_<Token>`** (consumer-side) | IMRSV's cooked Unreal asset implementing a master token (e.g. `Opaque` → `M_MasterMaterial_Opaque`). Token ≠ asset: the library pins the token, the consumer owns the asset. |
| **Name-keyed master resolution** (consumer-side) | How a consumer maps an article to its master at render time: from the article's own declared master token, never from its class (`docs/specs/Ontology/MasterSet.md` §Master resolution, 2026-09-23). *Drift (2026-09-23): IMRSV does this with a compiled class table today; under R14 it reads the master token from release data instead.* |
| **MID** (consumer-side) | Unreal's runtime material instance, created per use from a master and set from the article's values. |
| **Material `category`** (consumer-side) | IMRSV's picker filter key; it is the article's Class. |
| **ReleaseConflict** (consumer-side) | IMRSV's fail-loud state when a composition's release pin doesn't match the active release. |
| **Rewrite-on-import** / **Matter search path** (consumer-side) | How IMRSV's Stage recognises a Matter name in an imported asset and resolves the bare `@Name.mtlx@` reference through a search path over a release's `materials/<domain>/<class>/` folders. |

## Method terms

*⚠ **These are OWNED by `Methodology/AgenticEngineering_Workflow.md` — the rows below are a one-line gloss plus a pointer, never a second copy of the definition.** They are seeded on day one because, unlike anything stack-shaped, **this vocabulary is fully understood at adoption** and you are about to meet it in every command doc. **Where a row and the owning section disagree, the owning section wins and this row is the bug.***

| Term | Definition |
|---|---|
| **Phase** | Complex interconnected functionality; the top-level unit of work. → `Workflow.md` §Phase / Step / Task Terminology |
| **Step** | A **vertical**, testable chunk inside a phase — something a person can USE, never a layer with no user path. Numbered `Phase.Step` (`12.3`). → *same* |
| **Task** | An atomic, validatable check inside a step (`12.3.5`). **Available when a step needs decomposing; not a level every step populates.** → *same* |
| **Side Quest** | Unplanned work surfaced mid-phase and needed *now*; completed inline, inherits the phase's anchor. → *same* |
| **Quick Fix** | Shallow, self-contained, finishable in one context; the commit is the record. → `Workflow.md` §Units of work |
| **Issue** | Deferred standalone work, tracked; promotes to a Phase when it needs an anchor of its own. → *same* |
| **Brief** | Discovery's deliverable — Outcome · first human test · in/not-now · reuse check · lane · step list · build map. → `.ai/commands/discovery.md` |
| **First human test** | The exact click path, written before any code, that `/execute` hands the lead. → *same* |

## Project-local method terms

*Only project-specific usages appear here — a status word this project adds, a tier it names differently.*

| Term | Definition |
|---|---|
| **RESEARCH** | Roadmap status: the thinking lives in a research doc — no phase doc yet; the entry's pointers are the raw material. |
| **SEEDED** | Roadmap status: a phase doc exists. That doc is what discovery → plan → execute run against. |
| **ACTIVE** | Roadmap status: being worked. Its doc's folder follows numbering, not status: it leaves `Phases/Future/` for `Phases/` when the lead numbers it. |
| **COMPLETE** | Roadmap status: closed; the phase doc moves to `Phases/Complete/`. |
| **TBD** | Roadmap status: a phase the lead has not numbered. It may hold a perfectly settled position — order is position in the list, never an ordinal. |
| **Probe** *(a.k.a. spike)* | A local, disposable feasibility test answering what documentation cannot settle. → `.ai/commands/research.md` §Disposable probes. |
| **Candidate** vs **selection** | A candidate has been assessed or probe-verified; a selection has been decided by the lead. A passed probe yields a candidate, never a selection. *(Not the same as the article status `candidate`, which is a material that passed USDLiveView's renderer and Blender in the parity rig: see Status lifecycle.)* |
| **`(planned)` · `Todo` · `Drift` · `Reevaluate`** | The dated markers this project uses instead of deleting a specified capability that isn't built or has diverged. → `.ai/AI_WorkingAgreement.md` §Project practices |
| **Pre-standalone** | Work done in this repo by IMRSV platform phases (2026-06 → 2026-07), before it had its own phase line. Archived in `docs/Planning/Phases/Complete/PreStandalone/`. |

---

## Retired identifiers

*When a term is replaced, record it here rather than deleting it — two names for one thing at the same layer is a bug, and a reader hitting the old word needs to land somewhere.*

| Retired name | Use instead | Why |
|---|---|---|
| `standard_surface` (as the article shader) | `open_pbr_surface` (OpenPBR, MaterialX 1.39) | The library moved OpenPBR-only before adoption. |
| "5 masters" | the 7-master set | TranslucentThick and Subsurface were added and TwoLayer kept, before adoption. |
| `.ai/context.md` · `.ai/conventions.md` · `.ai/plan/build_plan.md` | `.ai/AI_Orientation.md` · `.ai/AI_WorkingAgreement.md` · `docs/Planning/Roadmap.md` | Method adoption, 2026-09-23. |
| `bridges/unreal/`, `bridges/blender/` | `blender/` (built); the Unreal side per R14 | The Blender bridge was built at `blender/`; no `bridges/` folder exists. |
| "official library … for IMRSV" | "a community resource that IMRSV consumes" | Lead rulings R1/R9, 2026-09-23. |
