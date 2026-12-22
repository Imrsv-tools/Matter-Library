#!/usr/bin/env python3
"""The served catalog lists its materials, HDRIs and makeup pieces in one order on every platform
(platform #553): sorting Paths folds case on Windows only, so `_` sorted before a capital there and
after it on Linux, and the two Nightlies packed the same release to different bytes.

    uv run tools/releases/test_catalog_order.py        exit 0 = PASS
"""
import json
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import serve_to_stage as S  # noqa: E402
import hdris as H  # noqa: E402

fails = []


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


def header() -> bytes:
    return b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\nEXPOSURE=1.0\n\n-Y 2048 +X 4096\n" + b"\x02\x02" * 8


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)

    print("== materials ==")
    skin = S.SOURCE / "materials/character/humanoid/skin/Skin_FitzpatrickII_Clean_Base_s001_v01.mtlx"
    folder = tmp / "materials/character/humanoid/skin"
    folder.mkdir(parents=True)
    for leaf in ("Skin_A_Clean_Base", "Skin_AB_Clean_Base"):
        (folder / f"{leaf}_s001_v01.mtlx").write_text(skin.read_text(encoding="utf-8"), encoding="utf-8")
    ids = [a["id"] for a in S.working_tree.articles(tmp / "materials")]
    check(ids == ["character/humanoid/skin/Skin_AB_Clean_Base_s001", "character/humanoid/skin/Skin_A_Clean_Base_s001"],
          f"a capital sorts before `_`, as on Linux ({ids})")

    print("== HDRIs ==")
    (tmp / H.HDRIS).mkdir(parents=True)
    for name in ("CitrusOrchard_PureSky_v01.hdr", "CitrusOrchardRoad_PureSky_v01.hdr"):
        (tmp / H.HDRIS / name).write_bytes(header())
    ids = [h["id"] for h in H.on_disk(tmp)]
    check(ids == ["CitrusOrchardRoad_PureSky", "CitrusOrchard_PureSky"], f"a capital sorts before `_`, as on Linux ({ids})")

    print("== makeup pieces ==")
    pieces = tmp / "makeup"
    pieces.mkdir()
    for name in ("Makeup_Eyeshadow_Lids_v01", "Makeup_EyeshadowX_Lids_v01"):
        (pieces / f"{name}.json").write_text(json.dumps({"name": name, "kind": "fitted"}), encoding="utf-8")
    S.PIECES = pieces
    ids = [p["id"] for p in S.working_tree_pieces()]
    check(ids == ["Makeup_EyeshadowX_Lids_v01", "Makeup_Eyeshadow_Lids_v01"], f"a capital sorts before `_`, as on Linux ({ids})")

print("RESULT:", "FAIL" if fails else "PASS")
sys.exit(1 if fails else 0)
