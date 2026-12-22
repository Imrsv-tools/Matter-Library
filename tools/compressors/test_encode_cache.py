#!/usr/bin/env python3
"""Units for compress_textures.py's encode cache, its determinism gate (prove_one) and staging
(stage): a texture encoded before is copied, not encoded again; a changed picture, another encoder
version or a damaged entry is encoded anew; two encodes that differ FAIL and leave nothing behind
as proof; --fresh encodes everything and compares it with the cache; a texture edited while it is
encoded is never kept; a copy from the cache is of the bytes it checked. Staging keeps a .dds that
holds its entry's bytes, rewrites one that does not, caches an HDRI's cube like a texture, removes
a .dds no source names, leaves nothing for a source that fails, and with build=False encodes nothing.

    uv run tools/compressors/test_encode_cache.py        exit 0 = PASS

Runs with a stand-in encoder (a shell script that copies its input and logs each run) and a cache
in a temp folder, so neither the pinned encoder nor library/dds_cache/ is touched.
"""
import json
import struct
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import compress_textures as CT  # noqa: E402

fails = []


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


def png(path: Path, payload: bytes) -> Path:
    """Enough of a PNG for png_dims (a 4x4 IHDR), then payload so two pictures can differ."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + struct.pack(">I", 13) + b"IHDR"
                     + struct.pack(">II", 4, 4) + bytes(5) + payload)
    return path


with tempfile.TemporaryDirectory(prefix="encode_cache_test_") as tmp:
    tmp = Path(tmp)
    runs = tmp / "runs.log"
    steady = tmp / "steady.sh"  # called as: -fd <bc> -miplevels <n> <src> <dst>
    steady.write_text(f'echo run >> "{runs}"\ncp "$5" "$6"\n')
    wobbly = tmp / "wobbly.sh"  # a different .dds every run
    wobbly.write_text(f'echo run >> "{runs}"\ncp "$5" "$6"\necho $RANDOM$RANDOM >> "$6"\n')
    CT.COMPRESSONATOR = str(steady)
    CT.PINNED.cache = tmp / "cache"

    class Stub:
        """The pinned encoder's stand-in for stage: the shell script for textures, a written sky for
        cubes; ready unless told otherwise."""
        cache, up, cubes = CT.PINNED.cache, True, []

        def ready(self):
            return self.up

        def texture(self, src, dst, bc, mips):
            if not CT._encode(src, dst, bc, mips):
                raise RuntimeError("the stand-in encoder failed")

        def cube(self, hdr, dst):
            self.cubes.append(hdr.name)
            if b"broken" in hdr.read_bytes():
                raise RuntimeError("the cube builder failed")
            dst.write_bytes(b"cube of " + hdr.read_bytes())

    stub = Stub()
    src_root, out = tmp / "textures", tmp / "out"
    mips = CT.full_miplevels(4, 4)
    tex = png(src_root / "a" / "a_basecolor.png", b"one")

    def encodes(fn):
        """fn()'s result, and how many times the stand-in encoder ran during it."""
        before = len(runs.read_text().splitlines()) if runs.exists() else 0
        result = fn()
        return result, len(runs.read_text().splitlines()) - before

    def prove(only=None, fresh=False):
        """The gate over the tree, as prove_tree runs it: (all ok, a record per texture)."""
        recs = []
        for src, rel in CT.tree_sources(src_root, only):
            _, bc = CT.classify(src.relative_to(src_root))
            ok, how, cached = CT.prove_one(src, out / rel, bc, mips, fresh)
            recs.append({"ok": ok, "how": how, "cached": cached})
        return all(r["ok"] for r in recs), recs

    def staged(src, rel="x.dds", root=None, **kw):
        """stage of one source with the stand-in: (its outcome dict, the .dds's path)."""
        root = root or tmp / "plain"
        return CT.stage([(src, Path(rel))], root, stub, **kw), root / rel

    (ok, _), n = encodes(prove)
    check(ok and n == 2, f"a new texture is encoded twice and proven (encodes: {n})")
    metas = list(CT.PINNED.cache.glob("*.json"))
    check(len(metas) == 1 and json.loads(metas[0].read_text())["proven"], "its proven encode is kept")

    (ok, recs), n = encodes(prove)
    check(ok and n == 0 and recs[0]["cached"], f"proven before: copied from the cache, not encoded (encodes: {n})")
    check((out / "a" / "a_basecolor.dds").read_bytes() == tex.read_bytes(), "the copy is the encoder's output")

    (st, plain), n = encodes(lambda: staged(tex, "a_basecolor.dds"))
    check(st["made"] == 1 and n == 0 and plain.read_bytes() == tex.read_bytes(),
          f"staging copies it too (encodes: {n})")
    (st, _), n = encodes(lambda: staged(tex, "a_basecolor.dds"))
    check(st["kept"] == 1 and n == 0, "a staged .dds that holds its entry's bytes is kept")
    plain.write_bytes(b"stale")
    (st, _), n = encodes(lambda: staged(tex, "a_basecolor.dds"))
    check(st["made"] == 1 and n == 0 and plain.read_bytes() == tex.read_bytes(),
          "one that does not is written from the entry, whatever its age: content decides, not mtime")

    png(tex, b"two")
    (ok, _), n = encodes(prove)
    check(ok and n == 2, f"a changed picture is encoded anew, twice (encodes: {n})")

    CT.PINNED_VERSION, pinned = "V0.0.0-test", CT.PINNED_VERSION
    (ok, _), n = encodes(prove)
    CT.PINNED_VERSION = pinned
    check(ok and n == 2, f"another encoder version is encoded anew (encodes: {n})")

    for dds in CT.PINNED.cache.glob("*.dds"):
        dds.write_bytes(b"damaged")
    (ok, _), n = encodes(prove)
    check(ok and n == 2, f"a damaged entry is dropped and encoded anew (encodes: {n})")
    (ok, _), n = encodes(prove)
    check(ok and n == 0, f"... and the entry is whole again (encodes: {n})")

    sky = tmp / "skies" / "Sky_v01.hdr"
    sky.parent.mkdir()
    sky.write_bytes(b"a sky")
    st, cube = staged(sky, "Sky_v01.dds", tmp / "cubes")
    check(st["made"] == 1 and stub.cubes == ["Sky_v01.hdr"] and cube.read_bytes() == b"cube of a sky",
          "an HDRI's cube is built once")
    cube.unlink()
    st, _ = staged(sky, "Sky_v01.dds", tmp / "cubes")
    check(st["made"] == 1 and stub.cubes == ["Sky_v01.hdr"] and cube.read_bytes() == b"cube of a sky",
          "... and kept in the encode cache like a texture: staged again, it is not built again")
    st, _ = staged(sky, "Sky_v01.dds", tmp / "elsewhere", build=False)
    check(st["made"] == 1 and stub.cubes == ["Sky_v01.hdr"], "build=False stages what the cache holds")
    other = tmp / "skies" / "Other_v01.hdr"
    other.write_bytes(b"another sky")
    st, gone = staged(other, "Other_v01.dds", tmp / "cubes", build=False)
    check(st["missed"] and "encode cache" in st["missed"][0] and stub.cubes == ["Sky_v01.hdr"]
          and not gone.exists() and st["removed"] == 1 and not cube.exists(),
          "... and builds nothing: a source the cache lacks is missed; Sky_v01.dds, named by no source, is removed")
    broken = tmp / "skies" / "Broken_v01.hdr"
    broken.write_bytes(b"broken sky")
    (tmp / "cubes" / "Broken_v01.dds").write_bytes(b"an earlier cube")
    st, left = staged(broken, "Broken_v01.dds", tmp / "cubes")
    check(len(st["missed"]) == 1 and "the cube builder failed" in st["missed"][0] and not left.exists(),
          "a source that fails is missed and leaves no .dds behind, not even an earlier one")
    stub.up = False
    st, _ = staged(png(tmp / "new" / "n_roughness.png", b"new"), "n_roughness.dds", tmp / "new-out")
    check(st["missed"] and "encoder is missing" in st["missed"][0], "without the encoder a new source is missed")
    stub.up = True

    rough = png(src_root / "b" / "b_roughness.png", b"three")
    (st, _), n = encodes(lambda: staged(rough, "b_roughness.dds"))
    check(st["made"] == 1 and n == 1, f"staging encodes a new texture once, unproven (encodes: {n})")
    (ok, _), n = encodes(prove)
    check(ok and n == 1, f"the gate then encodes it once: the earlier encode is the other run (encodes: {n})")

    CT.COMPRESSONATOR = str(wobbly)
    normal = png(src_root / "c" / "c_normal.png", b"four")
    (ok, recs), _ = encodes(prove)
    bad = [r for r in recs if not r["ok"]]
    check(not ok and len(bad) == 1 and "NON-DETERMINISTIC" in bad[0]["how"],
          "an encoder whose two runs differ FAILs the gate")
    check(CT._cache_read(CT._cache_key(CT.sha256(normal), "BC5", mips), CT.PINNED.cache) is None,
          "... and nothing of it is kept")

    (ok, recs), n = encodes(lambda: prove(only="a_basecolor", fresh=True))
    check(not ok and "earlier run" in recs[0]["how"],
          "--fresh re-encodes a proven texture and FAILs when the encoder now gives other bytes")
    CT.COMPRESSONATOR = str(steady)
    (ok, _), n = encodes(lambda: prove(only="a_basecolor", fresh=True))
    check(ok and n == 2, f"--fresh with a steady encoder: encoded twice, proven again (encodes: {n})")
    (st, _), n = encodes(lambda: staged(tex, "a_basecolor.dds"))
    check(not st["missed"] and n == 0, f"then staging copies that re-proven encode, no third encode (encodes: {n})")

    # Another session edits a texture while it is encoded: the output is not the old bytes' encode
    editor = tmp / "editor.sh"  # encodes what it reads, then the picture changes
    editor.write_text(f'echo run >> "{runs}"\ncp "$5" "$6"\necho edited >> "$5"\n')
    CT.COMPRESSONATOR = str(editor)
    edited = png(src_root / "d" / "d_roughness.png", b"five")
    before = set(CT.PINNED.cache.iterdir())
    (st, served), n = encodes(lambda: staged(edited, "d_roughness.dds"))
    check(st["made"] == 1 and n == 1 and served.is_file() and set(CT.PINNED.cache.iterdir()) == before,
          f"a texture edited while it is encoded is staged but not kept in the cache (encodes: {n})")
    (ok, recs), _ = encodes(lambda: prove(only="d_roughness"))
    check(not ok and "changed while it was encoded" in recs[0]["how"] and set(CT.PINNED.cache.iterdir()) == before,
          "... and the gate FAILs it (not as NON-DETERMINISTIC), keeping nothing")
    CT.COMPRESSONATOR = str(steady)

    # Another session replaces an entry between the cache's check and the copy
    real_read = CT._cache_read

    def read_then_replaced(key, cache):
        hit = real_read(key, cache)
        if hit:
            (cache / f"{key}.dds").write_bytes(b"another session's bytes")
        return hit

    CT._cache_read = read_then_replaced
    (st, swapped), n = encodes(lambda: staged(tex, "a_basecolor.dds", tmp / "swapped"))
    CT._cache_read = real_read
    check(st["made"] == 1 and n == 0 and swapped.read_bytes() == tex.read_bytes(),
          "a copy from the cache is of the bytes it checked, whatever replaced the entry since")

    check(not list(CT.PINNED.cache.glob(".*")), "no half-written file is left in the cache")
    check(not [p for p in out.rglob(".again-*")], "no second-encode folder is left beside the outputs")
    check(not [p for p in tmp.rglob(".encoding-*")], "no encoding folder is left beside a staged .dds")

print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
