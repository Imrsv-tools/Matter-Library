# Matter Master Set — v1 baseline

> **Brought home 2026-09-23** (Phase01 step 1.3) from the IMRSV platform docs. **This repo is now the authority** for this spec; consumers point here.

The **master set** defines **what a Matter material can BE**. Under runtime-instanced masters, a Matter material is not arbitrary MaterialX node soup — it is a **template instance**: *"master X + these textures + these LCD parameter values."* The master set is therefore the **authoring contract**: a community contribution must "conform to a Matter template," caught at authoring/CI time, never discovered at runtime.

This spec is the **producer side** of the master contract: the masters, their tokens, how an article's master is chosen, the overlay/maskset model, the blend formula and each master's settings intent. How a given consumer implements a master (its asset names, material settings enums, instance model, wire format) is consumer-side and lives in [Consumers](../Consumers.md).

> **Governing insight:** only **a renderer that partitions shader space forces the split.** Blender Principled BSDF and MaterialX `open_pbr_surface` are each one über-shader; with only those targets ONE master would suffice. Masters exist because **Unreal partitions shader space by blend mode / domain** (opaque vs masked vs translucent are different compiled graphs). So the set is *"how such a renderer forces us to partition OpenPBR space"* — every master is a **window onto the same canonical OpenPBR model**, which is what keeps cross-renderer [parity](../../Glossary.md) honest.

## The master set = 10 masters + 1 system material

*(2026-12-22, platform #563: was "v1 baseline = 7 masters + 1 system material"; Hair, HairStrand and Skin were added since. What each master takes, requires and forbids, its Blender parts, whether it is two-sided and the carriers an article of it must have are data in `tools/converters/masters.py`; every tool reads them there.)*

| Master (identity token) | Typical materials, by class (examples, not a routing rule; see [§Master resolution](#master-resolution--the-article-declares-its-master)) | Key extra params | Notes |
|-------------------------|---------------------------|------------------|-------|
| **Opaque** | stone, wood, soil, most mineral, metal, ceramic, cementitious, composite, plastic, polymer, coating, sand — **the ~85% workhorse** | anisotropy, sheen, clearcoat as optional Substrate slab features | brushed metal / velvet / glaze are *params*, not masters |
| **Masked** | textile (lace), perforated metal¹, vegetation, hair fibre (hair, brows, lashes) | opacity cutoff; the cut-out source is the article's own opacity texture **or** the mesh's `cutout_map`, supplied at binding (2026-09-27, Phase07 L2; [LCDSchema §Cut-out map](../Contract/LCDSchema.md#cut-out-map-the-meshs-supplied-at-binding)); possible foliage variant (two-sided + thin transmission) | foliage variant open *(planned)*; ~~a dedicated `Hair` master only if Masked hair looks wrong (L2) *(planned probe)*~~ **resolved 2026-09-28:** the platform found Masked hair cards read as plastic in Unreal, so hair fibre has its own **Hair** master (next row); `Hair_DarkBrown` stays on Masked |
| **Hair** *(added 2026-09-28, Phase08)* | hair fibre on cards (hair, brows, lashes) | the mesh's `cutout_map` as **soft coverage** (no cutoff); **light through the card**: `geometry_thin_walled = true`, `subsurface_weight` > 0, `subsurface_color` **connected to the tinted base colour** (so the tint reaches it), forward `subsurface_scatter_anisotropy`; specular anisotropy for the fibre's highlight | **its own graph** *(2026-09-28, Phase08 8.1 rework)*: soft coverage and thin-walled translucency, plus a **hair** shading model in its settings row (§Material-settings intent, below). The article stays `open_pbr_surface` (Decision of record 1). ~~settings-only: Masked's graph~~ *(superseded 2026-09-28: the lead found the settings-only hair "a thick solid" in Blender, research `260928_R_HairAndNailRendering.md` H1/H2)*. **Interim:** the real fix is mesh-supplied card maps and strands (H4/H5, *planned*). The lead wants *"one hair material … really good"* that also serves strands later. **Update 2026-09-30 (Phase09 9.1): the card maps arrived** — the hairstyle's picture, `base_color_map`, shades the article's light colour, so any tint reaches every style with its strands kept; and card hair is **matte** in every renderer (`specular_weight = 0`; the lead: the shine *"gives away these are flat sheets"*). Strands remain the real fix (MAP-RD4, *planned*) |
| **HairStrand** *(added 2026-12-11, Phase32)* | hair fibre drawn as real strands (head hair) | `base_color`, `specular_roughness`, `specular_weight`, with `base_color_tint` and `roughness_bias`; no picture, no cut-out, no wear layer, no thin wall | the hair renderer's own shading. Darker roots and small differences from hair to hair are **built into the master**, not article inputs. The article stays `open_pbr_surface`. `HairStrand_Natural` is the pale one made to be tinted; six more carry ready-made colours |
| **TranslucentThin** | window glass, resin, thin plastics | opacity, tint, IOR | thin-surface model; roughness blurs the transmitted view in every consumer (measured, IMRSV #88 RD-8); **the view through it is not deflected, at any angle** *(2026-10-05, §Material-settings intent)* |
| **TranslucentThick** | gemstones (**Diamond**), liquids, thick glass | IOR, absorption color + depth | real-time refraction (e.g. Unreal) is approximated — parity bar is "close"; roughness blurs the transmitted view in every consumer (measured, IMRSV #88 RD-8) |
| **Subsurface** | **Marble**, jade, wax | SSS color, radius/MFP | Marble alone justifies it |
| **Skin** *(added 2026-12-14, Phase35)* | human skin | every input `Subsurface` takes, under the same names (the scatter's weight, colour and reach; the mesh's picture, the four shine maps, the makeup); **no coat** | skin must keep its pores while it glows, which Unreal draws only from a Subsurface Profile: a different graph in one renderer. Blender and USD viewers draw it as `Subsurface` |
| **TwoLayer** *(retained)* | paint-on-wood, rust-on-metal | blend balance/contrast, mask controls | **retained as a distinct master**; the collapse-to-6 spike is waived — see [below](#twolayer--resolved-retained) |
| **Emissive** | emissive, virtual, energy (Utility) | emissive color, intensity | animated/procedural ("plasma") out of scope or pre-authored |
| **`IMRSV_MissingMaterial`** *(system — token `system`)* | — (rendered when a Matter identity can't resolve) | — | named-and-deliberate broken-material look; not a real matter master. Historical name kept |

*(Updated 2026-09-23, measured: `MatterLibrary/materials/utility/virtual/IMRSV_MissingMaterial.mtlx` declares `master_material = "system"` in its `imrsv_metadata`; it is magenta (`1.0, 0.0, 1.0`) and is `creator_selectable: false` in the `matterlib-0.1.0` catalog.)*

**Coverage: 22 of 23 taxonomy classes** *(was 18 of 19; `ceramic` added 2026-09-23; the three `biological` classes added 2026-09-27, covered by Subsurface (skin, mucosa, sclera), Opaque (nail, enamel, bone) and Masked (hair fibre); hair fibre also by **Hair** since 2026-09-28; **nail also by Subsurface** since 2026-09-28, Phase08 8.2: the bed's colour through a translucent plate, under a clear coat (`Nail_Fitzpatrick*`; `Nail_Natural` stays Opaque))*. **9 masters since 2026-12-11** (`HairStrand`, Phase32; 8 since 2026-09-28, `Hair`, Phase08; both additive): the heading above keeps its v1 wording. `atmospheric` (volume materials) is **out of scope** for prop-applied matter — owned by a future Volumes/Effector domain *(planned)* ([Taxonomy](Taxonomy.md)).

**Mapping sanity check.** Against the consumer's earlier keep-set (historical examples; only Glass and Diamond exist in this library — see [Catalog](../Catalog/Catalog.md) for the real articles): Glass→TranslucentThin · Diamond→TranslucentThick · White_Plastic/Gold_Foil/Brass→Opaque · Ceramic→Opaque(+coat). `Diamond` is the first material that doesn't fit TranslucentThin → it is exactly what justifies TranslucentThick; `Marble` justifies Subsurface.

*(Updated 2026-09-23, measured: every master now has at least one article in this repo, read off each `.mtlx`'s `imrsv_metadata.master_material`.)*

| Master token | Articles in `MatterLibrary/materials/` |
|---|---|
| `Opaque` | ABS_Matte · Limestone_Veined · Concrete_Smooth_Worn_Dusty · Copper_Verdigris_Aged · Diagnostic_UVGrid · *(2026-10-15, Phase19)* the seven Diagnostic_ScaleGrid articles (`s0001` – `s100`, `sUKN`) |
| `Masked` | Lace_Floral |
| `Hair` *(2026-09-28)* | Hair_Natural |
| `HairStrand` *(2026-12-11)* | HairStrand_Natural |
| `TranslucentThin` | Glass_Clear |
| `TranslucentThick` | Diamond_Brilliant |
| `Subsurface` | Marble_Veined_Polished |
| `Skin` *(2026-12-14)* | the six `Skin_Fitzpatrick*` articles · Skin_Neutral |
| `TwoLayer` | Rust_OnSteel_Flaking |
| `Emissive` | Neon_Signage |
| `system` | IMRSV_MissingMaterial |

## Master tokens

The **canonical master token** used in the manifest / `imrsv_metadata` / name-keyed resolution is the bare identity. The v1 token set is closed:

`Opaque` · `Masked` · `TranslucentThin` · `TranslucentThick` · `Subsurface` · `Skin` *(2026-12-14)* · `TwoLayer` · `Emissive` · `Hair` · `HairStrand` · `system`

*(`Hair` added 2026-09-28, Phase08 step 8.1: additive, so semver-minor under the rule below. A consumer that does not know it yet renders a `Hair` article as its missing material, which is why `Hair_DarkBrown` stays on Masked; `PlatformDependencies.md` M3.)*

*(**`Eye` — (planned), Reevaluate 2026-09-30.** A 9th token for an eye master on Unreal's eye shading (research `260929_R_CharacterMaps.md` MAP-RD6; settings intent: coverage opaque, shading model **eye**, one-sided, the refraction offset built in the graph). Phase09's spike (9.3) found Substrate's Eye BSDF does not shade MakeHuman's plain eyeball (no cornea shell; Learnings Unreal U12), so the token was **not added** and `Eye_Natural` sits on **Subsurface** (the lead, 2026-09-30: *"subsurface approach seems fine"*). Reevaluate when eye geometry that model is built for exists (a cornea shell is out of scope until then, MAP-RD6).)*

- A token is **data**, not an asset name. The Matter Library pins the *token*; each consumer maps token → its own asset. Adding a token is additive; removing or renaming one is a breaking master-contract change (library semver-**major**, see [_Architecture](../_Architecture.md) §Versioning).
- `system` is reserved for the system fallback (`IMRSV_MissingMaterial`); no matter article may declare it.

> **Reevaluate (2026-09-23) — proposed, not yet ruled:** the two rules above ("adding a token is additive; removing or renaming one is semver-major" and "`system` is reserved") were **written while bringing this spec home**. They follow from the Architecture's semver rule and from the live tree, but no one has ratified them, and no validator enforces the `system` reservation. Owned by the release-bundle / consumer-contract phase, which publishes the master contract as data.
- **Where the token lives today:** in each article's `.mtlx`, as `imrsv_metadata.master_material` (see [MaterialXTemplate](../Contract/MaterialXTemplate.md)). *(Updated 2026-09-23, measured: all 12 `.mtlx` files in `MatterLibrary/materials/` carry it; `tools/validators/validate_material.py` reads it for the master-conformance lane.)*
- **Master contract as data** *(planned)*: the per-article master token is carried in the release (runtime catalog / release bundle), so a consumer never derives it itself.

> **Drift (2026-09-23):** R14 has the release carry each article's master token, but the `matterlib-0.1.0` runtime catalog and manifest carry no master field today — owned by the release-bundle / consumer-contract phase (R14).

*Consumer-side (IMRSV): token → Unreal asset naming pin (`M_MasterMaterial_<Token>`) — see [Consumers](../Consumers.md).*

### Master resolution — the article declares its master

**Rule (lead, 2026-09-23):** a master is the LCD and texture structure for a **type of material**, not for a taxonomy class.
- **Every article declares the master that fits what the material physically is**, from the closed master set. Today it is carried as `imrsv_metadata.master_material` in the article's `.mtlx`. Under R14 it is also the per-article master token in release data.
- **The class gives only a typical default** (the "Typical materials" column above). It never overrides the article's declaration.
- **A consumer resolves an article's master from the article's own token, never from its class** (consumer side: [PlatformDependencies](../../Planning/PlatformDependencies.md) P4).
- **No new masters are needed for coverage.** Covering new matter means an article choosing one of the existing masters. *(Still true after `Hair` (2026-09-28): hair was already covered by Masked. `Hair` was added because a renderer that partitions shader space shades card hair with its own model, which is this spec's governing insight, not a coverage gap.)*

Examples where the material, not its class's typical master, decides: lace (textile) is **Masked**, while cotton and denim (textile) are **Opaque**; sapphire (mineral) is **TranslucentThick**; acrylic (plastic) is **TranslucentThin**; grass ground cover (vegetation) is **Opaque**, while a leaf card is **Masked**.

> **Superseded (2026-09-23), kept for history:** "A material identity resolves to a master by its **taxonomy class**, with **leaf-stem name exceptions** where a single material name is what justifies a whole master. The exceptions are not ad-hoc: the table above already argues masters *by material name* — *"`Marble` alone justifies it"*, *"`Diamond` … is exactly what justifies TranslucentThick"*. Those two are the precedent; the third follows it."
>
> Taken literally, class routing made every textile and vegetation article Masked, which the Masked conformance check would then fail for lacking a cut-out opacity source. Reaching real coverage would have needed dozens of name exceptions. The three exceptions below are kept as the original cases in which the material decided; under the rule above, each is simply an article declaring its master. (Evidence: `docs/Planning/Research/260923_R_AgenticMaterialGeneration.md` Passes 10 and 12.)

| Original exception (leaf stem) | Master | Why the class route was insufficient |
|---|---|---|
| `marble` | **Subsurface** | class `stone → Opaque`; marble is the material that justifies SSS |
| `diamond` | **TranslucentThick** | class `mineral → Opaque`; diamond is the material that justifies absorption+IOR |
| **`rust`** | **TwoLayer** | class `metal → Opaque`. **TwoLayer's own use case in this spec is rust-on-metal** (row 6) — yet without this exception no class and no exception routed to it, so the master was **unreachable**: it existed and nothing could ever bind it. A `rust`-stemmed identity in `engineered/metal` is exactly the article the master exists to serve. |

⚠ **Never add a taxonomy class to reach a master.** The article declares its master, so no class is ever needed for that. Classes are added when the *matter* needs them ([Taxonomy §Growth model](Taxonomy.md#growth-model)).

> **Superseded (2026-09-23), kept for history:** "**Adding a taxonomy *class* to serve one article is the wrong lever** — [Taxonomy](Taxonomy.md) is a closed 19-class ontology, and inventing a class so the code can find a master inverts the ontology to serve the implementation. The name-exception is the sanctioned mechanism, and it is why the existing ones exist."

*(Updated 2026-09-23, measured: the routing agrees with the articles — `Marble_Veined_Polished` (natural/stone) declares `Subsurface`, `Diamond_Brilliant` (natural/mineral) `TranslucentThick`, `Rust_OnSteel_Flaking` (engineered/metal) `TwoLayer`, while `Copper_Verdigris_Aged` in the same class declares `Opaque`.)*

> **Drift (2026-09-23):** the IMRSV consumer still routes by a class → master table compiled into its plugin, and ignores each article's declared token. R14 moves the per-article token into release data, and the consumer switches to it ([PlatformDependencies](../../Planning/PlatformDependencies.md) P4). Owned by the release-bundle / consumer-contract phase (R14).
>
> **Todo (2026-09-23):** nothing in this repo checks that an article's declared master fits its material. `tools/validators/validate_material.py` checks only that the declared master's defining carriers are present and wired. A plausibility check belongs to the authoring-harness work (research: `260923_R_AgenticMaterialGeneration.md` gap G4).

¹ **Perforated metal** declares **Masked** (it cuts holes), even though metal's typical master is Opaque. No such article exists yet *(planned)*.

> **Superseded (2026-09-23), kept for history:** "**`perforated metal` has no resolution route today** — class `metal → Opaque`, and no `Masked` name-exception serves it. … when a perforated-metal article is authored it needs a name-exception (the mechanism above), not a taxonomy change."

## TwoLayer — RESOLVED: retained

**Decision: TwoLayer is retained as a distinct master — the set stays at 7.** The full 7-master set — including both transparent masters (TranslucentThin + TranslucentThick) and TwoLayer — is a product requirement, so the collapse-to-6 GPU cost spike is **waived**. (A measured "stays 7" was always the intended non-change outcome; here it is settled by product requirement rather than by the cost measurement.)

*Historical rationale (why it was ever a swing):* TwoLayer was originally recorded as a **hypothesis** — *"stays a master unless overlay/mask plumbing covers paint-on-wood / rust-on-metal within the VR cost budget."* "Rust-on-metal" as *Opaque + rust MaskSet* and as a *TwoLayer master* are the same picture built two ways, and an overlay/mask cost spike could in principle have collapsed the set to 6. **That collapse is not taken.**

### TwoLayer is TWO REAL LAYERS

**What TwoLayer IS, normatively:** two visibly distinct **opaque** layers — a base and a second surface (rust, peeling paint) — with the **maskset choosing where the second layer sits** and blend controls shaping that boundary. Each layer carries its own **base colour · roughness · metalness · normal**.

**What TwoLayer is NOT:** a glossy varnish over a single surface (a clearcoat). That contradicts this spec twice over: row 1 lists clearcoat as an **Opaque *param*** (*"brushed metal / velvet / glaze are params, not masters"*), and [Implementation posture](#implementation-posture-v1) says a genuine clearcoat model would be a **separate `OpaqueCoat` graph**. **A clearcoat cannot render rust or peeling paint.** The spec is not weakened to preserve such a shortcut.

**Consequence for the master contract:** a consumer that does not evaluate the article's MaterialX graph directly must **rebuild the same blend the producer computed** — so the **layer-2 maps and the blend scalars are part of what an article hands to consumers** (the [TwoLayer blend](#twolayer-blend-v1) below is the formula both sides implement). This makes TwoLayer the largest parameter surface in the master set, a cost the product requirement accepts. The layer-2 carriers are tabled in [LCDSchema §Author tier](../Contract/LCDSchema.md).

> **Reevaluate (2026-09-23):** the "must rebuild the blend" consequence was argued against Unreal's legacy material model, which cannot render two BSDFs into one instance. Under Unreal Substrate (R15) a consumer may be able to express two slabs natively; the blend formula stays the contract either way.

*Consumer-side (IMRSV): how the layer-2 maps and blend scalars reach the Unreal render wire, and the resulting ABI cost — see [Consumers](../Consumers.md).*

## Overlay / MaskSet model

Layered surface effects without redundant textures. Each material may reference **≤1 mask layer** and **≤3 overlay layers** *(raised from 2 on 2026-09-25, lead: "smart, not lean" materials carry all relevant layers; `260925_R_LibraryCoverage_FirstRelease.md` C1/C2)* (the layered-materials marquee capability — e.g. a plastic with a dust layer + scratches).

| Type | Description | RGBA Layout |
|------|-------------|-------------|
| **Overlays** | tiling surface effects (dust, scratches, fingerprints) | R/G = Normal XY · B = Roughness bias · A = Mask density |
| **MaskSets** | multi-mask texture packs for blending (paint, rust, dust) | R/G/B/A = 4 material masks — **see the channel contract below** |

Overlay/mask **intensities are Creator-adjustable** — surfaced as the layered-material controls in the [LCD schema](../Contract/LCDSchema.md)'s Creator tier (`overlay1_density`, `overlay2_density`, `overlay3_density`, `maskset_blend`). Always-carried sampling has a shader cost even at intensity 0 — a cost measurement on the VR budget picks the strategy (accept / variants / dynamic branching).

> **Reevaluate (2026-09-23):** whether that cost measurement was ever run and which strategy it picked is not recorded in this repo; re-measure against the Substrate masters (R15) before relying on "accept".

### ⭐ Both are MODULATORS. Neither is ever albedo. *(normative)*

Both overlays and masksets are **data textures**: they may bend a normal, bias a roughness, or gate a layer — **their packed channels** may **never** contribute colour. Mixing either bitmap *over base colour* paints packed data on as if it were paint. A "did the pixels change?" check passes on that bug, so a gate for this rule must check *what* changed, not *whether* something did.

*(Refined 2026-10-01, Phase10 Coloured Wear Layers.)* **A deposit overlay covers the surface in a DECLARED colour.** Dust is a deposit: where it lies it hides what is underneath, and a colourless dust only roughened the surface, invisibly on a rough article (Phase05 F11). So an overlay may be declared a **deposit** with a colour, `overlayN_color`, a Creator port (`LCDSchema.md`), and it covers by its effect (the formula below). **The colour is a declared value, never the layer's packed channels**, so the reason for this rule stands: packed data still never becomes colour. Damage and gloss layers (scratches, scuffs, edge wear, fingerprints) are not deposits. Was, until 2026-10-01: *"an overlay never tints"*. Why a cover and not OpenPBR's fuzz, measured: `Phase10_ColouredWearLayers.md` F-P10-12, F-P10-13.

*(2026-09-30, Phase09 9.1)* **The mesh's picture, `base_color_map`, is neither an overlay nor a maskset, and this rule does not govern it.** It is colour drawn on the mesh's own layout (a hairstyle's strands, an eye), supplied at binding and multiplied into the base colour on purpose ([LCDSchema §Base colour map](../Contract/LCDSchema.md#base-colour-map-the-meshs-picture-supplied-at-binding)). Overlays and masksets stay data on the article's own tile.

**MaskSet channel contract (v1).**

| Channel | Meaning (v1) |
|---|---|
| **R** | **layer-2 coverage** — drives the TwoLayer blend |
| **G** | **overlay-1 coverage gate** — *where* overlay 1 may appear |
| **B** | **overlay-2 coverage gate** — *where* overlay 2 may appear |
| **A** | **overlay-3 coverage gate** — *where* overlay 3 may appear *(since 2026-09-25; was "reserved (unused in v1)")*. The maskset loads as `color4` only on an article with 3 overlays, so ≤2-overlay articles are unchanged. |

`maskset_blend` (a frozen Creator port) is the **master strength** of the maskset's whole effect: `0` → the maskset does nothing; `1` → full effect. This gives the maskset a real, correct job on **every** master — not only TwoLayer — which is what makes the port live and semantically correct on an Opaque article that authors it (e.g. `Copper_Verdigris_Aged`).

**Overlay semantic (v1).** An overlay's own channels are already defined above (R/G = normal XY · B = roughness bias · A = mask density). Applied:

```
effect_N   = overlayN_density * overlayN_tex.A * lerp(1, maskset.<G|B|A>, maskset_blend)
normal    += (overlayN_tex.RG * 2 - 1) * effect_N        # TANGENT space; then renormalize
roughness += overlayN_tex.B_bias       * effect_N
base_color: UNTOUCHED by a damage or gloss overlay

# a DEPOSIT overlay (declares overlayN_color; Phase10, 2026-10-01), in slot order:
base_color          = mix(base_color, overlayN_color, effect_N)   # AFTER base_color_tint
base_metalness      = mix(base_metalness,      0, effect_N)       # and the mesh's picture
transmission_weight = mix(transmission_weight, 0, effect_N)
subsurface_weight   = mix(subsurface_weight,   0, effect_N)
coat_weight         = mix(coat_weight,         0, effect_N)
fuzz_weight         = mix(fuzz_weight,         0, effect_N)
```

The cover follows the tint, so a Creator who tints a car red does not tint its dust. Each target applies it before anything that reads those weights (Blender's masters fold the transmission and subsurface weights into the base colour, so the weights are covered first). An article with no deposit assembles byte-identically to before (the `determinism` lane).

**The normal is combined in tangent space and converted to world space once** *(stated 2026-09-27, Phase05 step 5.3)*. The article's normal map is decoded (`2c − 1`), or taken as flat `(0, 0, 1)` where it has none; the layer-2 blend and every overlay's `(RG·2 − 1, 0) · effect` are added there; the sum is renormalized and passed through ONE MaterialX `normalmap`, whose output is world space. *(Before 5.3 the assembler combined on the output of `normalmap`, which MaterialX 1.39 defines as world space. So overlay bumps were added along world X/Y, and an article with overlays but no normal map, Glass_Clear, Glass_Green and ABS_Glossy, shaded with one fixed world +Z normal. Measured in USDLiveView's renderer: ABS_Glossy rendered flat white until fixed. The formula above was always meant in tangent space; it now says so.)*

### TwoLayer blend (v1)

**Frozen here because the producer and every consumer that rebuilds it are implementations of ONE formula.** The `.mtlx` and a consumer's master graph (e.g. Unreal's) each compute this independently; if they diverge, the library render and the app render disagree and nothing catches it.

```
m = maskset.R                                   # linear, single channel
c = 1 / max(1e-4, 1 - layer_blend_contrast)     # contrast gain
k = saturate( (m - layer_blend_balance) * c + 0.5 )
t = k * maskset_blend                           # Creator master strength

out_channel = lerp(layer1_channel, layer2_channel, t)     # base colour / roughness / metalness
normal      = normalize( lerp(n1, n2, t) )                # decode BOTH to tangent space FIRST, then blend
```

**Defaults are chosen so the identity falls out:** `layer_blend_balance = 0.5`, `layer_blend_contrast = 0.0` ⇒ `c = 1`, `k = saturate(m)`, `t = m × maskset_blend`. At defaults the blend is exactly *"mask × maskset_blend"* — the plain, intuitive behavior — and balance/contrast are pure shaping on top.

### Scale — every layer is sampled at its OWN real-world size *(normative, Phase04, 2026-09-26)*

Overlays and masksets are **shared** textures with their own physical size, so a layer looks the same size on every article whatever the article's tile size:

- **A layer's size is its scale tag** ([Identity §Scale tags](Identity.md): metres per UV tile). A shared layer is authored at exactly that size; `sUKN` is not allowed on a layer.
- **An article's size is its `meters_per_tile`** (the recipe value, also carried in `imrsv_metadata`), not its coarser tag. An article that carries layers must have `meters_per_tile > 0`.
- **The layer's UV is the article's UV × (article size ÷ layer size)**, taken *after* the Creator's `place2d` (`uv_scale` / `uv_offset` / `uv_rotation`), so the Creator's UV controls still move the whole material together.
- **Producer form:** each layer render-role node is a MaterialX `tiledimage` with `realworldimagesize` = the layer's size and `realworldtilesize` = the article's `meters_per_tile`, fed from `uv_place` ([LCDSchema §Render-role texture nodes](../Contract/LCDSchema.md)). The per-article textures (base, layer 2, opacity) stay at the article's size.

*(Before Phase04 every layer tiled with the article's UVs, so its own tag had no effect: a 1 cm dust layer on a 1 m concrete was stretched 100x. The assembler enforces the two input rules above.)*

### Colour space — overlays and masksets are LINEAR

⚠ **Overlay and maskset textures load LINEAR (`lin_rec709`), never `srgb_texture`.** They are data, not colour. Loading a packed data texture through an sRGB transfer curve corrupts every channel it carries. [LCDSchema](../Contract/LCDSchema.md)'s render-role table follows this rule.

*(Updated 2026-09-23, measured: every `overlay1_tex`, `overlay2_tex` and `maskset_tex` node in `MatterLibrary/materials/` — Concrete, Glass, Copper, Rust — is `colorspace="lin_rec709"`; base-colour images, including Rust's `layer2_base_color_tex`, stay `srgb_texture`.)*

## ⭐ Material-settings intent — a master is a GRAPH **plus** a SETTINGS block *(normative)*

**Why this table exists.** Everything above specifies the master's *graph*. But a master, in any renderer that partitions shader space, is a graph **and** a set of **material settings** — coverage / blend, shading model, two-sidedness, refraction. Unowned settings cannot drift *against* a spec because there is no spec to drift against; they ship correct by inheritance, with nothing holding them there. This table owns them, renderer-neutrally.

**These are not taste. Coverage mode is the master's reason to exist** — per the governing insight above, a partitioning renderer splits shader space by blend mode / domain. A Masked master that does not alpha-test **is not the Masked master**.

| Master | Coverage (blend) | Shading model | Two-sided | Refraction |
|---|---|---|---|---|
| **Opaque** | opaque | default lit | no | none |
| **Masked** | masked (alpha-tested at the cutoff) | default lit | **yes** | none |
| **Hair** *(2026-09-28)* | **masked, dithered** (soft: the cut-out map's grey is coverage, never thresholded in the article; a renderer that must alpha-test dithers it) *(was "alpha-tested at the cutoff" until the 8.1 rework, 2026-09-28)* | **hair** (light through the card: thin-walled translucency in the graph; Unreal's Scatter / Backlit) *(**Update 2026-09-30, Phase06:** Unreal's realisation is **default lit, matte on cards**, per the MAP ruling on hair (Phase06 D12); the light through the card is folded into the card's colour, see the Hair note below)* *(**Update 2026-09-30, Phase09 9.1, RD-P09-5:** matte in **every** renderer, not only Unreal: the article sets `specular_weight = 0`. Unreal's hair shading model is **kept for strands** (MAP-RD4), not used on cards)* | **yes** | none |
| **HairStrand** *(2026-12-11, Phase32)* | opaque | **hair strands** (Unreal: Substrate Hair BSDF, flagged for hair strands) | not applicable: each hair is geometry | none |
| **TranslucentThin** | translucent | default lit | **yes** | **no deflection**: the view passes straight through, and the index of refraction sets the reflection only *(2026-10-05; was "index of refraction", the same cell as TranslucentThick; see the note below)* |
| **TranslucentThick** | translucent | default lit | **yes** | **index of refraction** |
| **Subsurface** | opaque | **subsurface** | no | none |
| **Skin** *(2026-12-14, Phase35)* | opaque | **subsurface, by a Subsurface Profile** (Unreal: one Substrate slab that names the profile asset `SSP_Matter_Skin`; no coat) | no | none |
| **TwoLayer** | opaque | **default lit** (two opaque layers, never a clearcoat model) | no | none |
| **Emissive** | opaque | default lit | no | none |

**Notes on the non-obvious cells:**
- **The subsurface shading model on Subsurface is load-bearing** — without it the subsurface colour is inert and Marble cannot bleed at all. It is the shading model, not the graph, that makes the master scatter.
- **Default lit on TwoLayer** — a clearcoat shading model is not this master (see [TwoLayer is two real layers](#twolayer-is-two-real-layers)); a clearcoat cannot render rust.
- **Hair is light through a card, softly covered** *(2026-09-28, Phase08; reworked the same day)*. First added as **settings-only** (Masked's graph plus a hair shading model); the lead judged that *"a thick solid"* in Blender, since only Unreal would have shaded it differently. So the master now has a **graph of its own**: the mesh's cut-out as soft coverage, and OpenPBR thin-walled subsurface whose colour is the tinted base colour. Its articles stay `open_pbr_surface`. Every target renders the translucency: Storm through MaterialX's `translucent_bsdf` (lit from behind), Blender with a Translucent BSDF (`ML_Hair`), and Unreal through its hair model's Scatter / Backlit. **Update (2026-09-30, Phase06 6.5): Unreal does not use its hair model** (it reads a flat card as one glossy sheet; Phase06 D12). Unreal's Hair master is **default lit and matte**, its soft coverage dithered, and its colour is OpenPBR's two thin-walled lobes (reflected `c·c(1−a)/2`, transmitted `c·c(1+a)/2`, mixed in by the weight `w`) summed under even light: **`mix(c, c·c, w)`**. Substrate's own thin-surface subsurface was measured and rejected: in one real-time capture it draws the card as dark, noisy pixels. On the rig's character, hair reads ΔE 4.3 against Storm (the unfolded base 7.4). **This is an interim:** the real fix is mesh-supplied card maps and strands (research `260928_R_HairAndNailRendering.md` H4/H5, *planned*).
- **Two-sided on Masked / Hair / TranslucentThin / TranslucentThick** is a property **of the master**, not driven per-prim. At least one partitioning renderer (Unreal) cannot vary two-sidedness per material instance — it is a static shader property — so a per-prim two-sided value has nowhere to land on these three. **Trade accepted:** per-prim two-sidedness is lost on exactly the three masters where two-sidedness is *semantically non-negotiable* — a lattice with holes; seeing the far face through glass or a gem. The alternative (pre-baked one-sided/two-sided variants, 7 → 14 masters) was rejected as a poor trade.

  > **Drift (2026-11-09):** *"cannot vary two-sidedness per material instance"* is too strong. In Unreal 5.8 a material instance **asset** can override its master's two-sidedness, and its blend mode. The override is compiled into the instance's own shaders when it is built, in the editor or the cook. **Only an instance made at run time cannot change it.** The trade above still stands: an article carries no per-prim two-sidedness. But the rejected alternative would be instances, not seven more masters. Research `261105_R_PlatformObjectOpacityAsks.md` F-POA-2.
  >
  > **Update (2026-11-09, Phase29):** the override is now used. The four solid masters each have a masked instance asset that overrides the blend mode ([Object fade](#object-fade--every-master-dissolves-an-object-part-present-normative-phase29-2026-11-09)), built and drawn in the library's runtime. Two-sidedness is still not overridden anywhere.
- **Blender follows the Two-sided column** *(2026-10-11; research `261011_R_AssetToolingAsks.md`, ask A1)*. The library's loader (`blender/masters/load_article.py`) turns *Backface Culling* on for an article on a one-sided master (Opaque, TwoLayer, Emissive, Subsurface) and leaves it off on a two-sided one, so the Asset-Browser library's materials carry it. Blender's viewport and Eevee then stop drawing a face seen from behind, as Unreal does, and Blender's USD export, which writes a mesh's `doubleSided` from that switch, writes `0` for those meshes and `1` for the others. **Two renderers still cannot show a face wound the wrong way:** Cycles does not read the switch, and Storm draws a face seen from behind whatever `doubleSided` says, only lit as a face turned away. Until this date every library material had the switch off, so Blender drew both sides of all of them and every exported mesh said `doubleSided = 1`. What an asset's builder is told, and what `doubleSided` means in an asset, is [CreatorAssetProfile](../Contract/CreatorAssetProfile.md) rule 10.
- **Roughness on TranslucentThin / TranslucentThick blurs what is seen through the surface** (rough transmission), not only the specular highlight. A consumer whose real-time refraction approximates this must still blur the transmitted view by roughness; how it does so is consumer-side (see [Consumers](../Consumers.md)). The two renderers measured so far change by different mechanisms (a blurred background vs a milky surface), so parity here is judged by eye, not by a pixel ratio.

  > **Exception, headset pass-through (2026-11-04, the lead's ruling; research `261104_R_GlassInPassThrough.md` PTG-RD1).** In a headset mode where the runtime lays the consumer's frame over its own cameras, a consumer **may draw the transmitted view unblurred**, until it has a way to keep the blur. In Unreal 5.8 the rough blur writes "see-through" into the frame's alpha over every see-through article, so the real room shows in the glass (Learnings Unreal U18). The only switch that keeps the blur cost about four-fifths of the frame rate. The loss is small: TranslucentThin bends nothing, so only rough see-through articles change, and only in that mode. Everywhere else the blur rule stands. **Lifts when** a fix keeps the blur at no frame cost (an engine patch, or a blur drawn in the master); `PlatformDependencies.md` P36.
- **TranslucentThin does not deflect the view; TranslucentThick bends it by the article's index** *(2026-10-05; research `261005_R_PlatformThinGlassAsks.md`, ask A1)*. What is seen through a thin-walled article is drawn where it would be with no surface there, **at every viewing angle**. This is OpenPBR's thin-walled mode: the base is *"an infinitesimally thin sheet of dielectric"* that gives *"a reflected lobe and un-deflected refracted lobe"*. A thin-walled article keeps three things: its roughness still blurs that view (the note above), its `transmission_color` still tints it, and **its reflection still follows its `specular_ior`**. A solid article (TranslucentThick) bends the view by its index, as closely as the renderer can. **A consumer that carries `geometry_thin_walled` and still bends a thin article does not conform**, and removing the bend must not remove the blur. How a renderer does it is consumer-side (see [Consumers](../Consumers.md)). **What this rules out:** an article whose look needs its surface to break up the view (reeded, fluted or hammered glass) cannot get that on TranslucentThin; that stays open contract work (Phase11 F-P11-16). *Before 2026-10-05 this table gave both see-through masters "index of refraction", and a consumer that bent thin glass conformed to it as written.*

  > **Drift (2026-10-05):** the library's own Unreal masters are not yet shown to follow this. `unreal/MatterRuntime/Scripts/build_masters.py` wires and sets the thin master's refraction exactly as the solid one's. In the rig's pictures neither shifts the view, so the thin one looks right and the solid one bends nothing; a live view is unchecked (the same research doc, TG-Q1 and TG-Q2). Blender's master follows the rule (the Principled shader's Thin Wall is on), and Storm bends nothing for either master.
  >
  > **Update (2026-10-16):** the builder now wires it by default (`MATTER_MASTERS_REFRACTION=index`): the article's index on TranslucentThick, 1.0 on TranslucentThin. In the rig's side view on the machine with Unreal the solid master bends the wall behind it and the thin one does not, and the four thin articles draw the same to the pixel as before (research `261016_R_UnrealMachineAsks.md`). How far the solid master bends against Blender is not yet judged; that needs the Blender column. It is in the pinned runtime from `unreal-runtime-v5` (published 2026-10-16).
- **This intent ships as part of the master contract** *(planned, R14)*, so each consumer maps it to its native settings and gates its masters against it. **This table and each consumer's settings gate must move together.**

*Consumer-side (IMRSV): the Unreal realisation of this table (`BLEND_*` / `MSM_*` / `RM_*` values per `M_MasterMaterial_<Token>`) and the gate that asserts it on the cooked assets — see [Consumers](../Consumers.md).*

### Object fade — every master dissolves an object part-present *(normative, Phase29, 2026-11-09)*

A consumer may draw a whole object (a Character, a Prop, a Set) **part-present**, to fade it in or out, or to cross-fade two versions of it. **No article reads this value**; it is the object's, written by the consumer on the object. Other renderers (Storm, Blender) draw the object fully there, and a consumer without the mechanism shows a clean swap.

- **The value: `object_fade`**, one float per object, **Custom Primitive Data slot 0** on every component that draws a library material (Unreal; the masters read it as a scalar parameter of that name bound to slot 0). **0 = fully there**, which is also what an unset slot reads; **1 = gone**; **negative = the copy fading in** (−0.25 = a quarter in). Presence is `1 − |object_fade|`.
- **The rule, one for every master: a DISSOLVE, never transparency.** Each pixel is kept or dropped whole, against its own screen threshold `t`: a 64 × 64 **blue-noise** tile repeated across the screen, the pixel's rank `k` in it (0 … 4095) giving `t = (k + 0.5) / 4096`, so a slow fade flips one pixel in 4096 per level and shows no grid *(29.3, 2026-11-10; it was a 4 × 4 ordered dither, 16 levels, which read as a regular grid, a moiré under TSR, and steps in the headset: research `261109_R_PlatformObjectFadeLookAsks.md`)*. A copy fading out (or fully there) keeps a pixel where `t ≤ presence × coverage`; a copy fading in uses `1 − t` of the same `t`. So two copies at `f` and `−(1 − f)` keep complementary pixels and cross-fade with no holes. **A tie keeps the pixel**, so a tie shows both copies, never neither. `coverage` is the master's own soft coverage (Hair's), else 1.
  - **Hair:** its own soft coverage keeps its 4 × 4 ordered dither; the fade is a second test beside it, on the shared threshold, which a pixel must pass too. So the hair drops with the head under it, and at 0 it draws exactly as before (29.3).
  - **Masked:** the fade is a second test beside the alpha test; a pixel must pass both.
  - **HairStrand: the one exception. It does not dissolve** *(2026-12-11, Phase32 D6)*: Unreal 5.8 draws strands whole whatever their opacity mask says (probed at 2, 25, 50 and 75 %). It reads no `object_fade` and has no masked instance. A consumer shows or hides it.
  - **Opaque, TwoLayer, Emissive, Subsurface, Skin** *(Skin since 2026-12-14)*: the same test as an opacity mask, which an opaque master ignores. A part-present object is drawn with the master's **masked instance** (below).
  - **TranslucentThin, TranslucentThick:** the same dither; a dropped pixel draws **no glass and bends nothing** (its index of refraction is 1 there, always).
- **The masked instances.** One per solid master, **`MI_Matter_<Token>_Fading`** for Opaque, TwoLayer, Emissive, Subsurface and Skin: the master with its blend mode overridden to **masked** and its clip to **0.5**, and nothing else (no graph, no parameter of its own). Built by the same builder, beside the masters. A consumer re-parents a part to it while the object is part-present and back to the master at 0; it compiles its own shaders, so it is made ready before first use, as a master is.
- **The renderer must test the mask in its colour pass too** (Unreal: `r.EarlyZPassOnlyMaterialMasking=0`, a project setting; the engine's default is 1). At 1, Unreal 5.8 tests a masked material's mask only in the depth pre-pass and then draws colour wherever the depth is equal. Two copies of one character in one place have equal depth everywhere, so the copy drawn last paints every pixel, whatever its own test said: the cross-fade shows one skin and never the other (Phase29 29.2, measured). A lone fading object is unaffected either way.
- **On a view that averages over time, the threshold moves every frame** *(29.3, the lead's ruling Q-OFL-2)*: `t` is shifted by `frac(n × 0.618…)`, `n` the view's frame index, so each pixel's share of frames kept is the presence itself and the view's averaging shows an **even fade**. A view averages when its temporal jitter sequence is longer than one frame, which Unreal allows only under TAA or TSR (the masters read `View.TemporalAAParams.y`); every other view (one sample per pixel, FXAA: the headset) keeps `t` fixed, so the grain holds still. Read per view, so a desktop window and a headset drawn together each get their own. In every single frame it is still a dissolve: every layer of the object shares the pixel's threshold, so a frame shows the object's front surface or what is behind it, never its insides, and a copy fading in still takes `1 − t` of the same shifted `t`.
- **A part-present object's shadow thins with it:** a masked shadow takes the same test. *(Not yet looked at: on a view that averages, a cached shadow, such as a virtual shadow map's, may hold one frame's pattern.)*
- **Fully there costs nothing new.** At `object_fade` 0 every master draws the same pixels as before (in the library's runtime, Phase29: ten of the rig's eleven articles bit for bit; Marble within the noise its subsurface pass shows between two launches of one build), and a solid master stays opaque. A part-present solid part writes its mask in the depth pass and loses early depth rejection, only while it fades. The masters that always test (Masked, Hair, TranslucentThin, TranslucentThick) read one texel of the 64 × 64 noise tile per pixel, fully there too (29.3; the 4 × 4 test was arithmetic).
- **What a consumer judges it on:** a real-time picture at one sample per pixel (the headset's look: fine, even grain that holds still), and, on a view with temporal anti-aliasing, that view settled (an even fade with no pattern). *Until 29.3 (2026-11-10) this line said that anything averaging neighbouring pixels turns the dissolve back into a see-through fade, the look this rules out. Under TSR an even fade is now the wanted look (the lead's ruling Q-OFL-2); each frame is still a dissolve, so no frame shows the object's insides. Supersampling a one-sample view still averages the fixed grain, and is not how a consumer judges it.*

### Opacity floor — an article states its honest physics; the MASTER survives it *(normative)*

A translucent master that derives coverage as `Opacity = Opacity × (1 − Transmission)` turns an article authoring the physically-honest `transmission = 1.0` (a diamond genuinely transmits ~all light) into opacity of **exactly zero** — the surface disappears, taking its own specular highlights and roughness response with it.

**The fix belongs in the master, not the article.** The translucent masters clamp to **`MIN_TRANSMISSIVE_OPACITY = 0.05`**, so a fully-transmissive article still presents a surface to shade. Every consumer implementation of TranslucentThin / TranslucentThick honours the same floor.

**The rule this encodes:** an article must be free to state its true physics. A master that cannot survive an honest value is the defect — **never fudge the article to protect the master.** (Glass's `transmission = 0.95` predates this and began as exactly such a fudge; with the floor in place it is retained only as an *appearance* choice — a window is not 100% transmissive — and is no longer load-bearing anywhere.)

*(Updated 2026-09-23, measured: `Diamond_Brilliant_Clean_Base_s01_v01.mtlx` authors `transmission_weight = 1.0`; `Glass_Clear_Clean_Base_s01_v01.mtlx` authors `0.95`.)*

## Implementation posture (v1)

- **Legacy material model, not Substrate, for v1:** Substrate's VR story is bad in the 5.6/5.7 window (instanced-stereo + MSAA bugs); the **master contract — names, params, LCD mapping — is the stable artifact**, the implementation swaps later. Legacy shading models (clearcoat/SSS/cloth) may cost **1–2 extra master *graphs*** (e.g. an OpaqueCoat) at *implementation* time — that is an implementation-time master-graph count, **not** a change to this authoring-taxonomy count of 7.

  > **Drift (2026-09-23):** the Unreal target is now 5.8+ with Substrate and Blender 5.1+, which retires "legacy model for v1"; the master contract targets Substrate and parity baselines must measure the Substrate result. The contract-is-the-stable-artifact principle is unchanged — owned by the release-bundle / consumer-contract phase (R15).

- **Runtime-instanced, not baked-per-material:** a consumer carries only the masters (tiny, zero textures, coupled to the LCD schema — they ARE the integration contract); every Matter material is then **data** (master token + LCD params + textures from the release), so the per-material renderer half is derived data and drift is structurally impossible.

  > **Drift (2026-09-23):** this repo is a separate producer; consumers use published releases, never the checkout. This repo ships the release bundle plus the master contract as data, a consumer instantiates at runtime, and an optional reference Unreal masters package *(planned)* may follow — owned by the release-bundle / consumer-contract phase (R1, R14).

*Consumer-side (IMRSV): the Unreal masters' plugin packaging, instance model and wire/ABI consequences — see [Consumers](../Consumers.md).*

## Status

**Baseline chosen.** 7 masters + `IMRSV_MissingMaterial` (token `system`); **8 since 2026-09-28** (`Hair`, Phase08: soft coverage and thin-walled translucency; first added settings-only, reworked the same day). The master set + its param schemas **is** the producer↔consumer integration contract.

**TwoLayer retained** — the set stays at 7; the collapse-to-6 spike is waived by product decision.

**The author tier is specified**, with these parts owned here:
1. **TwoLayer = two real layers**, not a clearcoat — and the layer-2 maps + blend scalars are part of the contract.
2. **The MaskSet channel contract** (R = layer-2 coverage · G/B = overlay gates · A reserved).
3. **Overlays and masksets are MODULATORS, never albedo**, and load **linear**, never sRGB. *(Refined 2026-10-01: a **deposit** overlay covers in its declared colour, never its packed channels; §Overlay / MaskSet model.)*
4. **The `rust → TwoLayer` name exception**, without which the TwoLayer master is unreachable. *(Superseded 2026-09-23: articles declare their master, so a rust-on-metal article declares TwoLayer and no exception is needed; see §Master resolution.)*
5. **The material-settings intent** per master (coverage · shading model · two-sided · refraction).
6. **The opacity floor** (`MIN_TRANSMISSIVE_OPACITY = 0.05`) as a normative part of the translucent contract.

**Where each target's masters are built** *(2026-09-30)*: Blender's in `blender/masters/build_masters.py` (Phase05); **Unreal's here too**, in `unreal/MatterRuntime/Scripts/build_masters.py` (Phase06: Epic's Substrate OpenPBR function plus this spec's network, one builder for all 8, parameter names the article's; **revised 2026-11-13, Phase30:** Opaque, TwoLayer, Masked and Emissive are Substrate's own slabs under one coat instead of the function, the network unchanged, and fit Substrate's default 80 bytes a pixel). Studio adopts the Unreal ones ([PlatformDependencies](../../Planning/PlatformDependencies.md) P20, open); the parity rig's Unreal column renders them today.

The per-master **author-tier** carriers (the values that make each master *be* that master) are tabled in [LCDSchema §Author tier](../Contract/LCDSchema.md); the Creator-adjustable vocabulary stays **FROZEN and unchanged**. *(Evolved additively three times: `overlay3_density`, 2026-09-25; `overlay1_color`…`overlay3_color`, 2026-10-01, Phase10; `transmission_color`, `emission_color` and `emission_luminance`, 2026-10-05, Phase12. No existing name, type or range moved.)* Each master has a real, Creator-selectable example article in this repo (table [above](#v1-baseline--7-masters--1-system-material)).

## History

- 2026-06 — the v1 baseline of 7 masters plus the system missing-material was chosen, replacing an earlier 5-master set; TranslucentThick (justified by Diamond) and Subsurface (justified by Marble) were the additions.
- 2026-07 — TwoLayer was retained as a distinct master by product decision, and the planned collapse-to-6 cost spike was waived.
- 2026-07 — the first TwoLayer master implementation was built as a clearcoat over a single surface. It could not render rust or peeling paint, so it was ruled a defect and TwoLayer was specified as two real opaque layers.
- 2026-07 — the assembler, lacking a written maskset channel contract, invented one and mixed maskset and overlay bitmaps over base colour. A "did the pixels change?" check passed on that bug. The fix wrote the channel contract and the modulator rule down.
- 2026-07 — overlays had been annotated as sRGB albedo in the render-role table. That was corrected: overlays and masksets are data, loaded linear.
- 2026-07 — the TwoLayer master was found unreachable: no class and no name exception routed to it. The `rust` name exception was added.
- 2026-07 — no spec owned the masters' material settings. A refractive master shipped with refraction off, and the Masked master shipped one-sided; the one-sided master was caught by eye after every headless gate had passed. The settings table was written so the settings have something to be held against.
- 2026-07 — Diamond, authored with an honest `transmission = 1.0`, rendered as a black/clear mirror with dead roughness because opacity went to zero. The opacity floor was added to the translucent masters, not to the article.
- 2026-07 — all seven masters were shown rendering their defining behaviour in a consumer, each with a real Creator-selectable example article.
- 2026-09-23 — master resolution changed from class routing with name exceptions to "the article declares its master; the class is a typical default" (lead). A master is the structure for a type of material. Class routing would have made ordinary fabrics Masked, and full coverage would have needed dozens of exceptions. No master was added or changed.
- 2026-09-24 — translucent roughness parity was measured in a consumer (IMRSV #88 RD-8) and accepted on eyes-on: roughness visibly frosts Glass and Diamond in both a stock USD viewer and Unreal, in the same direction. The translucent rows and settings notes now say so.
- 2026-09-27 — the articles' normal was found combined in the wrong space (Phase05 step 5.3): the assembler added the overlay bumps and the layer-2 blend to the world-space output of MaterialX's `normalmap`, and its flat fallback became a fixed world +Z normal, so three articles shaded as one flat colour. The assembler now combines in tangent space and converts once; eight articles were re-assembled in place (`v01` kept) and the pilot is re-frozen at the Phase05 close. The overlay formula gained the word "tangent".
- 2026-09-28 — the **`Hair`** master was added (Phase08 step 8.1), the first since the v1 baseline. The IMRSV platform found Masked hair cards read as plastic in Unreal, which met L2's condition for a dedicated master. It is **settings-only**: Masked's graph with a hair shading model, so its articles stay `open_pbr_surface` (Decision of record 1) and a stock USD viewer or Blender renders them as Masked. The Chiang hair BSDF was not taken, because it would have been the first non-OpenPBR article. `Hair_Natural` is its first article; `Hair_DarkBrown` stays on Masked, so a consumer that does not know the token yet loses nothing.
- 2026-09-28 — **`Hair` reworked** (Phase08 8.1, before any push or release): settings-only rendered as *"a thick solid"* everywhere but Unreal (the lead, in Blender). Hair now has its own graph: **soft coverage** (the cut-out map unthresholded; `opacity_cutoff` is Masked's alone) and **thin-walled translucency** (`geometry_thin_walled`, `subsurface_weight`, forward `subsurface_scatter_anisotropy`, `subsurface_color` connected to the tinted base). The settings row's coverage becomes *masked, dithered*. Marked **interim**; card maps and strands are the real fix (research H4/H5).
- 2026-09-30 — **Hair takes its hairstyle's picture and goes matte** (Phase09 9.1): `base_color_map` (LCDSchema) shades the light article, and `specular_weight = 0` on the article removes the sheet-like shine (the lead at click 1). The mesh's picture is recorded as outside the modulator rule. Strands stay *planned* (MAP-RD4).
- 2026-09-30 — **The `Eye` master tried and not built** (Phase09 9.3, RD-P09-7): Unreal's eye shading does not fit MakeHuman's plain eyeball (U12). `Eye_Natural` is on **Subsurface**, whose colour and scatter colour both follow the eye's picture in every renderer. The `Eye` token is recorded **(planned)** under §Master tokens, not added. The Unreal masters Opaque, Masked, Hair and Subsurface take `base_color_map` as their own input (`unreal-runtime-v2`).
- 2026-10-01 — **Dust shows its colour** (Phase10): a colourless dust only roughened the surface and could not be seen on a rough article (Phase05 F11). OpenPBR's fuzz, which its specification describes for dust grains, was measured first and barely moved the picture face-on. So an overlay may be a **deposit** with a declared colour, `overlayN_color` (a new Creator port, additive), that **covers** the surface: the base colour goes to it, and metal, transmission, subsurface, coat and fuzz go to none, by the overlay's effect. The modulator rule is refined, not dropped: packed channels still never become colour. Built in the assembler, Blender's masters (v8) and **Unreal's, `unreal-runtime-v3`** *(shipped 2026-10-01, Phase10 10.4; was "planned")*: per slot the parameters `overlayN_color` and `overlayN_deposit` (0 unless the article declares a deposit), the cover after the tint and the mesh's picture, and metalness and the pass-through weights multiplied by what the cover leaves.
- 2026-10-05 — **A thin-walled article does not deflect the view, written down.** The IMRSV platform found that its Unreal app bent thin glass like a solid, visible only on a flat face seen from the side, and that it conformed to this spec in doing so: the settings table gave both see-through masters "index of refraction", and `LCDSchema` named `geometry_thin_walled` at the producer only. The TranslucentThin cell is now "no deflection", and the rule is stated for every consumer. No article, master or tool changed. Whether the library's own Unreal masters follow the rule is open (research `261005_R_PlatformThinGlassAsks.md`; `PlatformDependencies.md` M6).
- 2026-10-05 — **The see-through colour is a Creator's to set** (Phase12, closed 2026-10-05): `transmission_color` became a Creator port on the two see-through masters ([LCDSchema](../Contract/LCDSchema.md) §Creator subset), where it had been fixed by the author on the article. No master was added. Blender's see-through masters take the port on a socket of the same name (v9), and the **solid** master works its absorption out from that socket and the article's depth inside the group (v10, step 12.3); until then the loader summed it once at load, so the colour could not move. The library's Unreal masters already carried the parameter (`unreal-runtime-v3`, unchanged). **A light's colour and brightness followed** *(step 12.4, the same day; was "planned")*: `emission_color` and `emission_luminance` on Emissive, on sockets of the same names in Blender (v11), and on the parameters the library's Unreal Emissive master already had. Every article on the two see-through masters and on Emissive declares its ports since step 12.5. **Known on the library's Unreal masters, both older than the phase:** a solid shows its see-through colour faintly and does not deepen it with thickness, and an emissive's lit level follows the light's colour (Learnings Unreal U13 and U4; `PlatformDependencies.md` M6 and P23).
- 2026-10-11 — **Blender follows the Two-sided column.** IMRSV's asset tooling built a prop whose back-facing triangles passed every check and went missing in Studio; Blender had drawn both sides of every library material, and its exports said `doubleSided = 1` on one-sided masters. The loader now sets *Backface Culling* by master (§Material-settings intent). No master changed.
- 2026-11-04 — **The rough blur may be dropped in headset pass-through.** In IMRSV's Studio, with the headset showing the real room wherever the frame is see-through, the house's windows showed the room faintly, like a reflection. The cause is Unreal 5.8's rough-refraction pass, which writes "see-through" alpha over every see-through article (Learnings Unreal U18). The lead ruled that a consumer may turn the blur off in that mode until a fix keeps it (the note under the rough-transmission rule; research `261104_R_GlassInPassThrough.md`). No master changed.
- 2026-11-09 — **The two-sided note overstated Unreal's limit.** IMRSV's ask that every master dissolve a part-present object assumed that an instance cannot change its master's blend mode, as this note says of two-sidedness. Unreal 5.8's source shows that an instance asset can override both, compiled when the instance is built. A dated `Drift` note was added to the two-sided bullet, and the trade itself is unchanged (research `261105_R_PlatformObjectOpacityAsks.md` F-POA-2). No master changed.
- 2026-11-09 — **Every master dissolves an object part-present** (Phase29). IMRSV keys an object's opacity on its timeline, and a see-through fade showed a character's insides and turned it to glass. The rule is a dissolve against Hair's 4 × 4 threshold, read from `object_fade` (Custom Primitive Data slot 0), in every master's own blend mode, with a masked instance for each solid master (§Object fade). At 0 every master draws as before. Built in the library's Unreal masters; Storm and Blender are unchanged.
- 2026-11-10 — **The fade's threshold is blue-noise grain, moving every frame on a view that averages** (Phase29 29.3). Seen in the platform's app, the 4 × 4 dissolve read as a moiré under TSR and stepped in the headset; the lead ruled a blue-noise threshold and an even fade under TSR (`261109_R_PlatformObjectFadeLookAsks.md`). The value contract is unchanged (§Object fade).
- 2026-12-11 — the **`HairStrand`** master was added (Phase32), beside `Hair`, which stays for cards: Unreal draws strands only with a material on its own hair shading. Additive. Settings, built-in root and per-hair variation, and the fade's one exception are in the tables above.
- 2026-12-14 — the **`Skin`** master was added (Phase35, RD-P35-2), beside `Subsurface`, which is not changed and stays the stones', the eyes', the mouth's and the nails'. In Unreal it is `M_Matter_Skin`, one slab naming the Subsurface Profile `SSP_Matter_Skin` (the skins' colour ratio `1, 0.351, 0.226`; half of the light left un-blurred, so pores stay; the reach the article's own, per pixel, with the scatter map's multiplier), with the masked instance `MI_Matter_Skin_Fading`. The profile holds one colour ratio and one un-blurred share: an article's `subsurface_radius_scale` and scatter anisotropy are not drawn by this master in Unreal. **Todo (2026-12-14):** what a skin's maker sets, and a second profile for the skins that state `1, 0.373, 0.185` (a second built instance naming its own profile, chosen by a name the article states), wait on the platform's numbers. ~~**The skin articles still declare `Subsurface` (2026-12-14):** they move to `Skin` once the platform's app draws the token.~~ **The seven skins declare `Skin`** (the same day, once the platform's app drew the token). Additive.
