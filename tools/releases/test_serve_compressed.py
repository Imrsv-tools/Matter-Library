#!/usr/bin/env python3
"""Units for the dev install (release_folder.py, serve_to_stage.py --compressed): the dev .dds are
built aside and served beside their PNGs through a folder of links, the checkout is never written,
and the plain link comes back; a self-contained release stops on a PNG without its .dds.

    uv run tools/releases/test_serve_compressed.py        exit 0 = PASS

The encoder is replaced by a stand-in that writes a marker file, with an encode cache of its own,
so no encoder is needed and library/dds_cache/ is not touched.
"""
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import serve_to_stage as S  # noqa: E402
import release_folder as RF  # noqa: E402

fails = []


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


class Stub:
    """The pinned encoder's stand-in: it writes a marker .dds (or a cube), records what it was asked
    for, and fails a texture or sky whose bytes say "bad"; ready unless told otherwise."""

    def __init__(self, cache):
        self.cache, self.up, self.calls = cache, True, []

    def ready(self):
        return self.up

    def texture(self, src, dst, bc, mips):
        self.calls.append(src.name)
        dst.write_text(f"dds of {src.name}")
        if b"bad" in src.read_bytes():
            raise RuntimeError(f"its .dds failed the check: format BC4 != role format {bc}")

    def cube(self, hdr, dst):
        self.calls.append(hdr.name)
        dst.write_text(f"cube of {hdr.name}")
        if b"bad" in hdr.read_bytes():
            raise RuntimeError("the compressor failed")


def png(payload: str) -> bytes:
    """Enough of a PNG for its size (a 4x4 IHDR), then payload so two pictures can differ."""
    return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR" + struct.pack(">II", 4, 4) + payload.encode()


def tree(root, files):
    for rel, text in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(png(text) if rel.endswith(".png") else text.encode())


def listing(root):
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*") if not p.is_dir())


with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    enc = Stub(tmp / "cache")
    src, staging, dev = tmp / "src", tmp / "staging", tmp / "dev"
    tree(src, {"base/Wood/Oak_basecolor.png": "png", "base/Wood/Oak_normal.png": "png",
               "base/Wood/notes.txt": "txt", "shared/unnamed.png": "png"})
    dev.mkdir()
    before = listing(src)

    print("== local test articles (Phase33) ==")
    # served beside the library's, and never in the catalog the publishers and the mirror project
    sys.path.insert(0, str(HERE.parent / "converters"))
    skins = S.SOURCE / "materials/character/humanoid/skin"
    loc, ldev = tmp / "local", tmp / "ldev"
    name = "character/humanoid/skin/Skin_LocalTest_Clean_Base_s001_v01.mtlx"
    tree(loc, {f"materials/{name}": (skins / "Skin_FitzpatrickII_Clean_Base_s001_v01.mtlx").read_text(),
               "textures/fit/x_basecolor.png": "png"})
    ldev.mkdir()
    ent = S.local_entries(loc)
    check([e["payload_path"] for e in ent] == [f"materials/{name}"], "a local article becomes a catalog entry")
    check(S.local_entries(tmp / "none") == [], "a machine with no local folder serves none")
    RF.farm_textures(ldev, S.SOURCE / "materials", loc, [], loc / "materials", name="materials")
    check((ldev / "materials" / name).is_file() and (ldev / "materials" / name).parent.joinpath(
        "Skin_FitzpatrickII_Clean_Base_s001_v01.mtlx").is_file(), "it is served beside the library's")
    RF.serve_textures(ldev, True, src, tmp / "lstaging", enc, local=loc / "textures")
    check((ldev / "textures/fit/x_basecolor.dds").is_file() and (ldev / "textures/base/Wood/Oak_basecolor.dds").is_file(),
          "its picture is compressed and served with the library's")
    local_ids = {e["id"] for e in S.local_entries()}
    check(not local_ids & {e["id"] for e in S.working_tree_catalog()["materials"]}
          and not local_ids & {a["id"] for a in S.working_tree.articles()},
          f"no publisher's list holds a local article ({len(local_ids)} on this machine)")
    enc.calls.clear()

    print("== first compressed serve ==")
    line = RF.serve_textures(dev, True, src, staging, enc)
    out = dev / "textures"
    check(out.is_dir() and not out.is_symlink(), "textures is a real folder")
    check(RF.is_link_farm(out), "it holds only links")
    check(listing(out) == ["base/Wood/Oak_basecolor.dds", "base/Wood/Oak_basecolor.png",
                           "base/Wood/Oak_normal.dds", "base/Wood/Oak_normal.png",
                           "base/Wood/notes.txt", "shared/unnamed.png"],
          "every source file plus a .dds beside each compressible PNG")
    check((out / "base/Wood/Oak_basecolor.png").resolve() == (src / "base/Wood/Oak_basecolor.png").resolve(),
          "a PNG links to the checkout's file")
    check((out / "base/Wood/Oak_normal.dds").resolve() == (staging / "base/Wood/Oak_normal.dds").resolve(),
          "a .dds links to the staging tree")
    check(not (out / "shared/unnamed.dds").exists(), "a PNG with no role in its name is served without one")
    check(listing(src) == before, "the checkout is not written")
    check("2 .dds served" in line and "1 without" in line, f"the serve says what it did: {line!r}")

    print("== second serve: only a changed picture is encoded ==")
    enc.calls.clear()
    tree(src, {"base/Wood/Oak_normal.png": "a regenerated picture"})
    (src / "base/Wood/Oak_basecolor.png").unlink()           # a dropped picture
    RF.serve_textures(dev, True, src, staging, enc)
    check(enc.calls == ["Oak_normal.png"], f"only the changed PNG is encoded: {enc.calls}")
    enc.calls.clear()
    tree(src, {"base/Wood/Oak_normal.png": "png"})
    RF.serve_textures(dev, True, src, staging, enc)
    check(enc.calls == [] and (staging / "base/Wood/Oak_normal.dds").read_text() == "dds of Oak_normal.png",
          "a picture put back is staged from the encode cache, not encoded again")
    check(not (staging / "base/Wood/Oak_basecolor.dds").exists(), "a .dds whose PNG is gone is removed from staging")
    check(not (out / "base/Wood/Oak_basecolor.dds").exists() and not (out / "base/Wood/Oak_basecolor.png").exists(),
          "and from the served folder")
    check(not (dev / "textures.old").exists() and not (dev / "textures.building").exists(), "no swap leftovers")

    print("== no encoder: warn, serve the plain link ==")
    enc.up = False
    RF.serve_textures(dev, True, src, staging, enc)
    enc.up = True
    check(out.is_symlink() and out.resolve() == src.resolve(), "the farm is replaced by the plain link")
    check(listing(src) == ["base/Wood/Oak_normal.png", "base/Wood/notes.txt", "shared/unnamed.png"],
          "the checkout survives the farm's removal")

    print("== back to compressed, then plain again ==")
    RF.serve_textures(dev, True, src, staging, enc)
    check(RF.is_link_farm(out), "a link is replaced by a farm")
    RF.serve_textures(dev, False, src, staging, enc)
    check(out.is_symlink(), "without --compressed the plain link comes back")

    print("== a real folder is never removed ==")
    out.unlink()
    tree(out, {"real.txt": "authored"})
    try:
        RF.serve_textures(dev, True, src, staging, enc)
        refused = False
    except SystemExit:
        refused = True
    check(refused and (out / "real.txt").read_text() == "authored", "a folder holding a real file is refused, kept")

print("== a failed texture leaves no .dds, even when another one is malformed ==")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    enc = Stub(tmp / "cache")
    src, staging, dev = tmp / "src", tmp / "staging", tmp / "dev"
    tree(src, {"a/Good_basecolor.png": "png", "a/Badcheck_normal.png": "bad"})
    (src / "a/Malformed_roughness.png").write_text("not a PNG")
    dev.mkdir()
    line = RF.serve_textures(dev, True, src, staging, enc)
    check(listing(staging) == ["a/Good_basecolor.dds"], f"only the good .dds is staged: {listing(staging)}")
    check(not (dev / "textures/a/Badcheck_normal.dds").exists() and not (dev / "textures/a/Malformed_roughness.dds").exists(),
          "neither failed texture is served a .dds")
    check("1 .dds served" in line and "2 without" in line, f"the serve counts both misses: {line!r}")
    enc.calls.clear()
    RF.serve_textures(dev, True, src, staging, enc)
    check(enc.calls == ["Badcheck_normal.png"], f"the next serve retries the failed encode instead of keeping it: {enc.calls}")
    try:
        RF.stage_complete(RF.CT.tree_sources(src), tmp / "self-contained", enc)
        check(False, "a self-contained release (a pack's) stops on a PNG without its .dds")
    except SystemExit:
        check(True, "a self-contained release (a pack's) stops on a PNG without its .dds")

print("== an HDRI's cube sibling is served beside its .hdr (#424) ==")


def radiance(path, note=b""):
    path.write_bytes(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n" + note + b"\n\n-Y 2048 +X 4096\n" + b"\x02\x02" * 8)


def fake_thumb(hdr, dst, sha=None):
    """A JPEG of no pixels whose comment names what it was made from (no ImageMagick here)."""
    made_from = f"{sha or RF.H.source_sha256(hdr)} {RF.H.RECIPE}".encode()
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(b"\xff\xd8\xff\xfe" + (len(made_from) + 2).to_bytes(2, "big") + made_from + b"\xff\xd9")


RF.H.thumbnail = fake_thumb
with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    enc = Stub(tmp / "cache")
    built = enc.calls
    src, staging, dev = tmp / "hdris", tmp / "staging", tmp / "dev"
    src.mkdir()
    dev.mkdir()
    rows = []
    for name in ("Noon", "Dusk", "Broken"):
        radiance(src / f"{name}_PureSky_v01.hdr", b"#bad" if name == "Broken" else b"#" + name.encode())
        rows.append({"id": name, "version": "v01", "identity": f"{name}_v01", "record": {},
                     "path": src / f"{name}_PureSky_v01.hdr"})
    hdris = dev / "hdris"

    def cubes_then_serve(rows):
        """--compressed --cubes: build, then serve."""
        RF.build_cubes(rows, staging, enc)
        return RF.serve_hdris(dev, True, rows, staging, enc)

    line = cubes_then_serve(rows)
    check(listing(hdris) == ["Broken_v01.hdr", "Dusk_v01.dds", "Dusk_v01.hdr", "Noon_v01.dds", "Noon_v01.hdr"],
          f"each stamped .hdr has its cube beside it, but the one that failed: {listing(hdris)}")
    check((hdris / "Noon_v01.dds").resolve() == (staging / "Noon_v01.dds").resolve(),
          "a served cube links to the staging tree")
    check(listing(src) == ["Broken_PureSky_v01.hdr", "Dusk_PureSky_v01.hdr", "Noon_PureSky_v01.hdr"],
          "the checkout's HDRIs folder is not written")
    check("2 of 3 cube(s)" in line, f"the serve says what it did: {line!r}")

    built.clear()
    radiance(src / "Noon_PureSky_v01.hdr", b"#a changed sky")      # restamped and rebuilt
    cubes_then_serve(rows)
    check(sorted(built) == ["Broken_PureSky_v01.hdr", "Noon_PureSky_v01.hdr"],
          f"only a changed sky's cube (and the failed one) is built again: {built}")
    check((hdris / "Dusk_v01.dds").is_file() and (hdris / "Noon_v01.dds").is_file(),
          "the cubes survive a restamp")

    cubes_then_serve(rows[:1])
    check(listing(hdris) == ["Noon_v01.dds", "Noon_v01.hdr"] and listing(staging) == ["Noon_v01.dds"],
          "a sky the checkout no longer holds loses its cube, served and staged")

    RF.serve_hdris(dev, False, rows[:1], staging, enc)
    check(listing(hdris) == ["Noon_v01.hdr"], "without --compressed no cube is served")

    built.clear()
    radiance(src / "Dusk_PureSky_v01.hdr", b"#a changed dusk")
    enc.up = False
    RF.build_cubes(rows[:2], staging, enc)
    enc.up = True
    check(built == [], f"without the compressor no cube is built: {built}")

    line = RF.serve_hdris(dev, True, rows[:2], staging, enc)
    check(built == [], f"the serve never runs the encoder (a deploy never waits on it): {built}")
    check(listing(hdris) == ["Dusk_v01.hdr", "Noon_v01.dds", "Noon_v01.hdr"],
          f"a built cube is served and a missing one is not: {listing(hdris)}")
    check("1 of 2 cube(s)" in line, f"the serve says how many: {line!r}")

    radiance(src / "Noon_PureSky_v01.hdr", b"#noon again")
    RF.serve_hdris(dev, True, rows[:1], staging, enc)
    check(listing(hdris) == ["Noon_v01.hdr"], "a cube of an earlier sky is not served")

print("the projection without Pillow or numpy")
# Stage's mirror check (platform #451) imports this module for working_tree_catalog() under a python3
# that may have neither: only the serve's thumbnails and .dds need them.
import subprocess  # noqa: E402
blocked = ("import sys; sys.modules.update(dict.fromkeys(['PIL', 'numpy'])); "
           f"sys.path.insert(0, {str(HERE)!r}); import serve_to_stage as S; S.working_tree_catalog()")
run = subprocess.run([sys.executable, "-c", blocked], capture_output=True, text=True)
check(run.returncode == 0, "working_tree_catalog() runs with Pillow and numpy missing"
      + (f": {run.stderr.strip().splitlines()[-1]}" if run.returncode else ""))

print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
