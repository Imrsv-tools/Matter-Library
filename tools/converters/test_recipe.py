#!/usr/bin/env python3
"""Units for recipe.py's verdict: a recipe dict in, the reasons out. Every red case asserts its
REASON (the gate and the words). The red fixtures of run_all's recipe lane are the other half.

G8's picture size: a part mesh's picture is square, at its ``map_size`` or a power-of-two multiple
of it (the same layout, finer), and its island check reads the islands at the picture's scale.

    uv run tools/converters/test_recipe.py        exit 0 = PASS
"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recipe as R  # noqa: E402

MESH = "MakeHuman_Teeth_v01"
MAP = HERE.parents[1] / "MatterLibrary" / "textures" / "fit" / "makehuman" / "teeth" / "Teeth_Natural_basecolor_sUKN.png"
fails = []


def check(cond, what):
    print(f"  [{'PASS' if cond else 'FAIL'}] {what}")
    if not cond:
        fails.append(what)


n = R.G.PART_MESHES[MESH]["map_size"]
check(R.size_ok((n, n), n), "the mesh's own size passes")
check(R.size_ok((4 * n, 4 * n), n), "four times the size (8K on a 2048 layout) passes")
check(not R.size_ok((n // 2, n // 2), n), "half the size is refused")
check(not R.size_ok((3 * n, 3 * n), n), "three times the size (not a power of two) is refused")
check(not R.size_ok((2 * n, n), n), "a picture that is not square is refused")

with tempfile.TemporaryDirectory() as tmp:
    px = np.asarray(Image.open(MAP).convert("RGB"))
    big = Path(tmp) / "big.png"
    Image.fromarray(np.repeat(np.repeat(px, 2, 0), 2, 1), "RGB").save(big)
    check(R.picture_errors(big, MESH) == [], "a shipped map at twice its size covers every island")
    bare = np.repeat(np.repeat(px, 2, 0), 2, 1).copy()
    bare[: n, :] = bare[-1, -1]                     # the top half at the background colour
    hole = Path(tmp) / "hole.png"
    Image.fromarray(bare, "RGB").save(hole)
    check(any("unpainted" in e for e in R.picture_errors(hole, MESH)),
          "a doubled map with bare islands is refused for its islands, at the islands' scale")
    small = Path(tmp) / "small.png"
    Image.fromarray(px[::2, ::2].copy(), "RGB").save(small)
    check(any("power-of-two multiple" in e for e in R.picture_errors(small, MESH)),
          "a half-size map is refused for its size")


# --- the verdict on a dict: each field's rule, read from where it lives --------------------
GOOD = json.loads(R.path("ABS_Matte_Clean_Base_s01_v01").read_text(encoding="utf-8"))
check(R.verdict(GOOD) == [], "a library recipe passes")


def reasons(**change):
    d = {k: v for k, v in (GOOD | change).items() if v is not None}
    return R.verdict(d)


def refused(gate, words, **change):
    got = reasons(**change)
    hit = any(e.startswith(gate + " ") and words in e for e in got)
    check(hit, f"{', '.join(change)} -> {gate} ({words})" + ("" if hit else f"; got {got}"))


refused("G1", "unknown key 'roughnes_const'", roughnes_const=0.5)
refused("G1", "unknown key 'shine'", lcd_defaults={"shine": "1"})
refused("G2", "missing required key 'contributor'", contributor=None)
refused("G2", "expected float", roughness_const="0.5")
refused("G2", "does not match", base_color_const="0.8, 0.8")
refused("G2", "is not one of", master="Glossy")
refused("G2", "is not one of", lcd_ports=["base_color_tint", "shine"])
refused("G2", "is not one of", origin=["guessed"])
refused("G2", "is not one of", fits="MakeHuman_Hand_v01")
refused("G2", "length 0", origin=[])
refused("G2", "length 200", summary="x" * 200)
refused("G2", "kind", sources=[{"kind": "rumour"}])
check(not any(e.startswith("G2") for e in reasons(scale_tag="sUKN", meters_per_tile=0.0)),
      "sUKN is a scale tag an article may take")
refused("G6", "specular_weight = 1.5", specular_weight=1.5)           # the old schema's maximum
refused("G6", "base_color_const", base_color_const="1.2, 0.5, 0.5")
refused("G6", "meters_per_tile", meters_per_tile=-1.0)
check(not any(e.startswith("G6") for e in reasons(master="system", base_color_const="1, 0, 1")),
      "the system material is exempt from G6")
refused("G7", "requires a maskset", layer2_roughness=0.3)             # the assembler's rule, gated now
refused("G7", "ONE opacity source", master="Masked", cutout_map=True, opacity_tex="x.png", opacity_cutoff=0.5)
refused("G7", "declare fits", roughness_map_tex="x.png")
refused("G7", "Opaque", makeup=True)                                    # a master that does not take it
refused("G9", "not its tag's length", meters_per_tile=0.2)

print("FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
