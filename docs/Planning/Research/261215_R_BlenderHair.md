# Research — Finding and shading Matter hair in Blender

**2026-12-15 · BHA · Asset Browser and strand materials.** I read “Blender library” as the Matter Library registered in Blender's Asset Browser. [The surface shader question](261215_R_BlenderOpenPBR.md) is separate.

> in Blenders new release that are starting with built in support for OpenPBR - Should we serioucly reconsdiere how we support materials for Blender? Also - I don't think our hair materials have made it into the Blender liberary which might be worth adding becuase our looks are differenet.

## Current picture

- **Yes, the hair is already in the Blender library.** A fresh Asset Browser showed all nine materials. Their catalog is **Character → Humanoid → Hair**. Select **Matter Library** and search `HairStrand` for the seven strand colours. `HairStrand_Natural` is the pale one for tinting.
- **The pictures hide the difference.** The Browser shows spheres, even for strands. Give the strand entries previews on a real lock of hair and say which materials are for curves or cards.
- **The shading difference is real too.** The strand articles reach Blender with their colours and controls. Blender's current master lacks Unreal's fibre shading, darker roots and per-hair variation. Test a Cycles hair shader behind the existing controls, with a working EEVEE preview. No new colour articles are needed.

## Pass 1 — Is anything missing from the library?

This answers whether to add articles or repair how they are presented. I compared the [hair folder](../../../MatterLibrary/materials/character/humanoid/hair/), [catalog](../../../blender/asset_library/blender_assets.cats.txt), [generator](../../../tools/generators/gen_asset_library.py) and the committed `blender/asset_library/MatterLibrary.blend` at `aea43dd`. [Phase32](../Phases/Complete/Phase32_StrandHair.md) added the seven at `5f232f3`. The file checked was last rebuilt at `7b02650`.

**F-BHA-1.** The [structure check](../../../tools/conformance/verify_asset_library.py) passed for 124 selectable articles in Blender 5.2.2 LTS. Loading assets only and resolving each hair's actual catalog ID gave the same nine identities as the source folder. The table omits the common `_Clean_Base_s001_v01` suffix.

| Asset names | Master in the file | Use |
|---|---|---|
| `HairStrand_Natural`, `HairStrand_Black`, `HairStrand_DarkBrown`, `HairStrand_Brown`, `HairStrand_Auburn`, `HairStrand_Blonde`, `HairStrand_Grey` | `ML_HairStrand` · draft | Real curves. Natural takes the widest range of tints. |
| `Hair_Natural` | `ML_Hair` · candidate | Softly covered cards with light through them. The hairstyle supplies the cut-out and can supply its strand picture. |
| `Hair_DarkBrown` | `ML_Masked` · candidate | Older masked cards. |

**F-BHA-2.** On the machine with Unreal the saved Blender 5.2 preferences named the current library folder. The most recent local Matter index I found was dated November 20 and listed only the two card materials. An older one listed neither. The file on disk was newer. A fresh, isolated Browser indexed all nine and a search for `Hair` showed nine spheres. This offers an explanation for a missing entry in an older view. It cannot establish what was on someone's screen. Blender normally [updates its index](https://docs.blender.org/manual/en/5.2/files/asset_libraries/introduction.html). [Refresh Asset Library](https://docs.blender.org/manual/en/5.3/editors/asset_browser.html) is `R` over the Browser. The check left the existing indexes, preferences and library unchanged.

**F-BHA-3.** The generator requests Blender's automatic preview and describes materials as mesh assignments. It does not use the [thumbnail scene's lock](../../../tools/thumbnails/subjects_blender.py). I opened the DarkBrown showcase picture and saw a hanging lock with individual ends and a band of reflected light. The Browser sphere cannot show those features. Changing its preview alone would still leave the rendered material unchanged.

All seven local lock records had `card` and `close` views. Here `card` names a thumbnail view of real curves. [The snapshot check](../../../tools/releases/build_snapshot.py) rejected each record on the masters hash. It matched the scripts at `7b02650`. [The hash](../../../tools/thumbnails/showcase.py) covers every Blender master script, including the later skin changes (`174c46d` and `524fdff`). This is separate from the Browser index. Use fresh lock pictures of the chosen shading when generating previews. Preserve the ability to build the library without an existing local thumbnail cache.

## Pass 2 — Do the different looks reach Blender?

This determines whether a presentation change alone would suffice.

- **F-BHA-4.** I appended each strand asset in turn to the same 14,000-curve lock from `subjects_blender.lock`. Each retained its exact identity. The exporter's material reader found no edits at rest and both edits after changing `base_color_tint` and `roughness_bias`. Each went through ordinary `ShaderNodeBsdfPrincipled`. [The builder](../../../blender/masters/build_masters.py) gives `HairStrand` the same core as Opaque. There was no hair shader or Curves Info in the saved master. [Phase32's scope](../Phases/Complete/Phase32_StrandHair.md#not-now) deliberately deferred the dedicated Blender shader.
- **F-BHA-5.** [The Unreal master](../../../unreal/MatterRuntime/Scripts/build_masters.py) uses `build_strand` to vary root shade, warmth, brightness and roughness along or between hairs, then uses a hair BSDF. [DarkBrown's article](../../../MatterLibrary/materials/character/humanoid/hair/HairStrand_DarkBrown_Clean_Base_s001_v01.mtlx) supplies the base colour, tint multiply and clamped roughness. The renderer supplies the fibre response. Switching ordinary surfaces to OpenPBR would leave that assignment for Blender to solve.
- **F-BHA-6.** A curves-only selection was rejected by [the Matter exporter](../../../blender/addons/imrsv_lcd_export/__init__.py) with “no mesh objects selected”. Its [v1 profile](../../specs/Contract/CreatorAssetProfile.md) specifies meshes and UVs. This limits Matter export of a groom even where local assignment works. The check covered the curves-only case. Mixed selection, stock USD export and downstream grooming were outside it.

## Pass 3 — Which Blender treatment is worth trying?

This asks whether the existing colours can drive a better strand look without waiting for a surface release.

**F-BHA-7.** [Principled Hair](https://docs.blender.org/manual/en/5.3/render/shader_nodes/shader/hair_principled.html) accepts direct colour in Cycles. [Curves Info](https://docs.blender.org/manual/en/5.3/render/shader_nodes/input/hair_info.html) supplies the position from root to tip and a random value per curve. [EEVEE](https://docs.blender.org/manual/en/5.3/render/eevee/limitations/nodes_support.html) lists Principled Hair as unsupported. [Material Output targets](https://docs.blender.org/manual/en/5.3/render/shader_nodes/output/material.html) let one material drive separate shaders for the two engines.

**Candidate.** Keep one editable set of controls and one identity. Feed the tinted colour and biased roughness into Cycles' hair model. Use Intercept for root shade and Random for restrained variation. Keep a Principled surface output for EEVEE and check Material Preview separately. Leave the card materials on their own coverage paths. Their [mesh maps](../../specs/Contract/LCDSchema.md#cut-out-map-the-meshs-supplied-at-binding) still need to be supplied at binding.

**Why test first.** [An earlier experiment](261211_R_SkinAndHairOnTheNewBody.md#pass-3--strand-hair-the-librarys-reading-of-str) reported dark brown reading blonde. [Its probe](261211_R_SkinAndHairOnTheNewBody_probe.py) used its own colour ramp. Direct colour is converted to absorption in Principled Hair. That earlier result raises a calibration question. It did not test the saved DarkBrown article.

Compare the current and candidate shaders on the same lock, with fixed camera, strand widths, lighting, exposure and colour management. Start with DarkBrown, pale Natural and Natural tinted to DarkBrown. Check whether the two browns still agree, the roots have depth and a soft band of light crosses the lock. Check roughness in both directions, the full colour range and the card controls before choosing. Inspect the Browser previews at tile size. A Blender comparison answers the Blender question only. It cannot judge Studio's appearance.

## Reproduction

The following checks use an official Blender 5.2.2 from the repository root. Start a clean offline process for each, with `HOME`, `XDG_CACHE_HOME`, `XDG_CONFIG_HOME` and `TMPDIR` set to an empty disposable directory on disk. Keep the project files read-only. The headless checks and the Browser used separate temporary directories, removed on exit. No file was saved back to the library.

1. Run `blender -b --factory-startup --offline-mode --disable-autoexec blender/asset_library/MatterLibrary.blend --python tools/conformance/verify_asset_library.py`. Inspect the final verdict. This checks structure. It does not check the shading model or displayed pixels.
2. Run the following in a separate `blender -b --factory-startup --offline-mode --disable-autoexec -t 2 --python-exit-code 1` process with the block as `--python-expr`. The only possible USD output is in the disposable home.

<details>
<summary>Asset membership, assignment, shader inspection and curves-only export</summary>

```python
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import bpy
root = Path.cwd()
sys.path[:0] = [str(root / p) for p in ("tools/thumbnails", "blender/addons")]
import subjects_blender, imrsv_lcd_export as addon
library = root / "blender/asset_library/MatterLibrary.blend"
cats = {l.split(":")[0]: l.split(":")[1] for l in
        library.with_name("blender_assets.cats.txt").read_text().splitlines() if l.count(":") == 2 and not l.startswith("#")}
expected = {p.stem for p in (root / "MatterLibrary/materials/character/humanoid/hair").glob("*.mtlx")}
with bpy.data.libraries.load(str(library), assets_only=True, link=False) as (src, dst):
    names = {n for n in src.materials if n.startswith(("Hair_", "HairStrand_"))}
    print("assets", len(src.materials), "hair", len(names), "missing", expected - names, "extra", names - expected)
    assert names == expected and names
    dst.materials = sorted(names)
hair = subjects_blender.lock(1, {})[0][0]
bpy.ops.object.select_all(action="DESELECT")
hair.select_set(True)
bpy.context.view_layer.objects.active = hair
print("lock", hair.type, len(hair.data.curves), "selected meshes", addon._selected_mesh_objects())
print("shader types", [n for n in dir(bpy.types) if n.startswith("ShaderNodeBsdf") and ("Principled" in n or "Open" in n)])
for m in dst.materials:
    a = m.asset_data
    path = cats[a.catalog_id]
    assert path == "Character/Humanoid/Hair" and m["imrsv_matter_identity"] == m.name
    g, = [n for n in m.node_tree.nodes if n.type == "GROUP"]
    master, = [n for n in g.node_tree.nodes if n.type == "GROUP" and n.node_tree.name == "ML_" + m["ml_master"]]
    shaders = sorted(n.bl_idname for n in master.node_tree.nodes if "Bsdf" in n.bl_idname or "Hair" in n.bl_idname)
    print(m.name, path, master.node_tree.name, shaders, list(g.inputs.keys()), [t.name for t in a.tags], tuple(m.preview.image_size) if m.preview else None)
    if m.name.startswith("HairStrand_"):
        assert not addon._lcd_value_from_material(m)
        hair.data.materials.clear()
        hair.data.materials.append(m)
        assert hair.active_material == m
        g.inputs["base_color_tint"].default_value = (.5, .25, .75, 1)
        g.inputs["roughness_bias"].default_value = .125
        edits = addon._lcd_value_from_material(m)
        print("  base", tuple(round(v, 4) for v in master.inputs["Base Color"].default_value[:3]), "edits", edits)
        assert set(edits) == {"base_color_tint", "roughness_bias"}
print("curves only", addon.export_lcd_usd(str(Path.home() / "curves.usda")))
print("checked")
```

</details>

3. For a fresh index, register `blender/asset_library` as **Matter Library** in a clean session. Search `Hair` across all catalogs. Compare the entries in `*MatterLibrary.blend.index.json` under the new cache with the source names. To reproduce the visual check on Linux use a private X display, no inherited Wayland display, a disposable home and runtime directory, software OpenGL, and `xvfb-run -a -s '-screen 0 1280x900x24' blender --factory-startup --offline-mode --disable-autoexec --gpu-backend opengl -noaudio -t 2 --python-exit-code 1` with the following expression. Blender's internal screenshot was black on this virtual display, so the successful check captured the private X screen with ImageMagick.

<details>
<summary>Browser check for an isolated virtual display only</summary>

```python
import bpy, os, traceback
from pathlib import Path
assert not os.getenv("WAYLAND_DISPLAY")
print("virtual display", os.getenv("DISPLAY"), "home", Path.home(), flush=True)
library = Path.cwd() / "blender/asset_library"
bpy.context.preferences.view.show_splash = False
bpy.ops.preferences.asset_library_add(directory=str(library))
lib = bpy.context.preferences.filepaths.asset_libraries[-1]
lib.name = "Matter Library"
lib.import_method = 'APPEND'
area = max(bpy.context.window_manager.windows[0].screen.areas, key=lambda a: a.width * a.height)
area.ui_type = "ASSETS"
def search():
    p = area.spaces.active.params
    if not p:
        return 0.3
    p.asset_library_reference = lib.name
    p.filter_search = "Hair"
    area.tag_redraw()
def inspect():
    try:
        print("search", area.spaces.active.params.asset_library_reference, area.spaces.active.params.filter_search, flush=True)
        import subprocess
        subprocess.run(["/usr/bin/import", "-window", "root", str(Path.home() / "browser.png")], check=True)
    finally:
        bpy.ops.wm.quit_blender()
bpy.app.timers.register(search, first_interval=0.8)
bpy.app.timers.register(inspect, first_interval=5.0)
```

</details>

4. With the project environment and local thumbnail records present, call `build_snapshot.thumbnail_pictures` on each hair folder as below. This reads records without building or publishing. Missing records give an empty list. Compare `masters_sha256` in each `record.json` with `showcase.masters_hash()`. To reproduce the earlier hash use the sorted `blender/masters/*.py` filenames and file bytes from `7b02650` with the same `showcase._sha` algorithm.

```python
from pathlib import Path
import sys
sys.path.insert(0,str(Path('tools/releases').resolve()))
import build_snapshot as b
from PIL import Image
for p in sorted(Path('MatterLibrary/materials/character/humanoid/hair').glob('HairStrand_*.mtlx')):
 try:
  pics=b.thumbnail_pictures(b.THUMBS/p.stem,p,b.jobmod.Article.read(p).textures.values())
  print(p.stem,[(v,Image.open(f).size,r['subject'],b.renderer_label(r)) for v,f,r in pics])
 except b.Stale as e: print(e)
```

## Resolved

No new lead ruling. [Phase32 D1–D4](../Phases/Complete/Phase32_StrandHair.md#decisions-that-bind) and the [shared controls](../../specs/Contract/LCDSchema.md) remain the starting point.

## Status

- **Captured** on 2026-12-15 in passes 1–3. Membership, presentation, assignment and the export boundary were checked. No new shader, preview or export support was installed.
- **Q-BHA-1 [open]** Does a dedicated Cycles shader preserve the colour range and tint response while improving the fibre look? No candidate render was judged here.
- **Q-BHA-2 [open]** Is exporting the groom itself part of the desired Blender workflow? This would extend the mesh profile and can be decided separately.
- **▶ Next** for this question is a disposable hair comparison on the existing lock. Use the result to decide which look to show in the Browser.
