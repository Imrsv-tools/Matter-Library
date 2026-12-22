#!/usr/bin/env python3
"""Units for the HDRI kind (Phase14 14.1): the HDRI check, the lockfile's `hdris` list and
`default_hdri`, the projector's schema rule (3 only when HDRIs are listed, Q-P14-2) and the
freeze guard. Every red case asserts its REASON, not only that it failed.

    uv run tools/validators/test_hdri.py        exit 0 = PASS
"""
import json
import os
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "converters"))
sys.path.insert(0, str(HERE.parent / "releases"))
import validate_manifest as vm  # noqa: E402
import project_runtime_catalog as prc  # noqa: E402
import freeze_release as fr  # noqa: E402

fails = []


def check(cond, what):
    print(f"  [{'PASS' if cond else 'FAIL'}] {what}")
    if not cond:
        fails.append(what)


def header(width=4096, height=2048, fmt="32-bit_rle_rgbe") -> bytes:
    return f"#?RADIANCE\nFORMAT={fmt}\nEXPOSURE=1.0\n\n-Y {height} +X {width}\n".encode() + b"\x02\x02" * 8


def has(errs, word):
    return any(word in e for e in errs)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    lib = root / "MatterLibrary"
    hdris = lib / "hdris"
    hdris.mkdir(parents=True)
    good = hdris / "IndustrialSunset02_PureSky_v01.hdr"
    good.write_bytes(header())

    print("== check_hdri ==")
    check(vm.check_hdri(good) == [], "a 4096 x 2048 RGBE file with a conforming name passes")
    small = hdris / "Small_PureSky_v01.hdr"
    small.write_bytes(header(2048, 1024))
    check(has(vm.check_hdri(small), "size 2048 x 1024"), "a 2k file is refused for its size")
    xyze = hdris / "Xyze_PureSky_v01.hdr"
    xyze.write_bytes(header(fmt="32-bit_rle_xyze"))
    check(has(vm.check_hdri(xyze), "FORMAT="), "an XYZE file is refused for its format")
    badname = hdris / "industrial_sunset_02_puresky_4k.hdr"
    badname.write_bytes(header())
    check(has(vm.check_hdri(badname), "is not <Name>_<Variant>_vNN"), "a source's own name is refused")
    pointer = hdris / "Pointer_PureSky_v01.hdr"
    pointer.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:00\nsize 16086915\n")
    check(has(vm.check_hdri(pointer), "not a Radiance"), "an un-fetched LFS pointer is refused, not passed")
    check(vm.hdri_id_version(good) == ("IndustrialSunset02_PureSky", "v01"), "id and version parse from the name")

    print("== lockfile + projection ==")
    (lib / "materials" / "natural" / "stone").mkdir(parents=True)
    (lib / "materials" / "natural" / "stone" / "Granite_Polished_Clean_Base_s1_v01.mtlx").write_text("<materialx/>")
    rel = root / "library" / "releases"
    rel.mkdir(parents=True)
    mats = ("materials:\n  - id: natural/stone/Granite_Polished_Clean_Base_s1\n"
            "    version: v01\n    status: draft\n")
    plain = rel / "matterlib-9.0.0.lock.yaml"
    plain.write_text("release: 9.0.0\n" + mats)
    cat = prc.build_catalog(plain, lib / "materials")
    check(cat["schema_version"] == 2 and "hdris" not in cat and "default_hdri" not in cat,
          "a lockfile without HDRIs projects at schema 2, with no hdris key (Q-P14-2)")

    with_h = rel / "matterlib-9.1.0.lock.yaml"
    with_h.write_text("release: 9.1.0\n" + mats + "hdris:\n  - id: IndustrialSunset02_PureSky\n"
                      "    version: v01\n    status: draft\ndefault_hdri: IndustrialSunset02_PureSky\n")
    cat = prc.build_catalog(with_h, lib / "materials")
    entry = (cat.get("hdris") or [{}])[0]
    check(cat["schema_version"] == 3, "a lockfile with HDRIs projects at schema 3")
    check(entry.get("payload_path") == "hdris/IndustrialSunset02_PureSky_v01.hdr"
          and entry.get("thumbnail_path") == "thumbnails/hdris/IndustrialSunset02_PureSky_v01.jpg"
          and entry.get("creator_selectable") is True and entry.get("display_name") == "IndustrialSunset02_PureSky",
          "the HDRI entry carries its payload, thumbnail, display name and creator_selectable")
    check(cat.get("default_hdri") == "IndustrialSunset02_PureSky", "the catalog names its default HDRI")
    (root / "library" / "hdris.yaml").write_text("published_drop_variant: PureSky\n")
    cat = prc.build_catalog(with_h, lib / "materials")
    entry = (cat.get("hdris") or [{}])[0]
    check(entry.get("id") == "IndustrialSunset02" and entry.get("display_name") == "IndustrialSunset02"
          and entry.get("payload_path") == "hdris/IndustrialSunset02_v01.hdr"
          and entry.get("thumbnail_path") == "thumbnails/hdris/IndustrialSunset02_v01.jpg"
          and cat.get("default_hdri") == "IndustrialSunset02",
          "a release catalog names its HDRIs and its default by their published names (RD-LBL-5, #426)")
    (root / "library" / "hdris.yaml").unlink()
    check(not any(k in json.dumps(cat) for k in ("provenance", "license", "evidence")),
          "no provenance reaches the catalog (no_projection_guard's rule)")

    unlisted = rel / "matterlib-9.2.0.lock.yaml"
    unlisted.write_text(with_h.read_text().replace("default_hdri: IndustrialSunset02_PureSky",
                                                   "default_hdri: Nowhere_PureSky"))
    try:
        prc.build_catalog(unlisted, lib / "materials")
        check(False, "a default naming no listed HDRI is refused")
    except ValueError as exc:
        check("default_hdri 'Nowhere_PureSky' names no listed HDRI" in str(exc),
              "a default naming no listed HDRI is refused, for that reason")

    wrong = rel / "matterlib-9.3.0.lock.yaml"
    wrong.write_text(with_h.read_text().replace("IndustrialSunset02_PureSky", "Small_PureSky"))
    try:
        prc.build_catalog(wrong, lib / "materials")
        check(False, "a listed HDRI of the wrong size is refused")
    except ValueError as exc:
        check("size 2048 x 1024" in str(exc), "a listed HDRI of the wrong size is refused, for its size")


# ---------------------------------------------------------------- Phase16 16.2: the stamp
import hdris as H  # noqa: E402
import serve_to_stage as sts  # noqa: E402

print("== the facts (Phase16, RD-P16-2) ==")
record = {
    "status": "candidate",
    "provenance": {"license": "CC0-1.0"},
    "credit": {"source": "Poly Haven", "source_url": "https://polyhaven.com", "asset_id": "x",
               "asset_url": "https://polyhaven.com/a/x", "name": "Ünïcode Sky (Pure Sky)",
               "authors": [{"name": "A Person", "role": "Original"}, {"name": "B", "role": "Sky edits"}],
               "sponsors": [{"id": "1", "name": "S", "url": "https://s.example"}],
               "info": "Edited sky-only version of [Snow Field 2](https://polyhaven.com/a/snow_field_2)."},
    "tagging": {"categories": ["midday"], "attributes": {"weather": "clear"}},
}
row = {"id": "Test_PureSky", "version": "v01", "record": record}
f = H.facts(row)
check(f["contributor"] == "MatterBot" and f["licence"] == "CC0-1.0" and "name" not in f
      and f["credit"]["title"] == "Ünïcode Sky (Pure Sky)",
      "an HDRI's contributor is MatterBot, its licence comes from its record, and the source's title is credit, not a name (RD-LBL-1)")
check(f["credit"]["edited_from_name"] == "Snow Field 2"
      and f["credit"]["edited_from_url"] == "https://polyhaven.com/a/snow_field_2"
      and f["credit"]["edited_from"].startswith("Edited sky-only"),
      "edited_from is published as a name and an address beside the Markdown line (RD-P16-3)")
check("asset_id" not in f["credit"], "the credit keeps the site file's shape (A9): no asset_id")
check(f["group"] == "hdris" and f["when"] == "midday" and f["sky"] == "clear",
      "the facts carry Phase15's group, when and sky")
check(H.facts({**row, "record": {**record, "contributor": "someone"}})["contributor"] == "someone",
      "a record naming its own contributor wins over MatterBot")
check("licence" not in H.facts({**row, "record": {k: v for k, v in record.items() if k != "provenance"}}),
      "a record with no licence publishes none (an absent field means not known yet)")

print("== the stamp (Phase16, RD-P16-12) ==")
with tempfile.TemporaryDirectory() as tmp:
    src, dst = Path(tmp) / "Test_PureSky_v01.hdr", Path(tmp) / "served" / "Test_PureSky_v01.hdr"
    pixels = bytes(range(256)) * 64
    src.write_bytes(header() + pixels)
    before = src.read_bytes()
    H.stamp(src, dst, f)
    sha = H.source_sha256(src)
    want = {**f, "credit": {k: v for k, v in f["credit"].items() if k != "edited_from"}, "source_sha256": sha}
    check(H.read_stamp(dst) == want, "a stamped header reads back as the facts and the source's sha256")
    check(src.read_bytes() == before, "the source is untouched (the repo keeps its bytes)")
    out = dst.read_bytes()
    check(out.split(b"\n\n", 1)[1] == before.split(b"\n\n", 1)[1],
          "everything after the header is the source's own bytes")
    check(out.startswith(b"#?RADIANCE\nFORMAT=32-bit_rle_rgbe\nEXPOSURE=1.0\nMATTER_ID=Test_PureSky\n"),
          "the source's header lines come first, the MATTER_ lines after them")
    check(out.count(b"MATTER_CREDIT_AUTHOR=") == 2 and b"MATTER_CREDIT_SPONSOR=" in out,
          "a fact with several values repeats its key")
    check(vm.check_hdri(dst) == vm.check_hdri(src),
          "the stamped copy passes the HDRI check exactly as its source does")
    check(H.stamp_current(sha, dst, f), "a fresh stamp is current")
    check(H.source_sha256(dst) == sha, "a stamped copy has its source's sha256 (its MATTER_ lines left out)")
    again = Path(tmp) / "again.hdr"
    H.stamp(dst, again, f)
    check(again.read_bytes() == out, "stamping a stamped file replaces its MATTER_ lines (idempotent)")
    renamed = {**f, "credit": {**f["credit"], "title": "Another Title"}}
    check(not H.stamp_current(sha, dst, renamed), "a changed record makes the stamp stale, with no clock")
    old = dst.stat().st_mtime - 3600
    src.write_bytes(header() + bytes(reversed(range(256))) * 64)
    os.utime(src, (old, old))      # replaced by an older file, as `cp -p` or `rsync -t` leaves it
    check(not H.stamp_current(H.source_sha256(src), dst, f),
          "a source replaced by other pixels with an older time makes the stamp stale")
    src.write_bytes(before)
    try:
        H.stamp(src, dst, {**f, "contributor": "two\nlines"})
        check(False, "a value with a line break is refused")
    except ValueError as exc:
        check("line break" in str(exc), "a value with a line break is refused, for that reason")

print("== the catalog and the header agree, on the tree ==")
entries, _ = sts.working_tree_hdris()
facts = {h["id"]: H.facts(h) for h in H.on_disk()}
agree = [e["id"] for e in entries
         if all(e.get(k) == facts[e["id"]].get(k)
                for k in ("group", "when", "sky", "licence", "contributor", "credit"))]
check(entries and len(agree) == len(entries),
      f"every served HDRI entry carries its facts ({len(agree)} of {len(entries)})")
check(len(entries) == len(H.on_disk()) and all(e["creator_selectable"] for e in entries),
      "every HDRI on disk is listed once, to choose from, and nothing else is (no old names)")
check(all(e.get("contributor") and e.get("licence") and e.get("credit") for e in entries),
      "every served HDRI entry has a contributor, a licence and a credit")


# ---------------------------------------------------------------- #426: a release carries its HDRIs
import struct  # noqa: E402
import stage_release as sr  # noqa: E402
import activate_release as ar  # noqa: E402
import promote_release as pr  # noqa: E402
sys.path.insert(0, str(HERE.parent / "compressors"))
import hdri_cube as HC  # noqa: E402


def fake_cube(hdr: Path, dst: Path) -> None:
    """A file shaped as the encoder's cube of a 4096 x 2048 sky (2048 faces, every mip), without
    the encoder: the header, then zeros to the six faces' length (sparse)."""
    size, mips = 2048, HC.CT.full_miplevels(2048, 2048)
    head = bytearray(124)
    struct.pack_into("<7I", head, 0, 124, 0x100F, size, size, 0, 0, mips)
    struct.pack_into("<II4s", head, 72, 32, 0x4, b"DX10")
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("wb") as fh:
        fh.write(b"DDS " + bytes(head) + struct.pack("<5I", 95, 3, 0x4, 1, 0))
        fh.truncate(148 + 6 * HC._mip_bytes(size))


def fake_thumb(hdr: Path, dst: Path, sha: str | None = None) -> None:
    """A JPEG of no pixels whose comment names what it was made from, as hdris.thumbnail's does."""
    made_from = f"{sha or H.source_sha256(hdr)} {H.RECIPE}".encode()
    dst.parent.mkdir(parents=True, exist_ok=True)
    dst.write_bytes(b"\xff\xd8\xff\xfe" + (len(made_from) + 2).to_bytes(2, "big") + made_from + b"\xff\xd9")


print("== a release with HDRIs: stage, freeze, activate, promote (#426) ==")
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / "MatterLibrary" / "hdris").mkdir(parents=True)
    src = root / "MatterLibrary" / "hdris" / "IndustrialSunset02_PureSky_v01.hdr"
    src.write_bytes(header() + bytes(range(256)) * 4)
    mtlx = root / "MatterLibrary" / "materials" / "natural" / "stone"
    mtlx.mkdir(parents=True)
    (mtlx / "Granite_Polished_Clean_Base_s1_v01.mtlx").write_text("<materialx/>")
    (root / "library" / "hdris.yaml").parent.mkdir(parents=True)
    (root / "library" / "hdris.yaml").write_text("default: IndustrialSunset02_PureSky\npublished_drop_variant: PureSky\n")
    recs = root / "library" / "provenance" / "sources" / "hdris"
    recs.mkdir(parents=True)
    (recs / "IndustrialSunset02_PureSky.yaml").write_text("status: approved\nprovenance:\n  license: CC0-1.0\n")
    rel = root / "library" / "releases"
    rel.mkdir(parents=True)
    lock_text = ("release: 9.1.0\nmaterials:\n  - id: natural/stone/Granite_Polished_Clean_Base_s1\n"
                 "    version: v01\n    status: {m}\nhdris:\n  - id: IndustrialSunset02_PureSky\n"
                 "    version: v01\n    status: {h}\ndefault_hdri: IndustrialSunset02_PureSky\n")
    lock = rel / "matterlib-9.1.0.lock.yaml"
    lock.write_text(lock_text.format(m="draft", h="draft"))   # draft: projected with no provenance
    (rel / "matterlib-9.1.0.catalog.json").write_text(
        prc.project_to_string(lock, root / "MatterLibrary" / "materials"))
    staging = root / "library" / "staging" / "matterlib-9.1.0"

    class Cubes:
        """The pinned encoder's stand-in for cubes (fake_cube), with an encode cache of its own."""
        cache, built = root / "dds_cache", []

        def ready(self):
            return True

        def cube(self, hdr, dst):
            self.built.append(hdr.name)
            fake_cube(hdr, dst)

    cubes = Cubes()
    listed = sr.release_hdris(root, "9.1.0")

    def stage_hdris(folder, encoder):
        """The HDRIs of an approved release's staging (stage_release.build)."""
        return H.serve(listed, folder, folder / "hdris", encoder)

    thumbnail, H.thumbnail = H.thumbnail, fake_thumb
    try:
        check(stage_hdris(staging, cubes)["missed"] == [] and cubes.built,
              "staging the release's HDRIs misses no cube")
        cubes.built.clear()
        again = stage_hdris(staging, cubes)
        check((again["stamped"], again["pictured"], cubes.built) == (0, 0, []),
              f"a second staging remakes nothing that is current: {again}")
        reused = root / "reused"
        check(stage_hdris(reused, cubes)["missed"] == [] and not cubes.built
              and (reused / "hdris" / "IndustrialSunset02_v01.dds").read_bytes()
              == (staging / "hdris" / "IndustrialSunset02_v01.dds").read_bytes(),
              "a cube built before (by a serve or a release) is staged from the encode cache, with no encoder run")

        class Failing(Cubes):
            cache = root / "empty_cache"

            def cube(self, hdr, dst):
                raise RuntimeError("the encoder failed")
        missed = stage_hdris(root / "failed", Failing())["missed"]
        check(len(missed) == 1 and "the encoder failed" in missed[0] and not (root / "failed" / "hdris" / "IndustrialSunset02_v01.dds").exists(),
              "a cube the encoder fails on is reported as missed, and no file is left for it")
    finally:
        H.thumbnail = thumbnail
    hdr, dds = staging / "hdris" / "IndustrialSunset02_v01.hdr", staging / "hdris" / "IndustrialSunset02_v01.dds"
    jpg = staging / "thumbnails" / "hdris" / "IndustrialSunset02_v01.jpg"
    check(hdr.is_file() and dds.is_file() and jpg.is_file(),
          "staging writes each listed HDRI by its published name: the stamped .hdr, its cube and its thumbnail")
    check(H.read_stamp(hdr).get("id") == "IndustrialSunset02" and H.read_stamp(hdr).get("licence") == "CC0-1.0",
          "the staged .hdr is stamped with the HDRI's facts, as the dev serve stamps it")
    check(H.check(listed, staging) == [], "a complete HDRI staging verifies clean")
    good_hdr = hdr.read_bytes()
    H.stamp(src, hdr, {**H.read_stamp(hdr), "licence": "CC-BY-4.0"})
    check(any("stamp" in e for e in H.check(listed, staging)),
          "a staged .hdr whose stamp says other than the HDRI's facts fails verify, for its stamp")
    hdr.write_bytes(good_hdr)
    good_dds = dds.read_bytes()
    with dds.open("r+b") as fh:
        fh.truncate(1000)
    check(any("cube" in e for e in H.check(listed, staging)),
          "a broken cube fails verify, for its cube")
    dds.write_bytes(good_dds)
    jpg.unlink()
    check(any("thumbnail" in e for e in H.check(listed, staging)),
          "a missing thumbnail fails verify")
    fake_thumb(src, jpg)

    rec = fr.compute_freeze(root, "9.1.0", staging)
    paths = {cat: [e["path"] for e in rec["files"].get(cat, [])] for cat in ("hdris", "dds")}
    check(paths["hdris"] == ["library/staging/matterlib-9.1.0/hdris/IndustrialSunset02_v01.hdr"]
          and paths["dds"] == ["library/staging/matterlib-9.1.0/hdris/IndustrialSunset02_v01.dds"]
          and {"hdris_set", "dds_set"} <= set(rec["payload_sha256"]),
          "the freeze hashes the staged .hdr as its own `hdris` category, and its cube with the .dds")
    check(fr.verify_freeze(root, rec, staging) == [], "the freeze verifies against its staging tree")
    hdr.write_bytes(good_hdr + b"x")
    check(any("hdris_set" in e for e in fr.verify_freeze(root, rec, staging)), "a changed .hdr fails the freeze verify")
    hdr.unlink()
    check(any("cannot recompute" in e and "IndustrialSunset02_v01.hdr" in e
              for e in fr.verify_freeze(root, rec, staging)), "a missing .hdr fails the freeze verify, naming it")
    hdr.write_bytes(good_hdr)
    dds.unlink()
    check(any("dds_set" in e for e in fr.verify_freeze(root, rec, staging)), "a missing cube fails the freeze verify")
    dds.write_bytes(good_dds)
    check(fr.main(["compute", "9.1.0", "--repo-root", str(root)]) != 0,
          "a release that lists HDRIs is not frozen without its staging tree")

    (rel / "matterlib-9.1.0.freeze.json").write_text(json.dumps(rec))
    approval = rel / "matterlib-9.1.0.approval.json"
    approval.write_text(json.dumps(pr.build_approval("9.1.0", rec, "test", "2026-11-16", "matterlib-9.1.0.freeze.json")))
    runtime = root / "runtime"
    inst = runtime / "releases" / "matterlib-9.1.0"
    import shutil  # noqa: E402
    shutil.copytree(staging, inst)
    shutil.copy2(rel / "matterlib-9.1.0.catalog.json", inst)

    def frozen_check():
        return next((r for r in ar.check_install_ready(root, runtime, "9.1.0", approval) if r[0] == "files-frozen"),
                    ("files-frozen", False, "no files-frozen check"))
    check(frozen_check()[1], "an install of the staged release passes the per-file freeze check (.hdr and .dds)")
    (inst / "hdris" / "IndustrialSunset02_v01.hdr").write_bytes(good_hdr + b"x")
    check(not frozen_check()[1], "activation refuses an installed .hdr that is not the frozen one")
    (inst / "hdris" / "IndustrialSunset02_v01.hdr").write_bytes(good_hdr)
    (inst / "hdris" / "IndustrialSunset02_v01.dds").unlink()
    check(not frozen_check()[1], "activation refuses an install missing a frozen cube")

    lock.write_text(lock_text.format(m="approved", h="approved"))
    check(pr._all_entries_approved(lock)[0], "a release whose HDRIs are approved may be promoted")
    lock.write_text(lock_text.format(m="approved", h="draft"))
    ok, detail = pr._all_entries_approved(lock)
    check(not ok and "hdris:IndustrialSunset02_PureSky='draft'" in detail,
          "promotion refuses a release that lists a draft HDRI, naming it")

print("RESULT:", "ALL PASS" if not fails else f"{len(fails)} FAIL")
sys.exit(1 if fails else 0)
