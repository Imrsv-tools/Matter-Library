# Matter Library — Roadmap

Lightweight phase guide. Three sections: **`## Active`** (live work) → **`## Future`** (sequenced seeds + the backlog) → **`## Complete`** (closed phases, newest at the bottom).

> **Entry format — keep it scannable.** Each entry is just: the **heading** (name + status), a one-line **`Outcome`**, and **doc pointer(s)**. The **`Outcome` is what the USER can DO when the phase is done** — the *point* of the work, in plain non-technical language (no code symbols, no implementation detail, never tech-for-tech's-sake). **Always challenge it — "is there a user-facing result?"**: default to the user-facing outcome; a pure-infra / refactor phase MAY instead state a system-capability outcome, but the challenge is never skipped. If an `Outcome` already exists, don't rewrite it unless asked. The doc pointer is the phase doc if it exists, else the known relevant docs. **ALL technical content — scope, rename maps, root-cause, hazards — lives in the phase doc, never here.** This index exists so anyone can skim the phases in seconds.
>
> **Status vocabulary:** `RESEARCH` (no phase doc yet — the pointers are the raw material) → `SEEDED` (phase doc written) → `ACTIVE` (being worked; `ACTIVE (parked on <ref>)` while it waits on another repo) → `COMPLETE`. A `TBD` entry is simply one the lead has not numbered — it may hold a perfectly settled position, since **order is position in the list, never an ordinal**. Numbering is the lead's call: sometimes one as work starts, sometimes a whole span when committing to a Wave (Workflow §Phase Numbering). **An entry an agent adds goes LAST in `## Future`, with one italic line saying what added it** — a place in the list is an order, and the order is the lead's; **where the lead names its place, it goes there**, and the italic line says so. **A numbered entry goes ahead of every unnumbered one, in number order. Told to number without being told which number goes where, take the next unused numbers in the order the work proposing them recommends, and say which went where** — that carries out the lead's numbering; it is not an agent assigning one (Workflow §Phase Numbering).

> **Re-thought 2026-09-23 (Phase01 step 1.5)** around the library and the tools that make it usable, grow it and generate it (lead rulings R5/R11, `docs/Planning/Research/260923_R_StandaloneSetup.md`). The first phases make the library stand alone, be versioned and published, and be consumed by IMRSV. The pre-standalone plan is archived at `docs/Planning/Phases/Complete/PreStandalone/build_plan.md`; every planned idea in it is carried below or in the Parking lot.

==================================================================================
## Active

*No active phase.*

*Material-making runs as a standing process outside the phase line: `/matter-batch` over the wish list.*
*(**Held 2026-10-14 until Phase15 – 19 are done** — done 2026-10-15, when Phase19 closed — Phase15 – 18 since RD-DS-8 took The Library Service out of the line; the lead: "get the entire chain established recategorized, documented and working correctly before we add more materials", RD-DS-7.)*

==================================================================================
## Future

> **Re-sequenced 2026-09-26 (lead):** the test rig comes before building materials at volume. Phase05 runs on this machine and is pushed; Phase06 runs on the UE machine; work returns here for Phase07 on. Why: `docs/Planning/Research/260926_R_BigPicture_NimbleSetup.md`.
>
> **Re-sequenced 2026-09-27 (lead):** Character Materials becomes **Phase07** and runs here straight after Phase05, **at the same time as Phase06** on the UE machine. Its materials ship as candidates (uncalibrated) until the Unreal column exists: *"I would rather have everything in and 'uncalibrated' yet then a bunch of magenta."* Library Coverage becomes Phase08. Why: `docs/Planning/Research/260927_R_CharacterMaterials_MPFB2.md` (CM4).
>
> **Re-sequenced 2026-09-28 (lead):** Character Appearance for Studio becomes **Phase08** and runs next on this machine. Library Coverage is **un-numbered**: *"we have many other little things to get in here befoer we build out the full library."* Before 2026-09-28, "Phase08" means Library Coverage. Why: `docs/Planning/Research/260928_R_PlatformAppearanceAsks.md`.

> **Re-sequenced 2026-10-01 (lead):** Library Coverage was numbered **Phase10**, and its discovery Pass 1 proposed colour on wear layers as a phase of its own. The lead: *"If 2 then we need to do that phase now instead."* **Coloured Wear Layers is Phase10**, and Library Coverage is un-numbered again, paused after Pass 1. The same day: *"The fixed times was ONE session... remove taht thought"*: the build loop has no schedule. Why: `docs/Planning/Phases/Complete/Phase11_LibraryCoverage.md` (F-LC-7, F-LC-8; numbered Phase11 on 2026-10-02).

> **Re-sequenced 2026-10-14 (lead):** the order below, top to bottom, is cut from `docs/Planning/Research/261014_R_RoadmapOrder.md` (the lead: *"yep! Good... quickix and push"*). Library work that runs now comes first, then the library service and what runs on it, then the first real release and its consumers; after them the platform's consumer outcomes, the held entries and the withdrawn one. **Nothing is numbered:** numbers are the lead's to assign. *(The same day the lead numbered the head entry, Materials Described, as **Phase13**; it moved to `## Active`. Then HDRIs in the Library, the next entry, as **Phase14** ("/discovery P14"); it moved to `## Active` too. Then Scale Grids, the next entry, as **Phase15** ("/discovery P15"); it moved to `## Active` as well. That evening the lead put three new phases ahead of it, *"Lets make these the next phases (Before the scaled grid)"*: **Phase15 – 17** are *Matter, Character and HDRI*, *Every Entry Says What It Is* and *Character Materials, Their Own Library*, and Scale Grids is **Phase18**. Before then, *Phase15* means Scale Grids; why: `docs/Planning/Research/261014_R_DownstreamPicture.md` RD-DS-6. Later the same evening the lead pulled The Library Service and Thumbnails ahead of Scale Grids too, *"Actually lets pull the library service and thumbnails before Scale grids as well so we can get the entire chain establsihed recategorized, documented and working correctly before we add more materials"*, and put Character after Thumbnails: **Phase17** The Library Service, **Phase18** Thumbnails, **Phase19** Character Materials, **Phase20** Scale Grids (RD-DS-7). In that evening's commits *Phase17* first meant Character Materials and *Phase18* Scale Grids. **Later still**, Hetzner had no GPU server, and the lead: *"We have to rethink and stay local for now"* (RD-MP-14), then *"Make this phase TBD, move the others forward, Thumbnails become Phase 17, skin detail stay parked TBD"* (RD-DS-8). The Library Service is TBD again, at the head of this list, the place it held in the lead's cut. **Phase17** is Thumbnails, **Phase18** Character Materials and **Phase19** Scale Grids. Before RD-DS-8, *Phase17* means The Library Service, *Phase18* Thumbnails, *Phase19* Character Materials and *Phase20* Scale Grids. **The Library Service keeps the `Q-P17-1…7` and `F-P17-1…7` ids it minted** (frozen once committed); Thumbnails' own `P17` ids start at 8.)*

> **Re-sequenced 2026-10-15 (lead):** Skin Maps runs after Phase19 Scale Grids (*"Scale grids have started, Skin maps then as you list"*, RD-SV-1). *The Library Service* is re-scoped to a server without a GPU, on the platform's web server, with the laptop pulling the rig work (RD-SV-2). Entries the dev snapshots already deliver are marked complete or folded, and kept. Why: `docs/Planning/Research/261015_R_ServerWithoutTheGpu.md`.

> **Re-sequenced 2026-10-27 (lead):** the character materials go to the head of `## Future` (*"I suspect next?"*, then *"Ok."*), and run *Skin Maps Beyond Colour* → *Synthetic Skin Sets* → *Eyes in the Shader* → *Skin Layers* → *Hair Colour by Region*, and the *Character Materials Guide* last, after the pipeline has been used (RD-CMT-3, `docs/Planning/Research/261027_R_CharacterMaterials.md`).

> **Re-sequenced 2026-11-09 (lead):** Phase29 runs next, and the skin work is paused, Phase28 included: *"We are paused on all the skin work right now... this will be the next phase we do"* (RD-POA-1, `docs/Planning/Research/261105_R_PlatformObjectOpacityAsks.md`).

> **Numbered 2026-12-15** — the lead, *“yes and number”* ([RD-MUI-1](Research/261215_R_MaterialsInUse.md#resolved)). The earlier order is at `1920405`. Phase28 stays paused and Phase31 stays withdrawn.

### Phase28 — AI Hands and Feet — SEEDED, paused 2026-11-09 *(`Reevaluate (2026-12-11)`: it paints the old body's map, and the old skins are removed, `261211_R_SkinAndHairOnTheNewBody.md`; 2026-11-02, on the lead's "add the hands, feet, palms and soles plan to a phase 28 doc and we will do it right after")*
**Outcome:** the character's hands and feet, palms and soles included, wear the same image-model person's skin as the body, so the whole skin map reads as one complete person from every side.
- `docs/Planning/Phases/Phase28_AiHandsAndFeet.md`

### Phase31 — The Rig on Windows — WITHDRAWN as a phase 2026-11-12 *(numbered the same day by the lead's `/discovery 31`, and withdrawn after its Brief: *"i feel a phase for this is overkill, also it only concerns this machine"*; the work goes as a `/quick-fix`, the doc its input; kept so its intent survives)*

**Outcome:** on the lead's Windows machine, the rig shows a material in Storm, Blender and Unreal side by side, and the Unreal masters build there.

- `docs/Planning/Phases/Phase31_RigOnWindows.md`

*The lead adopted the sequence from [Materials in use](Research/261215_R_MaterialsInUse.md#resolved) on 2026-12-15. Oxford Shirting at Scale follows Phase36.*

### Phase37 — Oxford Shirting at Scale — SEEDED
**Outcome:** A maker can reopen a blue Oxford sleeve in another tool and see the weave at the same scale on both sides of the reinforced cuff, beside a contrasting button.
- `docs/Planning/Phases/Phase37_OxfordShirtingAtScale.md`

### Phase38 — Skin on the Current Body — SEEDED
**Outcome:** A maker can reopen a skin on the current body, check its fit down to the nail edges and compare colour and the spread of light under the skin across complexions.
- `docs/Planning/Phases/Phase38_SkinOnTheCurrentBody.md`

### Phase39 — Measured Fabric Behaviour — SEEDED
**Outcome:** A maker can trace a fabric’s properties to a tested swatch, repeat the bend test along each grain direction and see how closely a simulation predicts the result.
- `docs/Planning/Phases/Phase39_MeasuredFabricBehaviour.md`

### Renamed Articles Name Their Successor — SEEDED *(2026-11-14, on the lead's "seed", after "take (a) for retirement", RD-ATA-2; discovery is the lead's to open)*
**Outcome:** an asset built against an article the library later renames or re-scales still finds its material: the catalog names its successor, so a builder or an app can rebind instead of refusing the asset.
- `docs/Planning/Phases/Future/PhaseTBD_RenamedArticlesNameTheirSuccessor.md`

### Eyes in the Shader — RESEARCH *(seeded 2026-10-26, the same word)*
**Outcome:** a Creator sets an eye's iris colours, ring and redness with a few controls, over a handful of real-looking iris patterns.
- `docs/Planning/Research/261026_R_SyntheticSkinAndEyes.md` (Pass 3, item 4)

### Skin Layers — RESEARCH *(seeded 2026-10-26, the same word; **widened 2026-10-27**: makeup and marks on the whole body and per mark, cosmetics and film effects, each piece working on every character, RD-CMT-1/-2, `261027_R_CharacterMaterials.md`; pairs with the platform's stack bake; **its first part split out 2026-11-02 as Phase26** (the slots, the format, a first handful of pieces), RD-PSM-2; the rest stays here)*
**Outcome:** a Creator adds makeup and marks (freckles, veins, moles, blemishes, scars, wounds, bruises, tattoos, dirt, blood, or makeup from blush to film effects) to any character's skin, anywhere on the body and per mark, each a library article placed on the body that works on every character, without a new skin per combination.
- `docs/Planning/Research/261026_R_SyntheticSkinAndEyes.md` (Pass 3, item 3) · `docs/Planning/Research/261027_R_CharacterMaterials.md` (Pass 4, Makeup and marks; RD-CMT-2 the inclusion test)

### Hair Colour by Region — RESEARCH *(seeded 2026-10-27 by `/research` on the lead's cut of the order, RD-CMT-3; `261027_R_CharacterMaterials.md` Pass 6)*
**Outcome:** a character's brows and lashes take their own colour from its hair pigment, and its stubble and body hair arrive as skin layers.
- `docs/Planning/Research/261027_R_CharacterMaterials.md` (Pass 4, Hair colour)

### Character Materials Guide — RESEARCH *(seeded 2026-10-27; **last, after the pipeline above has been built and used**, the lead: "after we have done it and eaten our own dogfood", RD-CMT-3; a lead-directed `/quick-fix` when it comes, not a phase)*
**Outcome:** a contributor finds every kind of character material, what gets into the library (a piece that works on every character, RD-CMT-2) and how to make each, with the library's Blender kit or without it, on one page.
- `docs/Planning/Research/261027_R_CharacterMaterials.md` (Pass 5)

### The Library Service — SEEDED, re-scoped 2026-10-15 *(**no GPU: the library's own service on the platform's web server, on the team's private network; the laptop pulls the rig work from its queue**, RD-SV-2; its Brief for a rented GPU server is kept as a later step; **unnumbered again 2026-10-14**, RD-DS-8: *"Make this phase TBD"*, after the lead's *"We have to rethink and stay local for now"*, RD-MP-14: Hetzner had no GPU server; its discovery Brief is written for when a server exists; it was Phase17 for part of that day; added 2026-10-14 by `/research` on the lead's "I guess that is ALSO a new pahse to seed", RD-MP-11; a material arrives as one package, tested and pictured on upload, RD-RO-1)*
**Outcome:** the library's server, with no GPU, checks every push and every material package and queues the rig work, and the laptop works through the queue when it is on. *(Was, and kept as the later step when a GPU server exists: "a person on the team hands the library service one material package, from any machine on the team's private network, and it comes back gated and rigged in Storm, Blender and Unreal, waiting for review, on a rented server, not the lead's laptop.")*
- `docs/Planning/Phases/Future/PhaseTBD_LibraryService.md` · research `docs/Planning/Research/261015_R_ServerWithoutTheGpu.md`

### The Library Console — SEEDED *(added 2026-10-14, the same word, RD-MP-7; runs on The Library Service, which needs no GPU since 2026-10-15, RD-SV-2)*
**Outcome:** the IMRSV team opens one page to review new materials and keep or send back each one, choose which materials go into each library version, and see each material's provenance.
- `docs/Planning/Phases/Future/PhaseTBD_LibraryConsole.md`

### Contribution Path — RESEARCH
**Outcome:** an outside contributor can submit a material and get an automatic verdict, with only maintainers able to put it in a release.
- `docs/Planning/Research/260923_R_StandaloneSetup.md` (seed 8) · `CONTRIBUTING.md` · `docs/Planning/Research/261014_R_MaterialPipeline.md` F-MP-28 (a contributed generator script runs as code on the library service: a sandbox or a maintainer's read before a run) · `261014_R_RoadmapOrder.md` F-RO-23 (a contribution is one material package, tested on upload, RD-RO-1; this entry keeps what is specific to outsiders) · `261015_R_ServerWithoutTheGpu.md` F-SV-9 (it opens the service's package inbox to outsiders)

### Release Bundle and Consumer Contract — SEEDED *(un-numbered 2026-09-25: the lead re-sequenced the material work ahead of it; discovery Pass 1 kept; **narrowed 2026-10-15:** publishing on GitHub with digests already runs in the dev snapshots; left are the written contract, the trust anchor, activation without the repo, the master token as data, the compressed textures and the first real release, `261015_R_ServerWithoutTheGpu.md` F-SV-2)*
**Outcome:** a consumer can download one versioned, verifiable release of the library and use it without ever touching this repository.
- `docs/Planning/Phases/Future/PhaseTBD_ReleaseBundleConsumerContract.md`

### Version Management — SEEDED
**Outcome:** a maintainer can cut the next release from the last one — keeping, adding, deprecating and retiring materials — and every earlier release stays exactly reproducible.
- `docs/Planning/Phases/Future/PhaseTBD_VersionManagement.md`

### Blender from a Release — RESEARCH
**Outcome:** a Blender user installs the Matter add-on and library from a release and uses Matter materials without cloning this repository.
- `docs/Planning/Research/260923_R_StandaloneSetup.md` (seed 4) · `docs/specs/Experience/Experience_MatterLibrary.md` §Shipped

### Unreal Reference Masters — RESEARCH *(its masters are first built by Phase06, 2026-09-26; **re-scoped 2026-09-28, lead: "Studio adopts the library masters"**, `PlatformDependencies.md` P20)*
**Outcome:** IMRSV Studio, and any other Unreal user, renders library materials with one package of the Matter masters taken from a release, each master making its materials look as good as Unreal can. *(Was: "an Unreal user outside IMRSV can drop in a package…".)*
- `docs/Planning/Research/260923_R_StandaloneSetup.md` (Pass 9, option B; R14 "B later") · `docs/Planning/Phases/Complete/Phase06_UnrealTestRuntime.md`

### Comparison Pictures in Each Tool — RESEARCH *(added 2026-10-14 by Phase17's execution, on the lead's "we have to revamp this test... lets either seed a phase to do this or setup a research", with the website's ask for a real comparison set; Pass 1 owed; absorbs Parity Baselines, 2026-10-15)*
**Outcome:** each material's pictures in Storm, Blender and Unreal can be compared by a person: one readable scene (a standard shader ball, a neutral backdrop, a dome whose reflections read), each tool's own renderer named, differences shown and not tuned away, current or not shipped.
- `docs/Planning/Research/261014_R_ComparisonPictures.md`

### IMRSV Consumes Releases — RESEARCH *(integration; numbered on the IMRSV platform's line)*
**Outcome:** IMRSV Studio users get Matter materials from an installed release, including in packaged builds, with no copy of this repository involved.
- `docs/Planning/PlatformDependencies.md` (P1–P4, P10)

### See the Library — RESEARCH *(2026-10-14, lead: the library's website is built and run by IMRSV's web platform from published releases; the library publishes a file for the site and a preview set beside each release, RD-WS-1 to RD-WS-4; **a consumer outcome since 2026-10-14:** the library's halves are Materials Described, Thumbnails and the release publish, `261014_R_RoadmapOrder.md` F-RO-6; **the library's side complete 2026-10-15:** the site file, the groups, each entry's facts and the thumbnails, published with digests in the dev snapshots, `261015_R_ServerWithoutTheGpu.md` F-SV-2; the public launch comes with the first versionable release)*
**Outcome:** anyone can browse what is in a release, with a preview image of every material.
- `docs/Planning/Research/261014_R_TheLibrarysSite.md` · `docs/Planning/Research/260923_R_StandaloneSetup.md` (seed 5) · `docs/specs/Catalog/Catalog.md` §Thumbnails · `docs/Planning/PlatformDependencies.md` (P24, M9)

### Parity Baselines — RESEARCH *(its build is Phase05 + Phase06, 2026-09-26; publishing the results for anyone to see stays here; `Reevaluate (2026-10-14)`: Materials Described carries the parity verdict per Creator port to the site; **folded 2026-10-15 into Comparison Pictures in Each Tool**: the rig's pictures and per-port verdicts ship in every dev snapshot, and making them readable is that entry's work, `261015_R_ServerWithoutTheGpu.md` F-SV-2, `261014_R_RoadmapOrder.md` F-RO-6)*
**Outcome:** anyone can see, for each kind of material, how closely its MaterialX, Blender and Unreal renders match.
- `docs/Planning/Research/260923_R_StandaloneSetup.md` (seed 10) · `docs/specs/Tooling/CompressedDistribution.md` · `docs/Planning/Phases/Complete/Phase05_TestRig.md`

### Author a Material End to End — RESEARCH *(`Reevaluate (2026-10-14)`: The Library Console is its maintainer half, and the Creator's half lives in each consumer, `261014_R_RoadmapOrder.md` F-RO-6; **folded 2026-10-15** into The Library Console and Contribution Path, `261015_R_ServerWithoutTheGpu.md` F-SV-2)*
**Outcome:** a contributor can go from an idea to a validated material in the library in minutes, using one tool (the first cut of the Matter Manager).
- `docs/Planning/Research/260923_R_StandaloneSetup.md` (seed 7)

### Two Licences — SEEDED, withdrawn 2026-10-14 *(added 2026-10-14, the same word, RD-MP-1 and RD-MP-8: CC BY 4.0 beside CC0, CC0 the default; **withdrawn the same day, the lead: "material are CC0"**, RD-RO-2; kept so its intent survives)*
**Outcome:** a material can be published under CC0 or CC BY 4.0, and every consumer shows each material's licence and the credit a CC BY material asks for.
- `docs/Planning/Phases/Future/PhaseTBD_TwoLicences.md`

### UVs in Metres — SEEDED *(added 2026-10-15 by Phase19's execution, on the lead's RD-P19-4, "1 now, 4 as a next phase": the builder lays out UVs in metres so that any material picked maps to its real size)*

- `docs/Planning/Phases/Future/PhaseTBD_UVsInMetres.md`

### Parking lot — TBD
**Outcome:** unsequenced ideas, kept so their intent survives (Don't Delete Spec Functionality).
- Automated transformers (MaterialX → Blender / Unreal), after manual parity is proven. Parity-gate automation in CI. A Realm level above Domain. Texture storage beyond Git LFS (asset management, content-addressed pointers). Further engine targets. Personal saved variants, community scoring and contributor reputation (`docs/specs/Experience/Experience_MatterLibrary.md` §Future Layers). The planned roots in `docs/ToolingConventions.md` §Planned roots.

==================================================================================
## Complete

### Pre-standalone — built by IMRSV platform phases (2026-06 → 2026-07) — COMPLETE
**Outcome:** the foundations, the authoring harness, the first 12 materials, the release machinery and the Blender library, all built into this repo by the IMRSV platform's Materials wave.
- `docs/Planning/Phases/Complete/PreStandalone/` (`build_plan.md` §Delivered · `Phase01_Foundations.md` · `Readme_2026-07.md` · `FolderStructure.txt`)

### Phase01 — Standalone Bootstrap — COMPLETE
**Outcome:** anyone can understand, navigate and work on the Matter Library from this repository alone.
- `docs/Planning/Phases/Complete/Phase01_StandaloneBootstrap.md`
*Closed 2026-09-23.*

### Phase02 — One-Command Check — COMPLETE
**Outcome:** anyone can clone the library on a fresh machine, run one command, and see every material and release validate, with the result also checked automatically on every pull request.
- `docs/Planning/Phases/Complete/Phase02_OneCommandCheck.md`
*Closed 2026-09-23; automatic pull-request checks parked by the lead (→ Contribution Path).*

### Phase03 — Agentic Material Generation — COMPLETE
**Outcome:** a maintainer can ask an agent for new materials and receive validated candidates, with recorded provenance, ready for human judgement.
- `docs/Planning/Phases/Complete/Phase03_AgenticMaterialGeneration.md`
*Closed 2026-09-25.*

### Phase04 — Wear Layers at Their Own Scale — COMPLETE
**Outcome:** a wear layer (dust, scratches, scuffs) looks the right size on every material, whatever that material's tile size.
- `docs/Planning/Phases/Complete/Phase04_WearLayersAtTheirOwnScale.md`
*Closed 2026-09-26; the pilot's re-approval is owed by the maintainer.*

### Phase05 — Test Rig: Blender and USDLiveView Side by Side — COMPLETE
**Outcome:** the maintainer can put any material side by side in Blender and USDLiveView, with every slider moved through its range, and see where the two agree and where they drift.
- `docs/Planning/Phases/Complete/Phase05_TestRig.md`
*Closed 2026-09-27; one maintainer re-approval of the pilot covers Phase04 and Phase05.*

### Phase07 — Character Materials — COMPLETE
**Outcome:** a character wears real materials from the library (skin, eyes, mouth, lips, nails, hair and basic clothing fabrics) in Blender and a USD viewer, and in Unreal once it is calibrated. None shows the missing-material magenta, on any character.
- `docs/Planning/Phases/Complete/Phase07_CharacterMaterials.md`
*Closed 2026-09-27; 19 candidates, awaiting the Unreal column (Phase06).*

### Phase08 — Character Appearance for Studio — COMPLETE
**Outcome:** in Studio, a Creator can give a character any hair colour from one good hair material, pick any of six skin tones and have the lips and nails match, and dress it in clothes whose fabrics, soles included, come from the library in any colour.
- `docs/Planning/Phases/Complete/Phase08_CharacterAppearance.md`
*Closed 2026-09-28 on the library side; the hair is an interim, and Studio's check is the platform's.*

### Phase06 — Unreal Test Runtime — COMPLETE
**Outcome:** the test rig's picture sheet gains an Unreal column, rendered by a small Unreal app of our own that runs on any Linux machine with a GPU.
- `docs/Planning/Phases/Complete/Phase06_UnrealTestRuntime.md`
*Closed 2026-09-30; the pinned build is `unreal-runtime-v1`.*

### Phase09 — Hair and Eye Masters — COMPLETE
**Outcome:** a Creator's character has hair that keeps its strands and takes any colour on any hairstyle, and eyes that look real (a photographed iris in the colour they pick, wet, and in Studio shaded by Unreal's own eye model), the same in Blender, a USD viewer and Studio.
- `docs/Planning/Phases/Complete/Phase09_HairAndEyeMasters.md`
*Closed 2026-09-30; the Unreal eye model did not fit (the eye is on Subsurface), and Studio's check is the platform's.*

### Phase10 — Coloured Wear Layers — COMPLETE
**Outcome:** a Creator who turns up a wear layer such as dust or grime sees it in its own colour, not only as a change in shine, and it looks that way in Blender, a USD viewer and Unreal.
- `docs/Planning/Phases/Complete/Phase10_ColouredWearLayers.md`
*Closed 2026-10-01; the pinned build is `unreal-runtime-v3`, and Studio's side is the platform's.*

### Phase12 — Glass and Light Colour — COMPLETE
**Outcome:** a Creator sets the colour of glass and other see-through matter, and the colour and brightness of a light, with a control, in Blender and in Studio; the library then carries one clear glass and one light, not an article per colour.
- `docs/Planning/Phases/Complete/Phase12_GlassAndLightColour.md`
*Closed 2026-10-05 on the library side; the two colour-only articles are kept and marked, and Studio's side is the platform's.*

### Phase11 — Library Coverage — COMPLETE
**Outcome:** the maintainer runs a batch and gets new materials, each already built and checked side by side in USDLiveView's renderer, Blender and Unreal, and keeps or sends back each one from its picture sheet. The library fills toward its full list this way, without a phase per batch.
- `docs/Planning/Phases/Complete/Phase11_LibraryCoverage.md`
*Closed 2026-10-14 by verdict (RD-MP-13): 29 of 35 rows kept, 6 back on the list as redo rows; material-making continues as a standing process.*

### Phase13 — Materials Described — COMPLETE
**Outcome:** every kept material has a name a person reads, a one-line description and search words, and the library publishes everything the website shows about each material in one file beside each release.
- `docs/Planning/Phases/Complete/Phase13_MaterialsDescribed.md`
*Closed 2026-10-14: every material described and published in the dev snapshots `matterlib-0.2.0-dev.1` and `-dev.2`; biological materials are browsed apart (RD-P13-2).*

### Phase14 — HDRIs in the Library — COMPLETE
**Outcome:** a scene's lighting picture (an HDRI) is chosen from the library by name, in the IMRSV app and a USD viewer, and the library is the only place it comes from.
- `docs/Planning/Phases/Complete/Phase14_HdrisInTheLibrary.md`
*Closed 2026-10-14 on the library side: all 59 of Poly Haven's Pure Skies, credited, named by file and served; the app's side is the platform's HDRI phase (M10).*

### Phase15 — Matter, Character and HDRI — COMPLETE
**Outcome:** the website, Studio and USDLiveView each show Matter, Character and HDRI as three separate things to browse, each by its own taxonomy, from what the library publishes.
- `docs/Planning/Phases/Complete/Phase15_MatterCharacterHdri.md`
*Closed 2026-10-14 on the library side: the groups in each file, the dev catalog and `matterlib-0.2.0-dev.4`; each consumer's browse is its own phase (P25, P27).*

### Phase16 — Every Entry Says What It Is — COMPLETE
**Outcome:** every material and HDRI says who contributed it, its licence, its name and its place in the taxonomy, from inside its own file; Studio, USDLiveView and the website read it, and Forseti can tell who gave what and how each one is doing.
- `docs/Planning/Phases/Complete/Phase16_EveryEntrySaysWhatItIs.md`
*Closed 2026-10-14 on the library side: `contributor` and `licence` in every `.mtlx`, every served HDRI stamped with its facts, the dev catalog and `matterlib-0.2.0-dev.5`; reading them is each consumer's (P25, P26, M11).*

### Phase17 — Thumbnails — COMPLETE
**Outcome:** every kept material has thumbnails that show it at its best, on a subject that suits it (skin on a hand and a face, hair on a head, glass in front of a backdrop), ready for the website and the team's console.
- `docs/Planning/Phases/Complete/Phase17_Thumbnails.md`
*Closed 2026-10-15: 82 kept materials pictured in Cycles, published as baseline JPEG (`matterlib-0.2.0-dev.7`) and served in the dev install; the comparison pictures are seeded as research.*

### Phase18 — Character Materials, Their Own Library — COMPLETE
**Outcome:** a contributor can craft a set of teeth, a skin or an eye that fits the character's own part mesh, keep their name on it, and see it pictured on that part.
- `docs/Planning/Phases/Complete/Phase18_CharacterLibrary.md`
*Closed 2026-10-15: four named part meshes with a kit each, a fitted teeth set and eye checked against their UVs and pictured on their parts, published in `matterlib-0.2.0-dev.8`; the skin is* Skin Maps*', next (RD-P18-10).*

### Phase19 — Scale Grids — COMPLETE
**Outcome:** anyone applying UVs can swap every object in a scene to the scale grid of its own material and see at once whether a metre is a metre: a wrong scale is obvious.
- `docs/Planning/Phases/Complete/Phase19_ScaleGrids.md`
*Closed 2026-10-15: seven scale grids, the scale view in Blender and the rig, the golden's cube in the 1 m grid; UVs in metres seeded as its own phase (RD-P19-4).*

### Phase20 — The File Name Is the Name — COMPLETE
**Outcome:** wherever a person meets a Matter material or HDRI (the website, Studio, USDLiveView), it is called by its file name's own words, the same in every app; HDRIs are named without PureSky, and every scene keeps its sky.
- `docs/Planning/Phases/Complete/Phase20_FileNameIsTheName.md`
*Closed 2026-10-20 on the library side: skies published without PureSky (`matterlib-0.2.0-dev.10`), former names kept hidden in the dev install, and the tools' tests in the one command; the website's half is the platform's (P30, P31).*

### Phase21 — Skin Maps — COMPLETE
**Outcome:** a character's skin varies across the body as real skin does (lips that blend into the face, redder cheeks and knuckles), in Blender, a USD viewer and Unreal, and every character built from the approved human mesh wears it.
- `docs/Planning/Phases/Complete/Phase21_SkinMaps.md`
*Closed 2026-10-20: six skin maps on the fitted skins and lips, the tint working, published in `matterlib-0.2.0-dev.12`; still reads plastic, the evidence for* Skin Maps Beyond Colour*.*

### Phase22 — Skin Maps Beyond Colour — COMPLETE
**Outcome:** up close, a character's skin catches the light as real skin does (fine wrinkles and creases, oilier and drier areas, light glowing through ears and fingers), in Blender, a USD viewer and Unreal.
- `docs/Planning/Phases/Complete/Phase22_SkinMapsBeyondColour.md`
*Closed 2026-10-27: four shine maps on all six skins in three tools, `unreal-runtime-v7`, `matterlib-0.2.0-dev.13` (never left draft; `dev.14` carries it); the lead: "totally fake but better", so the building continues.*

### Phase23 — Synthetic Skin Sets — COMPLETE
**Outcome:** every skin tone has several real-looking skins with no person in them, each tone with its own regional colour, made from one set of pigment maps.
- `docs/Planning/Phases/Complete/Phase23_SyntheticSkinSets.md`
*Closed 2026-10-27: three skins per tone from the pigment maker, the face's colour placed per fit group, `matterlib-0.2.0-dev.14`; the lead: "looks good".*

### Phase24 — One Validated Skin — COMPLETE
**Outcome:** one young woman's skin, complete (colour, shine, lips and nails), stands beside the scanned skin on the same body, and the lead cannot tell them apart at set distances, or names what still differs; it is served as one finished set, ready for Studio when Studio can take it.
- `docs/Planning/Phases/Complete/Phase24_OneValidatedSkin.md`
*Closed 2026-11-01: `Skin_Tone34` and `Nail_Tone34`, one subject's set at 8K, served to the dev install; the lead: "C is fine", "seem to be the same person".*

### Phase26 — Makeup on the Skin — COMPLETE
**Outcome:** a character wears the library's first makeup: face makeup picked by area and a mark placed on the body, merged into one layer on its skin, and it looks the same in Storm, Blender and Unreal.
- `docs/Planning/Phases/Complete/Phase26_MakeupOnTheSkin.md`
*Closed 2026-11-02: makeup slots on the skin in three tools, the reference merge, four pieces served to Stage; the lead: "The lips are red", then "yes" at the other four clicks.*

### Phase25 — AI Skin Structure — COMPLETE
**Outcome:** an image model's picture of a real person's face becomes the head's skin in the body's own layout, fitted through one front camera, with the ears coloured by the skin maker, judged beside the scanned skin and Phase24's skin on the same body; if it wins, the maker turns it into a calibrated skin structure.
- `docs/Planning/Phases/Complete/Phase25_AiSkinStructure.md`
*Closed 2026-11-02: `Tone34` served with Krea 2's face as a structure, the ear the maker's; the lead: "D looks best in both".*

### Phase27 — AI Body Skin — COMPLETE
**Outcome:** an image model's picture of a real person's body becomes the body's skin in the body's own layout, joined to Phase25's head with no visible seam at the neck, the wrists, the ankles, or down the back and the limbs, judged beside the maker's body on the same unclothed character; if it wins, the maker turns it into a calibrated skin structure.
- `docs/Planning/Phases/Complete/Phase27_AiBodySkin.md`
*Closed 2026-11-03: `Tone34` served with the image model's body as a structure, joined to Phase25's face; the hands and feet go to Phase28; the lead: "yes 3 is better", then "close".*

### Phase29 — Object Opacity in the Masters — COMPLETE
**Outcome:** a Character, Prop or Set drawn with the library's materials fades in and out in Unreal, dissolving into what is behind it and never turning to glass, so two versions of one character cross-fade cleanly; fully there, it draws and costs exactly what it does today.
- `docs/Planning/Phases/Complete/Phase29_ObjectOpacityInTheMasters.md`
*Closed 2026-11-09, reopened for 29.3 and closed again 2026-11-10: the dissolve as blue-noise grain, an even fade under TSR; the lead: "looks good", then "close".*

### Phase30 — One Coat on the Opaque Master — COMPLETE
**Outcome:** opaque articles in Unreal draw with one clear coat over their base, match the reference at least as well as today, and cost less to draw.
- `docs/Planning/Phases/Complete/Phase30_OneCoatOpaqueMaster.md`
*Closed 2026-11-13: Opaque, TwoLayer, Masked and Emissive under one coat, the runtime at 80 B; the lead: "i dont see a difference between the unreal versions", then "ok".*

### Phase32 — Strand Hair — COMPLETE *(2026-12-11)*
**Outcome:** a character's head hair, drawn as many thousands of real hairs, looks like real hair in a natural range of colours, and takes the Creator's hair colour.
- `docs/Planning/Phases/Complete/Phase32_StrandHair.md`

### Phase33 — A Skin That Wears Pictures — COMPLETE *(2026-12-11)*
**Outcome:** The lead picks the test skin in Studio's own material list, it loads on the new body with all its pictures, and it looks like skin.
- `docs/Planning/Phases/Complete/Phase33_SkinFromPictures.md`

### Phase34 — Known-Good Materials on the New Body — COMPLETE *(2026-12-14)*
**Outcome:** Every part of the new character (skin, eyes, nails, teeth, hair) wears a material known to look good, and looks as good in Studio as that material does in its home tool; then the library's own eyes and skins can be made and trusted.
- `docs/Planning/Phases/Complete/Phase34_KnownGoodMaterialsOnTheNewBody.md`
*Closed short of it: eyes, mouth and lashes right; the nails' size, the brows and the hair each have an owner.*

### Phase35 — Skin on a Profile — COMPLETE *(2026-12-14)*
**Outcome:** a character's skin drawn by an Unreal app glows by the skin's own measure and keeps its pores while it glows, steady as the camera moves; stones, eyes and the mouth draw as they do today.
- `docs/Planning/Phases/Complete/Phase35_SkinOnAProfile.md`
*Closed with the three darkest skins still on the lighter skins' glow colour; the lead: "looks good", then "all seven pass" in the platform's app.*

### Phase36 — Hair That Reads as Hair — COMPLETE *(2026-12-16)*
**Outcome:** A Creator can turn a character in Studio and see natural highlights on long and short hair without bright bands crossing the strands.
- `docs/Planning/Phases/Complete/Phase36_HairThatReadsAsHair.md`
