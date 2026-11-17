#!/usr/bin/env python3
"""The makeup texel check (#431, LCDSchema §Makeup layer, level 1): the Subsurface master's makeup
logic against the reference merge, at the reference's own texel centres.

    uv run tools/parity/makeup_texels.py tools/parity/makeup/first_handful.json --out <dir>

The master draws a character's makeup per pixel from the pieces' slices, a table of their values
and the body at rest (``merge_makeup.master_inputs``). Here the Unreal runtime draws the master's
makeup node alone, flat in the 2048² layout (``M_Matter_MakeupProbe``, job format 8), one pixel per
texel centre, reading the slices' top mip, so filtering and the renderer drop out. The slices are
the pieces' release ``.dds`` files (``compress_textures.py``), decoded; the known answer is
``merge_makeup.merge`` on the same decoded pictures, so the compression drops out too. What is left
is float precision against the reference's double.

On the texels the body covers, it passes when:

* every channel is within ``BOUND`` (8-bit): the colour as sRGB where the reference has colour
  coverage, the roughness where it has finish coverage, and both coverages everywhere;
* no texel has coverage where the reference has none, beyond a 1-texel edge (a stamp printing on a
  second surface shows here).

Writes ``<out>/texels.json`` (the measured maxima and 99th percentiles) and prints RESULT.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE / "drivers"))
sys.path.insert(0, str(REPO / "tools" / "converters" / "fit"))
sys.path.insert(0, str(REPO / "tools" / "compressors"))
import compress_textures as CT  # noqa: E402
import merge_makeup as mm  # noqa: E402
import unreal  # noqa: E402  (the rig's Unreal driver: finding and running the runtime, reading .pfm)

BOUND = 2           # 8-bit, per channel
PROBE_FORMAT = 8    # the runtime's probe job (MatterRuntimeGameMode.h)
OUTPUTS = ("colour", "rest")    # the probe's outputs: the colour; (colour coverage, roughness, finish coverage)


def decoded(src: Path, work: Path) -> Path:
    """The picture as the release ships it: encoded to its .dds (through the encode cache) and its
    top mip decoded back, as a PNG of the source's own channels (a coverage's one, a stamp's four)."""
    _, bc = CT.classify(src, src.parent)
    dds, tga, png = work / f"{src.stem}.dds", work / f"{src.stem}.tga", work / f"{src.stem}.png"
    if not CT.compress_one(src, dds, bc, CT.full_miplevels(*CT.png_dims(src))):
        raise SystemExit(f"cannot encode {src}")
    r = subprocess.run(CT._encoder_prefix() + ["-noprogress", str(dds), str(tga)], capture_output=True, text=True)
    if not tga.is_file():
        raise SystemExit(f"cannot decode {dds}:\n{r.stdout[-800:]}{r.stderr[-800:]}")
    rgba = np.asarray(Image.open(tga).convert("RGBA"))
    one = Image.open(src).mode == "L"
    Image.fromarray(rgba[..., 0] if one else rgba, "L" if one else "RGBA").save(png)
    return png


def decoded_pieces(pieces: list[dict], work: Path) -> Path:
    """The list's piece records, copied into ``work/pieces`` with their pictures swapped for the
    decoded ones: a root for ``merge`` and ``master_inputs``."""
    root = work / "pieces"
    root.mkdir(parents=True, exist_ok=True)
    for name in sorted({p["piece"] for p in pieces}):
        rec = mm.read_piece(name)
        for k in ("coverage", "stamp"):
            if k in rec:
                rec[k] = str(decoded(rec[k], work))
        (root / f"{name}.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    return root


def probe_job(inp: dict, P: np.ndarray, Nrm: np.ndarray, work: Path) -> Path:
    """The runtime's probe job: the master's makeup inputs, bound as the rig binds them
    (``unreal.master_makeup``), on M_Matter_MakeupProbe."""
    mk = unreal.master_makeup(inp, P, Nrm, work)
    job = {"format": PROBE_FORMAT, "width": P.shape[0], "out_dir": str(work / "raw"),
           "probe": {"outputs": list(OUTPUTS),
                     "material": {"master": "MakeupProbe", "scalars": {"makeup_count": float(mk["count"])},
                                  "textures": mk["textures"]}}}
    path = work / "probe_job.json"
    path.write_text(json.dumps(job, indent=1) + "\n", encoding="utf-8")
    return path


def eight(v: np.ndarray) -> np.ndarray:
    return np.round(np.clip(v, 0.0, 1.0) * 255.0).astype(np.int16)


def grown(m: np.ndarray) -> np.ndarray:
    """``m`` and the texels next to it (a 1-texel edge)."""
    g = m.copy()
    g[1:] |= m[:-1]
    g[:-1] |= m[1:]
    g[:, 1:] |= g[:, :-1].copy()
    g[:, :-1] |= g[:, 1:].copy()
    return g


def compare(ref_col: np.ndarray, ref_fin: np.ndarray, gpu_col: np.ndarray, gpu_rest: np.ndarray,
            cover: np.ndarray) -> dict:
    """Each measure's (max, p99, texels) on the body's texels, and the stray texels."""
    a_ref, a_gpu = eight(ref_col[..., 3]), eight(gpu_rest[..., 0])
    f_ref, f_gpu = eight(ref_fin[..., 1]), eight(gpu_rest[..., 2])
    measures = {
        "colour (sRGB)": (np.abs(eight(mm.srgb_encode(ref_col[..., :3])) - eight(mm.srgb_encode(gpu_col))),
                          cover & (a_ref > 0)),
        "colour coverage": (np.abs(a_ref - a_gpu), cover),
        "roughness": (np.abs(eight(ref_fin[..., 0]) - eight(gpu_rest[..., 1])), cover & (f_ref > 0)),
        "finish coverage": (np.abs(f_ref - f_gpu), cover),
    }
    out = {}
    for name, (d, m) in measures.items():
        d = d[m].reshape(-1)
        out[name] = {"max": int(d.max()) if d.size else 0,
                     "p99": float(np.percentile(d, 99)) if d.size else 0.0, "texels": int(m.sum())}
    out["stray"] = {name: int((cover & (gpu > 0) & ~grown(ref > 0)).sum())
                    for name, ref, gpu in (("colour", a_ref, a_gpu), ("finish", f_ref, f_gpu))}
    return out


def run(composition: Path, out: Path) -> bool:
    comp = json.loads(composition.read_text(encoding="utf-8"))
    if comp.get("mesh", "MakeHuman_Body_v01") != "MakeHuman_Body_v01":
        raise SystemExit("the makeup texel check knows MakeHuman_Body_v01 only")
    cmd = unreal.find_runtime()
    if cmd is None:
        raise SystemExit("no Unreal runtime (set MATTER_UNREAL_RUNTIME or MATTER_UNREAL_EDITOR)")
    out.mkdir(parents=True, exist_ok=True)
    root = decoded_pieces(comp["pieces"], out)
    P, Nrm, cover = mm.body_fields()
    ref_col, ref_fin = mm.merge(comp["pieces"], P, Nrm, cover, root)
    job = probe_job(mm.master_inputs(comp["pieces"], P, Nrm, cover, root), P, Nrm, out)
    raw = out / "raw"
    unreal.run_runtime(cmd, job, out / "unreal.log", [raw / f"{o}.pfm" for o in OUTPUTS])
    gpu_col, gpu_rest = (unreal.read_pfm(raw / f"{o}.pfm") for o in OUTPUTS)
    res = compare(ref_col, ref_fin, gpu_col, gpu_rest, cover)
    ok = all(v["max"] <= BOUND for k, v in res.items() if k != "stray") and not any(res["stray"].values())
    (out / "texels.json").write_text(json.dumps({"composition": str(composition), "bound": BOUND, "ok": ok}
                                                | res, indent=1) + "\n", encoding="utf-8")
    for k, v in res.items():
        print(f"{k:16s} {v}")
    print(f"RESULT {'ok' if ok else 'FAIL'}: {composition.name}, bound {BOUND}/255")
    return ok


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("composition", type=Path)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args(argv)
    return 0 if run(a.composition, a.out) else 1


if __name__ == "__main__":
    raise SystemExit(main())
