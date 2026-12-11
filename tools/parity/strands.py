#!/usr/bin/env python3
"""The strand look view: strand hair on a head, in the library's Unreal runtime (Phase32).

    MATTER_UNREAL_EDITOR=<UnrealEditor> uv run tools/parity/strands.py --head <body.usd> --hair <hair.usd> \\
        HairStrand_DarkBrown_Clean_Base_s001_v01 \\
        HairStrand_Natural_Clean_Base_s001_v01@base_color_tint=0.08,0.04,0.02 --out <dir>

A hair strand has no ball or cube to be judged on, so ``HairStrand`` articles are judged here: the
hairstyle on the head, in ``look.py``'s light, from three cameras: ``q`` (three quarters) and
``back``, 0.36 m across, for the band of light and the locks; and ``close``, 0.10 m of the side the
key lights, where one hair is about a pixel.

Each article takes ``@name=value`` settings: its own sliders, and any scalar of the master
(``build_masters.STRAND_LOOK``) to try a strength without a rebuild. The head and the hairstyle are
named by path and are never tracked: they are another project's. The head's ``Body`` wears
``--skin``, its ``Sclera*``, ``Iris*`` and ``Pupil*`` plain colours; its other parts are left out.

Unreal in editor mode only (``MATTER_UNREAL_EDITOR``): a packaged runtime refuses strands. All three
of the look's lights cast shadows, because Unreal works out how deep a light reaches into hair only
for a light that does.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "drivers"), str(HERE / "scene")]
import build_character as bc  # noqa: E402
import job as jobmod  # noqa: E402
import look  # noqa: E402
import rig  # noqa: E402
import unreal as drv  # noqa: E402

SKIN = "Skin_FitzpatrickII_Clean_Base_s001_v01"
EYES = {"Sclera": ((0.75, 0.72, 0.70), 0.15), "Iris": ((0.05, 0.03, 0.02), 0.10), "Pupil": ((0.004,) * 3, 0.10)}
VIEWS = ("q", "back", "close")


def read_usd(head: Path, hair: Path, out: Path) -> dict:
    """The two files' shapes, read once by the USD toolchain's Python."""
    inst = Path(os.environ.get("USD_TOOLS_ROOT", Path.home() / "usd-tools")) / "inst" / "usd-26.03"
    envp = Path(os.environ.get("USD_TOOLS_ENV", Path.home() / ".conda" / "envs" / "imrsv-usd-tools"))
    env = dict(os.environ, PYTHONPATH=f"{inst}/lib/python", LD_LIBRARY_PATH=f"{inst}/lib:{envp}/lib")
    subprocess.run([f"{envp}/bin/python", str(HERE / "scene" / "read_strands_usd.py"), str(head), str(hair), str(out)],
                   env=env, check=True)
    return dict(np.load(out))


def head_meshes(d: dict, folder: Path, skin: Path) -> tuple[list, dict]:
    meshes, mats = [], {}
    for key in (k for k in d if k.startswith("P_")):
        name = key[2:]
        eye = next((v for k, v in EYES.items() if name.startswith(k)), None)
        if name != "Body" and eye is None:
            continue
        pts, idx, ends = d[key], d[f"I_{name}"], np.cumsum(d[f"C_{name}"])
        faces = [f.tolist() for f in np.split(idx, ends[:-1])]
        nrm = np.zeros_like(pts)
        for f in faces:
            nrm[f] += np.cross(pts[f[1]] - pts[f[0]], pts[f[2]] - pts[f[0]])
        meshes.append(drv.write_mesh(folder, name, pts, nrm, pts[:, :2], faces, name))
        mats[name] = (drv.article_material(skin) if eye is None else
                      {"master": "Opaque", "scalars": {"specular_roughness": eye[1]},
                       "vectors": {"base_color": list(eye[0])}, "textures": {}})
    if "Body" not in mats:
        raise SystemExit("the head's file has no mesh named Body")
    return meshes, mats


def cameras(hair: np.ndarray) -> list[dict]:
    half = bc.CAM_APERTURE / 2 / bc.CAM_FOCAL
    centre = (hair.min(0) + hair.max(0)) / 2
    side = hair[(np.abs(hair[:, 1] - centre[1]) < 0.02) & (np.abs(hair[:, 2] - centre[2]) < 0.02)]
    outer = side[np.argmax(side[:, 0])]
    out = []
    for name, target, frame, d in (("q", centre, 0.36, (0.6, 0.08, 0.8)), ("back", centre, 0.36, (0.6, 0.2, -0.8)),
                                   ("close", outer, 0.10, (0.9, 0.1, 0.42))):
        d = np.asarray(d, float)
        pos = tuple(target + d / np.linalg.norm(d) * (frame / 2 / half))
        out.append(drv.camera_view(pos, bc._look_at(pos, tuple(target)), f"__{name}"))
    return out


def hair_material(spec: str) -> tuple[str, dict]:
    """``<article>[@name=value]…`` as (a setting id, the material)."""
    stem, *sets = spec.split("@")
    art = jobmod.Article.read(jobmod.find_article(stem))
    mat = drv.article_material(art.path)
    if mat["master"] != "HairStrand":
        raise SystemExit(f"{art.name} is on {mat['master']}; Unreal draws strands with HairStrand only")
    for s in sets:
        name, _, value = s.partition("=")
        v = [float(x) for x in value.split(",")]
        if name in mat["vectors"]:
            mat["vectors"][name] = drv._vec(v)
        elif name in mat["scalars"] or name in LOOK:
            mat["scalars"][name] = v[0]
        else:
            raise SystemExit(f"{spec}: HairStrand has no {name} (have {sorted([*mat['vectors'], *mat['scalars'], *LOOK])})")
    return re.sub(r"[^A-Za-z0-9.]+", "_", spec.replace("_Clean_Base_s001_v01", "")).strip("_"), mat


def strand_look() -> dict:
    """``STRAND_LOOK``'s names and defaults, read from the builder (which only Unreal can import)."""
    text = (jobmod.REPO / "unreal/MatterRuntime/Scripts/build_masters.py").read_text(encoding="utf-8")
    import ast  # noqa: PLC0415
    return ast.literal_eval(re.search(r"^STRAND_LOOK = (\{.*?\})", text, re.S | re.M).group(1))


LOOK = strand_look()


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("article", nargs="+", help="a HairStrand article, with optional @name=value settings")
    ap.add_argument("--head", type=Path, required=True, help="a USD file with the head (a mesh named Body)")
    ap.add_argument("--hair", type=Path, required=True, help="a USD file with the hairstyle (BasisCurves)")
    ap.add_argument("--skin", default=SKIN)
    ap.add_argument("--views", default=",".join(VIEWS), help=f"of {','.join(VIEWS)}")
    ap.add_argument("--width", type=int, default=2048)
    ap.add_argument("--out", type=Path, default=rig.OUT_ROOT / "Strands")
    a = ap.parse_args(argv)
    cmd = drv.find_runtime()
    if cmd is None or "-game" not in cmd:
        raise SystemExit("strand hair draws in editor mode only: set MATTER_UNREAL_EDITOR to an Unreal 5.8 "
                         "UnrealEditor (and unset MATTER_UNREAL_RUNTIME)")
    out = a.out.resolve()
    work = out / "work"
    work.mkdir(parents=True, exist_ok=True)
    d = read_usd(a.head.resolve(), a.hair.resolve(), work / "shapes.npz")
    meshes, mats = head_meshes(d, work, jobmod.find_article(a.skin))
    meshes.append(drv.write_strands(work, "Strands", d["H_p"], d["H_w"], d["H_c"], "Strands"))
    views = [v for v in cameras(d["H_p"]) if v["suffix"][2:] in a.views.split(",")]
    settings = []
    for k, spec in enumerate(a.article):
        sid, hair = hair_material(spec)
        settings.append({"id": f"{k:02d}_{sid}", "materials": mats | {"Strands": hair},
                         "fill_shadows": True, "rim_shadows": True})
    sun, sky = drv.lights()
    ujob = {"format": drv.STRANDS_JOB_FORMAT, "width": a.width * look.SUPERSAMPLE, "out_dir": str(work / "raw"),
            "settle_frames": drv.SETTLE_FRAMES, "sun": sun, "sky": sky, "meshes": meshes,
            "settings": [drv.warmup(settings)] + settings, "views": views, "look": look.look_lights()}
    upath = work / "strands_job.json"
    upath.write_text(json.dumps(ujob, indent=1) + "\n", encoding="utf-8")
    names = [f"{s['id']}{v['suffix']}" for s in settings for v in views]
    drv.run_runtime(cmd, upath, work / "unreal.log", [work / "raw" / f"{n}.pfm" for n in names])
    for n in names:
        Image.fromarray(drv.srgb8(look.linear(work / "raw" / f"{n}.pfm"))).save(out / f"{n}.png")
        print(out / f"{n}.png")
    for pfm in (work / "raw").glob("*.pfm"):
        pfm.unlink()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
