# Research spike — Bands across long hair

**LHB · 2026-12-15 · Diagnostic.** Part of [Materials in use](261215_R_MaterialsInUse.md), which holds the opening request. The lead saw a repeating pattern during long hairstyle tests. Would changing a Matter texture remove it?

## Current picture

- **No evidence for a repeating texture.** I found bright horizontal bands across a tied tail and a similar abrupt change at cheek height on a bob in saved Studio views. These match the description. I cannot identify the exact frame the lead saw or say that short hair is clear.
- **Update · 2026-12-16** · [Phase36, F-P36-10](../Phases/Complete/Phase36_HairThatReadsAsHair.md#execution--2026-12-16) verified that Studio's fixed hair shadow grid cleared the bands. The article, master and supplied hair stayed the same.

## Pass 1 — Could the library be tiling something? (2026-12-15)

**Decision affected** — repaint an article, change the strand master or test the drawing of the same bundle.

**F-LHB-1.** The saved bindings identify `M_Matter_HairStrand` in Studio and the Natural strand article in the comparison. At Matter `aea43dd`, [Natural](../../../MatterLibrary/materials/character/humanoid/hair/HairStrand_Natural_Clean_Base_s001_v01.mtlx) has a constant colour (0.78, 0.68, 0.52) and roughness 0.3. None of the [seven HairStrand articles](../../../MatterLibrary/materials/character/humanoid/hair/) names a texture. [Unreal's build_strand](../../../unreal/MatterRuntime/Scripts/build_masters.py) darkens and warms the root once, using `saturate(U / root_length)` with a default length of 0.6. Its fractional arithmetic varies colour and gloss by **Seed**, one value per hair. There is no periodic function of distance down the hair in this graph. An imported U that resets along a strand could still repeat the ramp. The compiled graph and internal U of the captured draw were not read back.

[Blender's strand material](../../../blender/masters/build_masters.py) uses plain Principled. Its rendering is a useful control for the same shape, with different lighting and shading. The [brow grid](https://github.com/Imrsv-tools/Matter-Library/issues/11) is a different mechanism, a card using the Hair master's ordered cut-out ([Phase34](../Phases/Complete/Phase34_KnownGoodMaterialsOnTheNewBody.md), F-P34-19).

## Pass 2 — Do the bands coincide with breaks in the supplied hair? (2026-12-15)

**Decision affected** — send the cut back for reshaping or keep it as a test case.

**F-LHB-2.** I inspected existing local renders on the machine with Unreal and measured the following strips. Each row compares the same view and hair within that case. I picked areas by eye, then found the steepest drop in the main Studio capture within each window. Drop is the mean of the eight rows above minus the eight below, averaging encoded RGB on a 0–255 scale. Positive means darker below. The final image column lets Blender find its *own* steepest drop in the window, allowing for displaced features. This measures a visible transition, neither linear radiance nor the frequency of a periodic signal.

| Hair and view | Row | Studio | Other Studio capture at row | Blender at row | Blender maximum | Strands crossing both sides | Of those, past 0.6 on both sides |
|---|---:|---:|---:|---:|---:|---:|---:|
| Single tie, profile | 307 | 19.17 | 14.38 | −0.05 | 3.10 | 4494 | 10 |
| | 451 | 23.70 | 19.40 | 0.99 | 1.76 | 9837 | 3124 |
| | 568 | 29.75 | 24.16 | 1.78 | 3.31 | 13804 | 13448 |
| | 716 | 18.96 | 8.56 | −3.14 | 1.49 | 10856 | 10856 |
| Wrapped tie, profile | 334 | 33.45 | −1.80 | 1.07 | 2.55 | 4734 | 436 |
| | 452 | 33.56 | 23.54 | 0.15 | 2.92 | 8972 | 3641 |
| | 598 | 22.75 | 19.09 | 1.83 | 3.20 | 12541 | 12512 |
| | 750 | 10.35 | 25.45 | 1.28 | 1.28 | 8889 | 8889 |
| Bob, front, image left | 647 | 22.91 | 17.14 | −0.11 | 1.15 | 4181 | 1990 |
| Bob, front, image right | 646 | 19.47 | 13.50 | 0.30 | 1.28 | 4591 | 2691 |

The wrapped case at row 334 changes sign between Studio captures. [Phase36 discovery, F-P36-2](../Phases/Complete/Phase36_HairThatReadsAsHair.md#what-we-found) confirmed an exposure change between draws. This pair cannot establish frame-to-frame instability. On the bob an additional Blender hair shader gave 1.48 and 0.82 at the two rows. A Studio view before settling gave −5.17 and −11.71 there. The latter changes geometry, so shape and self-shadowing remain live possibilities.

**F-LHB-3.** Source and reopened points and widths matched exactly for each measured case. I projected the supplied control polygons through the recorded camera and matched strand indices four pixels either side of the row. At the single tie's row 568 the mean change in 3D segment direction was 1.31°, against 1.35° and 1.28° sixteen rows above and below. Most strands there were already beyond the nominal root ramp. At row 716 every matching strand was. A common break in the submitted paths or one shared root transition is a poor explanation for all these edges.

Projection includes hidden hairs. This is a first downward crossing per row, arc fraction approximates U, and a mean can hide a kink in the visible subset. Neither the file comparison nor these angles test interpolation, decimation, tangent generation or shadow occupancy after import. There is no claim of strict periodicity.

## Reproduction

Read-only Python 3 with NumPy and Pillow. No render, installation or files written. The inputs are private and excluded. To repeat on equivalent data, save the block as `measure.py` and pass arguments in the following order.

- `python3 -IB measure.py scene.json profile source.npz reopened.npz studio.png other.png blender.png` once per tied style. For the bob substitute `front` and append the native hair and before-settling pictures in that order. The latter is an image-only comparison.
- RGB or RGBA captures at 1920 × 1080 in the same framing, origin top left. The alternate Studio image is the earlier capture. NPZ arrays are `points` (strand, point, xyz in metres) and `widths` (strand, point), in the same order. JSON `cameras[view]` holds a 4 × 4 row-vector camera-to-world `matrix` with translation in cm, looking along local −Z, and `focal` and horizontal `sensor` in matching units.
- Select windows again on a different framing. The half-open ranges below are specific to these pictures. The output gives x, row, drops in argument order, each trace's maximum, the two counts, then mean segment angle in degrees above, at and below the edge.

```python
import json, sys
import numpy as np
from PIL import Image

def trace(path, x, width):
    with Image.open(path) as im:
        if im.size != (1920, 1080) or im.mode not in ("RGB", "RGBA"):
            raise ValueError((path, im.size, im.mode))
        return np.asarray(im)[:, x:x+width, :3].mean(axis=(1, 2))

def drop(t, y):
    return t[y-8:y].mean() - t[y:y+8].mean()

def project(original, reopened, camera):
    with np.load(original) as a, np.load(reopened) as b:
        for key in ("points", "widths"):
            np.testing.assert_array_equal(a[key], b[key])
        points = b["points"] * 100
    m = np.asarray(camera["matrix"])
    p = (points - m[3, :3]) @ m[:3, :3].T
    if np.any(p[..., 2] >= 0):
        raise ValueError("Check camera and units")
    scale = 1920 * camera["focal"] / camera["sensor"]
    screen = [960, 540] + p[..., :2] * [-scale, scale] / p[..., 2:]
    lengths = np.linalg.norm(np.diff(points, axis=1), axis=2)
    arc = np.cumsum(lengths, axis=1)
    return screen, lengths, arc, np.diff(points,axis=1)/lengths[...,None]

def crossings(y, left, width, xy, lengths, arc, unit):
    # First downward crossing in the strip for each strand.
    row = xy[..., 1]
    i, j = np.where((row[:, :-1] <= y) & (row[:, 1:] > y))
    f = (y-row[i,j]) / (row[i,j+1]-row[i,j])
    x = xy[i,j,0]*(1-f) + xy[i,j+1,0]*f
    keep = (x >= left) & (x < left+width)
    ids, first = np.unique(i[keep], return_index=True)
    k = j[keep][first]
    distance = arc[ids,k] - (1-f[keep][first])*lengths[ids,k]
    return ids, distance / arc[ids,-1], unit[ids,k]

scene, view, source, readback, *images = sys.argv[1:]
with open(scene) as stream:
    projected = project(source, readback, json.load(stream)["cameras"][view])
windows = {"profile": [(703, 31, [(260,356),(400,480),(520,610),(670,760)])],
           "front": [(x, 68, [(610,686)]) for x in (677,1160)]}
for x, width, spans in windows[view]:
    traces = [trace(path, x, width) for path in images]
    for lo, hi in spans:
        y = max(range(lo, hi), key=lambda r: drop(traces[0], r))
        def sample(row):
            a, u, t = crossings(row-4, x, width, *projected)
            b, v, w = crossings(row+4, x, width, *projected)
            ids, i, j = np.intersect1d(a, b, return_indices=True)
            if not len(ids):
                raise ValueError("No crossing control")
            cosine = np.clip((t[i]*w[j]).sum(axis=1), -1, 1)
            angle = np.rad2deg(np.arccos(cosine))
            past = np.count_nonzero((u[i] > .6) & (v[j] > .6))
            return len(ids), int(past), round(float(angle.mean()), 2)
        common, past, degrees = sample(y)
        print(x, y, [round(float(drop(t, y)), 2) for t in traces],
              "maxima", [round(float(max(drop(t,z) for z in range(lo,hi))), 2)
                         for t in traces], "common", common, "past 0.6", past,
              "angles", sample(y-16)[2], degrees, sample(y+16)[2])
```

## Resolved

No new ruling. [Phase32](../Phases/Complete/Phase32_StrandHair.md) and [M16](../PlatformDependencies.md) established the strand path. Its acceptance did not test these frames.

## Open questions

**Q-LHB-1 — What moves the bands?** Answered by [Phase36](../Phases/Complete/Phase36_HairThatReadsAsHair.md#execution--2026-12-16). Disabling adaptive allocation for hair shadows cleared the bands. Neutralising root shading and strand variation left them in place. The original test plan follows.

- Keep this tail and a short control fixed. Pin article, runtime, widths, camera, light, exposure, resolution, level of detail and sampling. Discard the first draw and repeat the baseline. Use casting lights ([Unreal learnings U26–27](../../Learnings/Unreal/Unreal.md)). Confirm the effect in Studio. The [editor strand view](../../../tools/parity/strands.py) can isolate parameters if it reproduces the effect.
- Neutralise root shading and warmth together, then separately test zero strand variation. If one removes an edge, inspect U and Seed along continuous imported strands. Compare a constant hair shader with the same renderer and shadow settings.
- Rotate one casting light, restore it, then vary shadow method alone where supported. [Epic's groom rendering guide](https://dev.epicgames.com/documentation/unreal-engine/groom-scalability-and-performance-with-unreal-engine?application_version=5.8) describes voxel shadowing and per-light deep shadows. These are test choices. The captures do not identify which was active. If the edge follows the light or changes with shadow sampling, isolate that in Studio.
- If it stays on the same hair, inspect imported positions, widths, tangents and segment boundaries against the source before changing the groom. If it stays on the screen as the camera moves, check screen sampling. Repeat the strip measurements and inspect both sides of the head. Reject a change that simply flattens all highlights.

## Status

- **Passes captured** — material inspection and matched image and curve measurements, 2026-12-15. The web leads used here were checked against the linked page. Unused leads stayed in the transcript.
- **Resolved · 2026-12-16** — [P41](../PlatformDependencies.md#from-the-matter-library-to-imrsv) is done. The lead accepted the images from the repaired Studio build. The [Phase36 record](../Phases/Complete/Phase36_HairThatReadsAsHair.md#execution--2026-12-16) covers the turn and reversal checks.
