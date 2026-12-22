#!/usr/bin/env python3
"""A release folder made from the checkout (platform #562): its catalog (written last), materials,
textures with each PNG's ``.dds`` (``compress_textures.stage``), makeup, stamped HDRIs and thumbnails.
``dev_install`` is the live one ``serve_to_stage.py`` serves (its docstring says what each holds);
``self_contained`` is the one a Library file packs (``pack_library.py``): real files, made afresh,
only what the checkout holds, every PNG with its ``.dds``."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path

from serve_to_stage import DEV, LOCAL, PIECES, REPO, SOURCE, local_entries, working_tree_catalog
import hdris as H  # noqa: E402  (on the path serve_to_stage puts it on)
import atomic_write as AW  # noqa: E402
sys.path.insert(0, str(REPO / "tools" / "compressors"))
import compress_textures as CT  # noqa: E402


DEV_HDRI_STAGING = REPO / "library" / "staging" / DEV / "hdris"   # gitignored (library/staging/)


def stamp_hdris(dev: Path, listed: list[dict], cubes: list[Path]) -> int:
    """Phase16 (RD-P16-12): the dev install serves a stamped copy of each HDRI, in place of
    Phase14's link into the checkout, so the repo keeps Poly Haven's bytes. Each copy is remade
    only when stale (H.stamp_stale); one the checkout no longer holds is removed. Beside them, a
    link to each staged file of ``cubes``, by its name; any other file is removed. The first time,
    the copies are built beside the link and swapped in, so a reader never finds the folder empty.
    Returns how many were (re)stamped."""
    out = dev / "hdris"
    build = dev / "hdris.stamping" if out.is_symlink() else out
    build.mkdir(exist_ok=True)
    want, made = {c.name for c in cubes}, 0
    for h in listed:
        f, dst = H.facts(h), build / f"{h['identity']}.hdr"    # the published name (RD-LBL-5)
        want.add(dst.name)
        if H.stamp_stale(h["path"], dst, f):
            H.stamp(h["path"], dst, f)
            made += 1
    for p in build.iterdir():
        if (p.is_file() or p.is_symlink()) and p.name not in want:
            p.unlink()
    for target in cubes:
        link_ = build / target.name
        if not (link_.is_symlink() and link_.resolve() == target.resolve()):
            link_.unlink(missing_ok=True)
            link_.symlink_to(target)
    if build != out:
        out.unlink()                  # the link only: never what it points at
        build.rename(out)
    return made


def cube_jobs(listed: list[dict]) -> list[tuple[Path, Path]]:
    """Each HDRI and its cube's path in the dev staging tree (#424)."""
    return [(h["path"], Path(h["identity"] + CT.OUT_EXT)) for h in listed]


def build_cubes(listed: list[dict], staging: Path = DEV_HDRI_STAGING, encoder=CT.PINNED) -> str:
    """--cubes: bring the dev staging tree's BC6H cubes up to date with the checkout's HDRIs, before
    the serve (minutes a sky the cache does not hold; hours for the library the first time). Returns
    the line it prints."""
    if not encoder.ready():
        print("hdris  WARNING: --cubes without the pinned compressor: no cube built", file=sys.stderr)
        return "no cube built"
    st = CT.stage(cube_jobs(listed), staging, encoder)
    for m in st["missed"]:
        print(f"hdris  no cube for {m}", file=sys.stderr)
    return f"{st['made']} cube(s) built, {len(st['missed'])} failed, in {staging}"


def serve_hdris(dev: Path, cubes: bool, listed: list[dict] = None, staging: Path = DEV_HDRI_STAGING,
                encoder=CT.PINNED) -> str:
    """Serve the checkout's HDRIs, stamped; with ``cubes`` (--compressed), each one's BC6H cube sibling
    (#424) beside it, when the encode cache holds it for the .hdr as it is. Nothing is built here
    (that is --cubes, build_cubes), so a deploy never waits on the encoder; a sky without its cube
    is served as its .hdr alone. Returns the line the serve prints."""
    listed = H.on_disk() if listed is None else listed
    staged = [staging / rel for rel in
              CT.stage(cube_jobs(listed), staging, encoder, build=False)["staged"]] if cubes else []
    note = f"{len(staged)} of {len(listed)} cube(s) served from {staging}" if cubes else "no cubes"
    stamped = stamp_hdris(dev, listed, staged)
    return f"{stamped} stamped in {dev / 'hdris'}; {note}"


def make_thumbnails(dev: Path, entries: list[dict]) -> int:
    """A 2:1 JPEG per HDRI in the runtime (never in git: RD-MP-6), remade when stale. A picture no
    entry names any more is removed."""
    made, want = 0, set()
    source = {h["id"]: h["path"] for h in H.on_disk()}   # published id -> source file
    for e in entries:
        src, dst = source[e["id"]], dev / e["thumbnail_path"]
        want.add(dst.name)
        if H.stale(src, dst):
            H.thumbnail(src, dst)
            made += 1
    folder = dev / "thumbnails" / "hdris"
    for p in folder.iterdir() if folder.is_dir() else []:
        if p.is_file() and p.name not in want:
            p.unlink()
    return made


def link(path: Path, target: Path) -> None:
    if path.is_symlink() or path.exists():
        if path.is_symlink() and path.resolve() == target.resolve():
            return
        if not path.is_symlink():
            raise SystemExit(f"refusing to replace a real directory: {path}")
        path.unlink()
    path.symlink_to(target, target_is_directory=True)


DEV_STAGING = REPO / "library" / "staging" / DEV / "textures"     # gitignored (library/staging/)


def is_link_farm(folder: Path) -> bool:
    """A real folder holding nothing but links (and folders of them): what --compressed builds,
    and so safe to remove. Anything else is refused, never deleted."""
    if folder.is_symlink() or not folder.is_dir():
        return False
    for root, dirs, files in os.walk(folder):
        for name in files + [d for d in dirs if (Path(root) / d).is_symlink()]:
            if not (Path(root) / name).is_symlink():
                return False
    return True


def discard(path: Path) -> None:
    """Remove a link, or a folder holding nothing but links; refuse anything else. Never touches
    what a link points at."""
    if path.is_symlink():
        path.unlink()
    elif path.exists():
        if not is_link_farm(path):
            raise SystemExit(f"refusing to remove a folder that holds more than links: {path}")
        shutil.rmtree(path)     # unlinks the links; never follows one


def farm_textures(dev: Path, src_root: Path, staging: Path, staged: list[Path], local: Path = None,
                  name: str = "textures") -> None:
    """``dev/<name>`` (``textures``; ``materials`` while there are local test articles) as a real folder of links: one per file of ``src_root`` (and of
    ``local``, the local test files) and one per ``staged`` .dds (relative to ``staging``) beside its PNG, built aside and swapped in, so a
    reader never finds it empty. The plain link or an earlier farm it replaces is removed, never
    what either points at."""
    out, build, old = dev / name, dev / f"{name}.building", dev / f"{name}.old"
    for stale in (build, old):
        discard(stale)
    for root in filter(None, (src_root, local)):
        for src in sorted(root.rglob("*")):
            if src.is_file():
                dst = build / src.relative_to(root)
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.is_symlink():
                    raise SystemExit(f"a local test file has the name of a library file: {src}")
                dst.symlink_to(src)
    for rel in staged:
        (build / rel).symlink_to(staging / rel)
    build.mkdir(parents=True, exist_ok=True)      # an empty source still serves a folder
    if out.is_symlink() or out.exists():
        if not out.is_symlink() and not is_link_farm(out):
            raise SystemExit(f"refusing to replace a real directory: {out}")
        out.rename(old)
    build.rename(out)
    discard(old)


def serve_textures(dev: Path, compressed: bool, src_root: Path = None, staging: Path = DEV_STAGING,
                   encoder=CT.PINNED, local: Path = None) -> str:
    """Serve the checkout's textures (and ``local``'s, the local test articles'): the plain link, or with --compressed the folder of links
    with each PNG's .dds. Returns the line the serve prints."""
    src_root = src_root or SOURCE / "textures"
    if compressed:
        if encoder.ready():
            st = CT.stage([j for r in (src_root, local) if r for j in CT.tree_sources(r)], staging, encoder)
            farm_textures(dev, src_root, staging, st["staged"], local)
            for m in st["missed"]:
                print(f"textures  no .dds for {m}", file=sys.stderr)
            return (f"textures  {len(st['staged'])} .dds served beside their PNGs ({st['made']} written, "
                    f"{st['kept']} up to date, {st['removed']} removed, {len(st['missed'])} without) "
                    f"from {staging}")
        print("textures  WARNING: --compressed without the pinned compressor: serving the PNGs only "
              "(every texture takes the raw path)", file=sys.stderr)
    if local:
        farm_textures(dev, src_root, staging, [], local)
        return f"textures  links to {src_root} and {local} (no .dds)"
    out = dev / "textures"
    if not out.is_symlink():
        discard(out)        # an earlier compressed serve's farm; link() keeps a link to the same place
    link(out, src_root)
    return f"textures  linked to {src_root} (no .dds)"


def dev_install(dev: Path, compressed: bool) -> dict:
    """The dev install in ``dev``: live links into the checkout, this machine's test articles, with
    ``compressed`` each texture's .dds (staged in ``DEV_STAGING``) and each HDRI's cube the encode
    cache holds. Returns the catalog."""
    dev.mkdir(parents=True, exist_ok=True)
    articles = local_entries()
    if articles:
        farm_textures(dev, SOURCE / "materials", LOCAL, [], LOCAL / "materials", name="materials")
    else:
        if not (dev / "materials").is_symlink():
            discard(dev / "materials")        # an earlier serve's folder of links
        link(dev / "materials", SOURCE / "materials")
    print(serve_textures(dev, compressed, local=LOCAL / "textures" if articles else None))
    catalog = working_tree_catalog()
    catalog["materials"] += articles
    if articles:
        print("local  test articles, this machine only: " + ", ".join(e["display_name"] for e in articles))
    if catalog.get("pieces"):
        link(dev / "makeup", PIECES)      # Phase26: the piece records, live like the materials
    return _pictures_and_catalog(dev, catalog, cubes=compressed, articles=articles)


def self_contained(folder: Path, encoder=CT.PINNED) -> dict:
    """The release folder in ``folder``, made afresh of real files: the checkout's materials,
    textures each with its .dds (through ``encoder``), makeup pieces, thumbnails and stamped HDRIs,
    no cube and no test article. Stops, leaving no catalog, when a PNG cannot get its .dds.
    Returns the catalog."""
    if folder.exists():
        shutil.rmtree(folder)     # afresh: nothing an earlier one held (another snapshot's pictures) stays
    folder.mkdir(parents=True)
    shutil.copytree(SOURCE / "materials", folder / "materials")
    shutil.copytree(SOURCE / "textures", folder / "textures")
    staged = stage_complete(CT.tree_sources(SOURCE / "textures"), folder / "textures", encoder)
    print(f"textures  {len(staged)} .dds beside their PNGs in {folder / 'textures'}")
    catalog = working_tree_catalog()
    if catalog.get("pieces"):
        shutil.copytree(PIECES, folder / "makeup")
    return _pictures_and_catalog(folder, catalog, cubes=False)


def stage_complete(sources: list[tuple[Path, Path]], root: Path, encoder=CT.PINNED) -> list[Path]:
    """``compress_textures.stage``, but a source left without its .dds stops it (naming each): a
    self-contained release carries every one. Returns the staged .dds."""
    st = CT.stage(sources, root, encoder)
    for m in st["missed"]:
        print(f"textures  no .dds for {m}", file=sys.stderr)
    if st["missed"]:
        raise SystemExit(f"textures  {len(st['missed'])} PNG(s) without their .dds: a self-contained release "
                         "carries each one's")
    return st["staged"]


def _pictures_and_catalog(folder: Path, catalog: dict, cubes: bool, articles: list[dict] = ()) -> dict:
    """The thumbnails (each material's; a test article's own picture, made by hand beside it), the
    HDRIs (``cubes``: with the cubes the cache holds) and their thumbnails, then the catalog, last."""
    import material_thumbnails as MT
    mt = MT.serve(folder, catalog["materials"], SOURCE)
    for e in articles:
        pic = LOCAL / "thumbnails" / f"{Path(e['payload_path']).stem}.jpg"
        if pic.is_file():
            shutil.copy2(pic, folder / MT.FOLDER / pic.name)
            e["thumbnail_path"] = f"{MT.FOLDER}/{pic.name}"
    print(f"thumbnails  {mt['local'] + mt['published']} materials pictured ({mt['local']} from this "
          f"machine's masters, {mt['published']} from {mt['tag'] or 'no published snapshot'}), "
          f"{mt['none']} without; {mt['made']} made in {folder / MT.FOLDER}")
    if catalog.get("hdris"):
        served = serve_hdris(folder, cubes)
        made = make_thumbnails(folder, catalog["hdris"])
        print(f"hdris  {len(catalog['hdris'])} served, default {catalog['default_hdri']}; "
              f"{served}; {made} thumbnail(s) made in {folder / 'thumbnails' / 'hdris'}")
    AW.write_bytes(folder / f"{DEV}.catalog.json", (json.dumps(catalog, indent=2, sort_keys=True) + "\n").encode())
    if catalog.get("pieces"):
        print(f"pieces {len(catalog['pieces'])} makeup pieces: " + ", ".join(e["id"] for e in catalog["pieces"]))
    return catalog
