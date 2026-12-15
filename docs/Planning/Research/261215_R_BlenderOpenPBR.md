# Research — Where native OpenPBR helps Blender users

**2026-12-15 · BOP · Assessment of the Blender Asset-Browser library and Creator export.** The hair question has [its own evidence and recommendation](261215_R_BlenderHair.md).

> in Blenders new release that are starting with built in support for OpenPBR - Should we serioucly reconsdiere how we support materials for Blender? Also - I don't think our hair materials have made it into the Blender liberary which might be worth adding becuase our looks are differenet.

## Current picture

- **Yes. Test the dedicated OpenPBR shader inside the Blender masters. Keep the MaterialX articles, the Asset Browser, the Creator controls and the Matter exporter.** The likely win is more faithful light response with less maths to maintain. A better result still needs a render comparison.
- **Timing matters.** Blender 5.3 improved Principled. The dedicated node is in 5.4 alpha as of this check. Keep the working library available to users of earlier versions while evaluating a separately generated library for the new node.
- **There is a useful change in 5.3 already.** Blender can offer a remote asset library as an extension and select assets by Blender version. That gives [Blender from a Release](../Roadmap.md#blender-from-a-release--research) a distribution option independent of the shader experiment.

## Pass 1 — What can we rely on in a release?

This answers the release premise and determines whether the shared library can switch today. I checked the release and the development tree separately on 2026-12-15.

| Evidence | Implication |
|---|---|
| [Blender 5.3 announcement](https://www.blender.org/download/releases/5-3/) and [5.3.0 shader registration](https://github.com/blender/blender/blob/v5.3.0/source/blender/nodes/shader/node_shader_register.cc#L23-L53) | **F-BOP-1.** Cycles adds dispersion and transmission anisotropy to Principled. The OpenPBR reference there concerns dispersion. The release registers Principled and has no separate OpenPBR BSDF in that list. |
| [Blender's project scope](https://projects.blender.org/blender/blender/issues/156437), [November 26 merge](https://github.com/blender/blender/commit/84f9fcc3011a199c755ee39d0a09106475666ee7), [December 15 version](https://github.com/blender/blender/blob/fb900cca164cc7fbd6b50305f1e4a86a9627b09c/source/blender/blenkernel/BKE_blender_version.h#L25-L29) and [registration](https://github.com/blender/blender/blob/fb900cca164cc7fbd6b50305f1e4a86a9627b09c/source/blender/nodes/shader/node_shader_register.cc#L34-L35) | **F-BOP-2.** The 5.4 alpha source registers both shaders. The merge targets OpenPBR Surface 1.1.2 and describes Cycles as complete. Its EEVEE gaps at merge included roughness anisotropy, transmission depth, scatter and dispersion, non-thin subsurface anisotropy and thin film. Recheck by renderer in the build under test. |
| [USD manual](https://docs.blender.org/manual/en/5.3/files/import_export/usd.html), [5.3 Principled export](https://github.com/blender/blender/blob/v5.3.0/source/blender/nodes/shader/nodes/node_shader_bsdf_principled.cc#L771-L799), [new node's MaterialX mapping](https://github.com/blender/blender/commit/026050b9e9) and [December USD material reader](https://github.com/blender/blender/blob/fb900cca164cc7fbd6b50305f1e4a86a9627b09c/source/blender/io/usd/intern/usd_reader_material.cc#L459-L489) | **F-BOP-3.** Blender can generate a MaterialX network on USD export. The inspected import path still recognises `UsdPreviewSurface` and creates Principled. Neither operation demonstrates that opening a Matter `.mtlx` restores its nodegraph, metadata, edits and bindings. Treat direct import as unproven until an actual article survives the trip. |

The distinction is visible in [Glass Green](../../../MatterLibrary/materials/engineered/glass/Glass_Green_Clean_Base_s01_v01.mtlx). Its transmission colour is an exposed control, and its transmission weight comes through a deposit mask. The BSDF uses the results. It does not decide which parts of the pane are dusty or which colour the Creator changed.

## Pass 2 — Where would a switch earn its keep?

This answers how much of the Blender bridge to reconsider. The local checkout at `aea43dd` was current with the fetched main branch and had one unrelated local commit. The relevant code and articles matched `184033a`. I compared the [article reader](../../../blender/masters/article.py), [master builder](../../../blender/masters/build_masters.py), [loader](../../../blender/masters/load_article.py) and [new shader inputs](https://github.com/blender/blender/blob/fb900cca164cc7fbd6b50305f1e4a86a9627b09c/source/blender/nodes/shader/nodes/node_shader_bsdf_open_pbr.cc#L31-L381).

**F-BOP-4.** I checked all 124 selectable articles for positive values before Creator edits. The rows overlap. The counts show where a comparison is useful. They cannot predict which shader will look better.

| Property | Articles | What to compare on the same geometry, camera and light |
|---|---:|---|
| Coat | 18 | `Paint_Gloss` and `Porcelain_Glazed`. Our group darkens the colour under a coat but leaves the underlying reflection untreated. Try native Coat Darkening without applying the correction twice. |
| Roughness anisotropy | 5 | `Aluminium_Brushed` and `Satin_Natural`. Remove the Principled conversion for the trial. Check highlight direction against the UV tangent and width as roughness changes. |
| Transmission | 9 | `Glass_Green` on a pane and `Diamond_Brilliant` on a closed solid. Check straight-through versus bent views, tint and absorption over different thicknesses. Avoid doubling the existing volume absorption. |
| Subsurface | 29 | `Marble_Veined` has partial scatter. Test separate base and scatter colours, radius units and detail. Preserve the existing skin comparison as a separate check. |
| Fuzz | 16 | `Velvet_Natural` with and without dust. Compare grazing light to the current Sheen approximation. |
| Dispersion scale | 0 | No existing article supplies this feature. Enabling it on a gem would require an authoring decision. |

**F-BOP-5.** The group around the shader has a second job. It records the Creator's changes. [The architecture](../../specs/_Architecture.md#design-principles) puts appearance in each renderer's master and keeps the meaning of controls common. [The exporter](../../../blender/addons/imrsv_lcd_export/__init__.py) compares each `MatterLCD_` instance with that article's interface defaults. [The USD writer](../../../blender/addons/imrsv_lcd_export/lcd_usd_edit.py) writes the exact identity, reference and edits. The [Creator profile](../../specs/Contract/CreatorAssetProfile.md) also covers independent instances, UVs and portable payloads. A bare shader swap at the material's top level would lose the edit interface.

**Recommendation.** Compare native and current shading at the end of the same graph. Keep placement, texture interpretation, tint multiply, clamped bias, wear, makeup and masks upstream. Include `Rust_OnSteel` as a two-layer control and an ordinary matte surface as a regression check. Test Cycles, EEVEE and Material Preview separately. A gain in Cycles can coexist with an EEVEE fallback via [targeted material outputs](https://docs.blender.org/manual/en/5.3/render/shader_nodes/output/material.html).

Adopt a change only where it improves the intended look or removes a demonstrated approximation without a regression. Check the direction of each control, then export an untouched mesh and two independently edited copies in both forms. Require the same identities, texture resolution, no unsolicited overrides and only the intended changes on each copy. Pixel distance across engines is diagnostic under the project's parity rule.

## Pass 3 — How could different Blender versions use the same articles?

This tests whether adopting the node would require moving every user at once.

- **F-BOP-6.** [Blender 5.3 asset release notes](https://developer.blender.org/docs/release_notes/5.3/assets/) describe version-specific replacements in **online** listings and extensions referencing remote libraries. The [extension manual](https://docs.blender.org/manual/en/5.3/advanced/extensions/asset_libraries.html) describes on-demand delivery. A versioned derived asset could keep the same Matter identity and match the user's Blender. Local folders do not gain that routing from a filename alone. Check offline use, texture paths, library version selection and the separately installed exporter before choosing distribution.
- **F-BOP-7.** [R6](260923_R_StandaloneSetup.md#resolved--lead-decisions-2026-09-23) targets Blender 5.1+. [Blender 5.2](https://developer.blender.org/docs/release_notes/5.2/rendering/) added the Thin Wall socket that the current builder accesses directly. The tracked library was saved by 5.2. Registering the add-on in 5.1 proves less than generating, opening and exporting the glass articles there. Keep the stated target and check this separately before claiming coverage. A 5.4-only file would compound the risk.

## Pass 4 — Hair

The question about the Blender library depends on what the Asset Browser actually displays. [Blender hair](261215_R_BlenderHair.md) owns that check and the choice of shader for strands.

## Reproduction

Run in the repository root with `python3 -IB`. These are overlapping counts of author values read from the selectable set. The file search `rg -n dispersion MatterLibrary/materials` also returned no match.

```python
import sys
from pathlib import Path
from collections import Counter
sys.path[:0] = ["tools/converters", "blender/masters"]
import working_tree, article
items = [article.read(a["mtlx"]) for a in working_tree.articles() if a["creator_selectable"]]
print(len(items), Counter(a.master for a in items))
for key in ("coat_weight", "fuzz_weight", "specular_roughness_anisotropy",
            "transmission_weight", "subsurface_weight", "transmission_dispersion_scale"):
    active = [a for a in items if a.shader.get(key, [0])[0] > 0]
    print(key, len(active), Counter(a.master for a in active), [a.name for a in active][:6])
```

For the version check compare `source/blender/nodes/shader/node_shader_register.cc` and `source/blender/io/usd/intern/usd_reader_material.cc` at the two linked revisions. The local probe used Blender 5.2.2 LTS. The 5.3 and 5.4 checks were source and documentation reads. Two parallel public-source searches supplied leads for shader support and interchange. The unused leads stayed in the transcript.

## Resolved

No new lead ruling. The single MaterialX source, R6 and the shared Creator vocabulary stand.

## Status

- **Captured** on 2026-12-15 in passes 1–4. Parked with a recommendation. No migration, release, minimum-version change or phase selected.
- **Q-BOP-1 [open]** Which native materials improve in Cycles while staying usable in Material Preview and retaining the same exported edits?
- **Q-BOP-2 [open]** Which generated file and distribution choices cover the supported Blender versions? The baseline 5.1 check is outstanding.
- **▶ Next** for this question is a disposable same-scene comparison on a build that registers the node, beginning with coated paint, brushed aluminium and glass. A Blender release or development build with the feature can answer Q-BOP-1.
