#!/usr/bin/env python3
"""A skin with no picture of its own still wears the rig's makeup in the right place.

    uv run tools/parity/test_makeup_layout.py      # exit 0 = PASS

Makeup is drawn on the body's own layout (0..1). The six skins of 2026-12-11 name no part mesh, so
the rig gave the body its st in metres and drew none of the makeup, without an error.
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import job  # noqa: E402

failures = 0


def check(ok: bool, what: str) -> None:
    global failures
    print(f"  [{'PASS' if ok else 'FAIL'}] {what}")
    failures += not ok


skin = job.Article.read(job.find_article("Skin_FitzpatrickIII_Clean_Base_s001_v01"))
shirt = job.Article.read(job.find_article("GreyCard_Neutral18_Clean_Base_s01_v01"))
teeth = job.Article.read(job.find_article("Teeth_Natural_Clean_Base_sUKN_v01"))
check(job.drawn_on(skin) is None, "no makeup: a skin with no picture keeps its st in metres")
job.MAKEUP.update({"makeup_color_map": Path("c.png"), "makeup_finish_map": Path("f.png")})
job.MAKEUP_LIST = HERE / "makeup" / "red_lips_hand_tattoo.json"
check(job.drawn_on(skin) == "MakeHuman_Body_v01", "makeup: the skin goes on the layout the makeup is drawn for")
check(job.drawn_on(shirt) is None, "makeup: an article that takes no makeup is unmoved")
check(job.drawn_on(teeth) == "MakeHuman_Teeth_v01", "makeup: a fitted article keeps its own mesh")
print("PASS" if not failures else f"FAIL: {failures}")
sys.exit(1 if failures else 0)
