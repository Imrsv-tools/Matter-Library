"""SPIKE, Phase36. Can the stock editor views frame these Studio inputs?

Pass the checkout, installed library root, a fresh output directory and a prior
passing shapes.npz, followed by four USD characters (each with its own hair). Only writes scratch geometry. No GPU.
"""
import json
import sys
from pathlib import Path

import numpy as np


def coverage(points, view):
    # Square capture. Count control points inside the frustum, including hidden ones.
    delta = points - view["location"]
    z = delta @ view["forward"]
    limit = z * np.tan(np.deg2rad(view["fov"] / 2))
    x = delta @ np.cross(view["forward"], view["up"])
    y = delta @ view["up"]
    inside = (z >= view["near"]) & (np.maximum(abs(x), abs(y)) <= limit)
    return f'{view["suffix"][2:]} outside={np.count_nonzero(~inside)}'


def inspect_views(strands, p):
    # Match the centre slice used to choose the side close-up in strands.cameras.
    centre = (p.min(0) + p.max(0)) / 2
    count = np.count_nonzero((abs(p[:, 1] - centre[1]) < .02) & (abs(p[:, 2] - centre[2]) < .02))
    print("  side candidates", count)
    try:
        views = strands.cameras(p)
    except ValueError as exc:
        if count or "argmax of an empty sequence" not in str(exc):
            raise
        print("  cameras failed:", exc)
        return
    points = strands.drv.to_ue(p) * 100
    for view in views:
        print(" ", coverage(points, view))


def main(repo, installed, scratch, control, single, wrapped, bob, short):
    sys.path.insert(0, str(repo / "tools/parity"))
    import strands

    active = json.loads((installed / "active-release.json").read_text())["active_release"]
    release = installed / "releases" / active
    catalog = json.loads((release / f"{active}.catalog.json").read_text())
    rows = [r for r in catalog["materials"] if r["master"] == "HairStrand"]
    print("Served HairStrand articles", len(rows))
    for row in sorted(rows, key=lambda r: r["id"]):
        name = row["payload_path"]
        payload = release / name
        if not payload.is_file() or payload.read_bytes() != (repo / "MatterLibrary" / name).read_bytes():
            raise ValueError(f"Missing or different article: {name}")
        print(payload.stem)
    article = "HairStrand_Natural_Clean_Base_s001_v01"
    if not any(Path(r["payload_path"]).stem == article for r in rows):
        raise ValueError("Missing Natural")
    for fields in ("", "@root_shade=1@root_warmth=0",
                   "@hair_variation=0@hair_warmth=0@roughness_variation=0"):
        key, material = strands.hair_material(article + fields)
        print("Parsed", key, material["master"])

    with np.load(control) as saved:
        print("Phase32 camera control")
        inspect_views(strands, saved["H_p"])
    scratch.mkdir(parents=True, exist_ok=False)
    for label, src in zip(("single", "wrapped", "bob", "short"), (single, wrapped, bob, short)):
        out = scratch / label
        out.mkdir()
        data = strands.read_usd(src, src, out / "shapes.npz")
        p, w, c = (data[key] for key in ("H_p", "H_w", "H_c"))
        if not (np.isfinite(p).all() and np.isfinite(w).all() and (w > 0).all() and (c >= 2).all()):
            raise ValueError(f"Invalid curve data for {label}")
        mesh = strands.drv.write_strands(out, "Strands", p, w, c, "Strands")
        print(label, "Body", "P_Body" in data, "curves", mesh["curves"], "points", mesh["verts"])
        inspect_views(strands, p)


if __name__ == "__main__":
    main(*(Path(arg).resolve() for arg in sys.argv[1:]))
