"""The library's HDRIs, as the dev install and the website's snapshot both read them (Phase14).

One list, one default and one thumbnail recipe, shared by ``serve_to_stage.py`` (the dev
install) and ``build_snapshot.py`` (the site file), so the two never disagree:

* ``on_disk()``: every HDRI file in ``MatterLibrary/hdris/``, each checked by the library's HDRI
  check (``validate_manifest.check_hdri``) and paired with its record in
  ``library/provenance/sources/hdris/`` (its status, credit and tagging). A file that fails the
  check refuses the caller, as a missing payload does.
* ``default()``: the HDRI a new scene starts with, named once in ``library/hdris.yaml`` (A3).
* ``thumbnail(src, dst)``: a 2:1 picture made from the HDRI, tone-mapped; never stored in git
  (RD-MP-6). JPEG or WebP by ``dst``'s extension.
* ``facts(hdri)``: what the HDRI says it is (Phase16, RD-P16-2): id, version, name, licence,
  contributor, its full ``credit`` in the site file's shape (A9), and Phase15's group, when and
  sky. The dev catalog's entry and the header ``stamp`` both take it, so the two cannot disagree.
* ``stamp(src, dst, facts)``: a copy of the HDRI with those facts in its Radiance header, one
  ``MATTER_`` line per fact, and the sha256 of the source it was made from; the pixels are the
  source's bytes. Made only in a served copy, never in the repo (RD-P16-12). ``read_stamp(path)``
  reads them back.
* ``serve(listed, folder, ...)``: the served files of each HDRI in a release folder (platform
  #565): its stamped ``.hdr`` and thumbnail at the catalog's paths (``payload_path``,
  ``thumbnail_path``), and its cube beside the ``.hdr``; ``check(listed, folder)`` says what is
  wrong with them. Both the dev install (``release_folder.py``) and an approved release's staging
  (``stage_release.py``) make them here, by one rule: a file is current when it was made from its
  source's bytes as they are (their sha256, in the stamp or the JPEG's comment), never by a clock.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools" / "validators"))
import validate_manifest as vm  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "converters"))
import groups as G  # noqa: E402  (Phase15: the HDRI group, and when and sky from the record)
sys.path.insert(0, str(REPO / "tools" / "releases"))
import atomic_write as AW  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "compressors"))   # compress_textures and hdri_cube, where used

# Under a repo root: the HDRIs, their records and the library-wide settings.
HDRIS = Path("MatterLibrary") / "hdris"
RECORDS = Path("library") / "provenance" / "sources" / "hdris"
SETTINGS = Path("library") / "hdris.yaml"
THUMBNAIL = "1024x512"                     # 2:1, the HDRI's own shape
# The tone curve, in linear light, before sRGB: exposure 0.6 into Reinhard (u / (1 + u)), then
# saturation +35 % and a gentle contrast. A plain conversion clips everything above 1.0 (a sun is
# thousands) into a white disc; this matches Poly Haven's own preview (Phase14 14.1), and holds
# across all 59 Pure Skies (14.2).
TONE = ["-fx", "(0.6*u)/(1+0.6*u)", "-colorspace", "sRGB", "-modulate", "100,135",
        "-sigmoidal-contrast", "2,50%"]
QUALITY = "88"

# Phase16 (RD-P16-11): who brought the library's own HDRIs into it. Poly Haven's people stay in
# each one's credit (RD-P16-6). A record naming its own contributor wins (an HDRI someone else
# gives, once the library takes contributions).
CONTRIBUTOR = "MatterBot"
# The credit fields the site file publishes (A9), in its shape.
CREDIT_KEYS = ("source", "source_url", "asset_url", "authors", "sponsors")
# Poly Haven's `info` names the HDRI an edit was made from as one Markdown link (all 59, measured).
EDITED_FROM = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
# The header (RD-P16-2): one line per fact, `MATTER_<FIELD>=<value>`, a field's name mirroring the
# catalog's. Credit fields are `MATTER_CREDIT_<FIELD>`; a field with several values (authors,
# sponsors) repeats its key, each value one JSON object. Readers skip header lines they do not know.
PREFIX = "MATTER_"
SCALARS = ("id", "version", "licence", "contributor", "group", "when", "sky",   # no "name": RD-LBL-1
           "source_sha256")   # a stamp's own: the source it was made from (platform #565)
CREDIT_SCALARS = ("title", "source", "source_url", "asset_url", "edited_from_name", "edited_from_url")
CREDIT_LISTS = {"authors": "AUTHOR", "sponsors": "SPONSOR"}


def settings(root: Path = REPO) -> dict:
    """library/hdris.yaml under ``root`` ({} when there is none)."""
    path = root / SETTINGS
    return (yaml.safe_load(path.read_text(encoding="utf-8")) or {}) if path.is_file() else {}


def published(source_id: str, drop: str | None) -> str:
    """The id the library publishes for a source HDRI id (RD-LBL-5): ``<Name>_<Variant>`` without
    the Variant ``drop`` names (``AristeaWreck_PureSky`` -> ``AristeaWreck``); unchanged when
    ``drop`` is unset or is not its Variant. The source file keeps its name either way."""
    name, _, variant = source_id.partition("_")
    return name if drop and variant == drop else source_id


def on_disk(root: Path = REPO) -> list[dict]:
    """Every HDRI on disk under ``root``: id and identity as PUBLISHED (RD-LBL-5; the source's own
    when ``published_drop_variant`` is unset), source_id, version, path (the source file) and
    record ({} if none; keyed by the source id)."""
    folder = root / HDRIS
    files = sorted((p for p in folder.iterdir() if p.is_file()), key=lambda p: p.parts) if folder.is_dir() else []
    drop = settings(root).get("published_drop_variant")
    out = []
    for hdr in files:
        errs = vm.check_hdri(hdr)
        if errs:
            raise SystemExit(f"{hdr.relative_to(root)}: {'; '.join(errs)}")
        hid, version = vm.hdri_id_version(hdr)
        rec_path = root / RECORDS / f"{hid}.yaml"
        record = (yaml.safe_load(rec_path.read_text(encoding="utf-8")) or {}) if rec_path.is_file() else {}
        pid = published(hid, drop)
        out.append({"id": pid, "source_id": hid, "version": version, "identity": f"{pid}_{version}",
                    "path": hdr, "record": record})
    seen = [h["identity"] for h in out]
    if len(seen) != len(set(seen)):
        raise SystemExit(f"{SETTINGS}: published_drop_variant makes two HDRIs one name")
    return out


def default(listed: list[dict]) -> str | None:
    """The default HDRI's published id. The setting names the source id (RD-LBL-5); one that names
    no listed HDRI is refused."""
    name = settings().get("default")
    by_source = {h.get("source_id", h["id"]): h["id"] for h in listed}
    if listed and name not in by_source:
        raise SystemExit(f"{SETTINGS}: default {name!r} names no HDRI on disk")
    return by_source.get(name, name)


# What a thumbnail is made by: a change to the size, the tone or the quality is another picture.
RECIPE = hashlib.sha256(json.dumps([THUMBNAIL, TONE, QUALITY]).encode()).hexdigest()[:16]


def payload_path(identity: str) -> str:
    """An HDRI's stamped copy in a release folder, catalog-relative (RuntimeCatalog.md)."""
    return f"hdris/{identity}.hdr"


def thumbnail_path(identity: str) -> str:
    """An HDRI's thumbnail in a release folder, catalog-relative (RuntimeCatalog.md)."""
    return f"thumbnails/hdris/{identity}.jpg"


def cube_path(identity: str) -> str:
    """An HDRI's cube in a release folder, beside its stamped copy."""
    return f"hdris/{identity}.dds"


def thumbnail(src: Path, dst: Path, sha: str | None = None) -> None:
    """Make dst (.jpg or .webp) from the HDRI src, tone-mapped, written atomically. Its comment
    names what it was made from (``source_sha256``, ``RECIPE``), so ``thumbnail_current`` can tell."""
    magick = shutil.which("magick")
    if not magick:
        raise SystemExit("ImageMagick's `magick` is needed to make HDRI thumbnails")
    dst.parent.mkdir(parents=True, exist_ok=True)
    made_from = f"{sha or source_sha256(src)} {RECIPE}"
    with AW.replacing(dst) as tmp:  # the format from dst's suffix: the temp's own is .tmp
        subprocess.run([magick, str(src), "-resize", THUMBNAIL + "!", *TONE, "-quality", QUALITY,
                        "-set", "comment", made_from, f"{dst.suffix[1:]}:{tmp}"], check=True)


def _jpeg_comment(path: Path) -> str | None:
    """A JPEG's comment (its COM segment), or None."""
    data = path.read_bytes()
    i = 2 if data[:2] == b"\xff\xd8" else len(data)
    while i + 4 <= len(data) and data[i] == 0xFF and data[i + 1] != 0xDA:   # up to the pixels
        size = int.from_bytes(data[i + 2:i + 4], "big")
        if data[i + 1] == 0xFE:
            return data[i + 4:i + 2 + size].decode("latin-1")
        i += 2 + size
    return None


def thumbnail_current(src_sha: str, dst: Path) -> bool:
    """True when dst is the thumbnail of the source whose sha256 is src_sha, by this recipe."""
    return dst.is_file() and _jpeg_comment(dst) == f"{src_sha} {RECIPE}"


# ------------------------------------------------------------------ Phase16: what it says it is

def credit(record: dict) -> dict:
    """The HDRI's credit in the site file's shape (A9): source, its address, the HDRI's page there,
    each author with their role, each sponsor with their link, and the HDRI it was edited from, as
    Poly Haven's Markdown line and (RD-P16-3) as a name and an address. A field the record does not
    hold is left out."""
    c = record.get("credit") or {}
    out = {k: c[k] for k in CREDIT_KEYS if c.get(k)}
    if c.get("name"):      # RD-LBL-1 (2026-10-16): the source's title is credit, never the HDRI's name
        out["title"] = c["name"]
    if c.get("info"):
        out["edited_from"] = c["info"]
        links = EDITED_FROM.findall(c["info"])
        if len(links) == 1:
            out["edited_from_name"], out["edited_from_url"] = links[0]
    return out


def facts(hdri: dict) -> dict:
    """What the HDRI says it is (RD-P16-2), from its record (``on_disk()``'s row): the dev
    catalog's entry and the header stamp both take this, so the two cannot disagree."""
    rec = hdri["record"]
    out = {"id": hdri["id"], "version": hdri["version"]}
    licence = (rec.get("provenance") or {}).get("license")
    if licence:
        out["licence"] = licence
    out["contributor"] = rec.get("contributor") or CONTRIBUTOR
    out["group"] = G.HDRIS
    out.update(G.hdri_taxonomy(rec))
    cr = credit(rec)
    if cr:
        out["credit"] = cr
    return out


def _line(key: str, value) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    if "\n" in text or "\r" in text:
        raise ValueError(f"{key}: a header value cannot hold a line break")
    return f"{PREFIX}{key}={text}"


def header_lines(f: dict) -> list[str]:
    """The facts as header lines, in a fixed order. The Markdown `edited_from` line is the site's
    and the catalog's; the header carries its name and address."""
    lines = [_line(k.upper(), f[k]) for k in SCALARS if f.get(k)]
    c = f.get("credit") or {}
    lines += [_line("CREDIT_" + k.upper(), c[k]) for k in CREDIT_SCALARS if c.get(k)]
    for field, key in CREDIT_LISTS.items():
        lines += [_line("CREDIT_" + key, item) for item in c.get(field) or []]
    return lines


def _split(data: bytes) -> tuple[bytes, bytes]:
    """A Radiance file's header (through its last line) and the rest (the blank line, the
    resolution line and the pixels)."""
    end = data.find(b"\n\n")
    if not data.startswith(b"#?") or end < 0:
        raise ValueError("not a Radiance file: no #? signature or no end to the header")
    return data[:end + 1], data[end + 1:]


def _unstamped(data: bytes) -> bytes:
    """A Radiance file's bytes without its MATTER_ lines: what a stamp is made from."""
    head, rest = _split(data)
    kept = [ln for ln in head.decode("latin-1").splitlines() if not ln.startswith(PREFIX)]
    return ("\n".join(kept) + "\n").encode("latin-1") + rest


def source_sha256(src: Path) -> str:
    """The sha256 of an HDRI as a stamp is made from it (its bytes, without MATTER_ lines, so a
    stamped copy has its source's)."""
    return hashlib.sha256(_unstamped(src.read_bytes())).hexdigest()


def stamp(src: Path, dst: Path, f: dict) -> None:
    """Write dst: src with the facts and its sha256 (``source_sha256``) at the end of its header,
    any earlier MATTER_ lines dropped. Everything after the header is src's own bytes. Written
    atomically."""
    head, rest = _split(_unstamped(src.read_bytes()))
    lines = header_lines(dict(f, source_sha256=hashlib.sha256(head + rest).hexdigest()))
    dst.parent.mkdir(parents=True, exist_ok=True)
    AW.write_bytes(dst, head + ("\n".join(lines) + "\n").encode("utf-8") + rest)


def read_stamp(path: Path) -> dict:
    """The facts a stamped header carries, in ``facts()``'s shape ({} for an unstamped file).
    Reads only the header."""
    with open(path, "rb") as fh:
        head = b""
        while b"\n\n" not in head:
            chunk = fh.read(65536)
            if not chunk:
                break
            head += chunk
    head, _ = _split(head)
    out: dict = {}
    scalars = {k.upper(): k for k in SCALARS}
    credit_scalars = {"CREDIT_" + k.upper(): k for k in CREDIT_SCALARS}
    credit_lists = {"CREDIT_" + v: k for k, v in CREDIT_LISTS.items()}
    for raw in head.split(b"\n"):
        if not raw.startswith(PREFIX.encode()):
            continue
        key, _, value = raw.decode("utf-8")[len(PREFIX):].partition("=")
        if key in scalars:
            out[scalars[key]] = value
        elif key in credit_scalars:
            out.setdefault("credit", {})[credit_scalars[key]] = value
        elif key in credit_lists:
            out.setdefault("credit", {}).setdefault(credit_lists[key], []).append(json.loads(value))
    return out


def stamp_current(src_sha: str, dst: Path, f: dict) -> bool:
    """True when dst is a stamped copy of the source whose sha256 is src_sha, saying exactly the
    facts ``f``: a changed record or changed pixels restamp, whatever the files' times."""
    if not dst.is_file():
        return False
    want = dict(f, source_sha256=src_sha)
    if "credit" in want:   # the Markdown line is not in the header (header_lines)
        want["credit"] = {k: v for k, v in want["credit"].items() if k != "edited_from"}
    return read_stamp(dst) == want


# ------------------------------------------------------------------ served files (platform #565)

def cube_jobs(listed: list[dict]) -> list[tuple[Path, Path]]:
    """``compress_textures.stage``'s jobs for the HDRIs' cubes: each .hdr and its cube's name."""
    return [(h["path"], Path(cube_path(h["identity"])).relative_to("hdris")) for h in listed]


def serve(listed: list[dict], folder: Path, cubes_at: Path | None = None, encoder=None,
          build: bool = True) -> dict:
    """Bring each HDRI's served files in the release folder ``folder`` up to date (``listed``:
    ``on_disk()`` rows): its stamped copy at ``payload_path``, its thumbnail at ``thumbnail_path``,
    each remade only when it was not made from the source as it is (``stamp_current``,
    ``thumbnail_current``), and with ``cubes_at`` its cube beside the .hdr. The cubes are staged
    together in ``cubes_at`` through ``encoder`` (``compress_textures.stage``; with ``build`` False
    only what the encode cache holds) and linked in when that is not the folder's own ``hdris/``.
    A file in ``hdris/`` or ``thumbnails/hdris/`` no HDRI names is removed.
    Returns {stamped, pictured, cubes: how many are served, missed: ["<hdr>: why"]}."""
    hdris, pictures = folder / "hdris", folder / "thumbnails" / "hdris"
    if hdris.is_symlink():           # an install from before Phase16 linked the checkout's folder
        hdris.unlink()
    hdris.mkdir(parents=True, exist_ok=True)
    stamped = pictured = 0
    for h in listed:
        sha, f = source_sha256(h["path"]), facts(h)
        hdr, jpg = folder / payload_path(h["identity"]), folder / thumbnail_path(h["identity"])
        if not stamp_current(sha, hdr, f):
            stamp(h["path"], hdr, f)
            stamped += 1
        if not thumbnail_current(sha, jpg):
            thumbnail(h["path"], jpg, sha)
            pictured += 1
    cubes, missed = [], []
    if cubes_at is not None:
        import compress_textures as CT   # Pillow and numpy: only where cubes are served
        st = CT.stage(cube_jobs(listed), cubes_at, encoder, build=build)
        cubes, missed = [cubes_at / rel for rel in st["staged"]], st["missed"]
        if cubes_at.resolve() != hdris.resolve():
            for target in cubes:
                link = hdris / target.name
                if not (link.is_symlink() and link.resolve() == target.resolve()):
                    link.unlink(missing_ok=True)
                    link.symlink_to(target)
    _prune(hdris, {Path(payload_path(h["identity"])).name for h in listed} | {c.name for c in cubes})
    _prune(pictures, {Path(thumbnail_path(h["identity"])).name for h in listed})
    return {"stamped": stamped, "pictured": pictured, "cubes": len(cubes), "missed": missed}


def _prune(folder: Path, keep: set[str]) -> None:
    """Remove each file (or link) in ``folder`` whose name is not in ``keep``."""
    for p in folder.iterdir() if folder.is_dir() else []:
        if (p.is_file() or p.is_symlink()) and p.name not in keep:
            p.unlink()


def check(listed: list[dict], folder: Path) -> list[str]:
    """What is wrong with each HDRI's served files in ``folder`` ([] when nothing): its stamped .hdr
    is made from the source as it is and says its facts, its cube is a valid cube of it, its
    thumbnail is made from it."""
    import hdri_cube as hc   # numpy: only where cubes are checked
    errs = []
    for h in listed:
        sha, hdr = source_sha256(h["path"]), folder / payload_path(h["identity"])
        dds, jpg = folder / cube_path(h["identity"]), folder / thumbnail_path(h["identity"])
        if not hdr.is_file():
            errs.append(f"missing staged HDRI: {hdr.name}")
        elif not stamp_current(sha, hdr, facts(h)):
            errs.append(f"staged HDRI {hdr.name}: its stamp does not say {h['source_id']}'s facts and bytes")
        _, _, height = vm.read_hdr_header(h["path"])
        problems = hc.validate_cube_dds(dds, min(height, hc.MAX_FACE)) if dds.is_file() else ["missing"]
        if problems:
            errs.append(f"staged cube {dds.name}: {'; '.join(problems)}")
        if not thumbnail_current(sha, jpg):
            errs.append(f"staged thumbnail {jpg.name}: missing, or not made from {h['source_id']} as it is")
    return errs


def main(argv=None) -> int:
    """`hdris.py stamp <id> <out.hdr>`: write one HDRI's stamped copy anywhere (the dev install
    makes all of them; this is for a check on another machine, such as Unreal's importer)."""
    import argparse
    ap = argparse.ArgumentParser(description="Stamp one HDRI's facts into a copy of it (Phase16).")
    sub = ap.add_subparsers(dest="cmd", required=True)
    st = sub.add_parser("stamp", help="write a stamped copy of one HDRI")
    st.add_argument("id", help="the HDRI's published id, e.g. IndustrialSunset02")
    st.add_argument("out", type=Path, help="where to write the stamped .hdr")
    args = ap.parse_args(argv)
    row = next((h for h in on_disk() if h["id"] == args.id), None)
    if row is None:
        raise SystemExit(f"no HDRI {args.id!r} in {REPO / HDRIS}")
    stamp(row["path"], args.out, facts(row))
    print(f"stamped {row['path'].name} -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
