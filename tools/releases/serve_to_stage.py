#!/usr/bin/env python3
"""Serve the working tree to a local Stage runtime, so USDLiveView can browse, apply and tune it.

    serve_to_stage.py [--runtime DIR] [--no-restart] [--compressed [--cubes]] [--view COMPOSITION] [--off]

Pre-release dev loop (lead, 2026-09-25: "Make a material, serve it to stage. no versioning").
Every article under ``MatterLibrary/materials/`` is served, as it is on disk right now. There
is no lockfile, no freeze, no approval and no version bump. Re-run it after adding an article.

What it does, in ``$IMRSV_STAGE_RUNTIME/MatterLibrary/`` (or ``--runtime``):
  * ``releases/matterlib-dev/materials`` and ``textures`` -> symlinks into this checkout, so a
    re-assembled article or a regenerated texture is live with no re-serve;
  * ``releases/matterlib-dev/hdris/`` -> a stamped copy of each HDRI in this checkout's
    ``MatterLibrary/hdris/``: its facts in its header, its pixels the checkout's bytes (Phase16,
    RD-P16-12; a symlink into the checkout until then), remade only when stale; and
    ``releases/matterlib-dev/thumbnails/hdris/`` -> a 1024 x 512 JPEG made from
    each HDRI, here in the runtime and never in the checkout (Q-P14-3);
  * ``releases/matterlib-dev/thumbnails/materials/`` -> each material's thumbnail, a 512 px JPEG
    of its first view, named by its entry's ``thumbnail_path`` (Phase17; the platform's ask A1 - A3):
    from this machine's master when it has a fresh one, else from the published dev snapshot
    ``thumbnail-snapshot.txt`` names, checked against its sha256 (``material_thumbnails.py``);
  * ``releases/matterlib-dev/matterlib-dev.catalog.json`` -> projected from the working tree
    (every ``.mtlx``; ``status`` from its recipe, else ``draft``; plus each article's own
    ``master`` token, so a consumer can route by it rather than by class: Phase07 7.2, L4), and,
    when the checkout holds HDRIs, their ``hdris`` list and ``default_hdri`` at schema 3 (Phase14:
    each file passes the HDRI check or the serve is refused; status from its record, else draft;
    the default from ``library/hdris.yaml``);
  * ``releases/matterlib-dev/makeup`` -> a symlink to this checkout's makeup piece records, and the
    catalog's ``pieces`` list and ``makeup`` group (Phase26, RD-P26-8; additive);
  * ``active-release.json`` -> ``matterlib-dev`` (the previous value is kept in
    ``active-release.before-dev.json``; ``--off`` puts it back);
  * then (re)starts the Stage daemon from that runtime, unless ``--no-restart``.

``--compressed`` serves each texture's block-compressed ``.dds`` beside its PNG, as a staged
release carries them, for a runtime that binds them (the IMRSV platform's Studio, #249). The
``.dds`` are staged into ``library/staging/matterlib-dev/textures/`` (gitignored) through the
encode cache (``compress_textures.stage``: only a PNG the cache does not hold is compressed), never
into the checkout, and
``releases/matterlib-dev/textures`` becomes a real folder of links: one per file of the checkout's
``MatterLibrary/textures/`` and one per ``.dds``. A changed PNG is still live through its link,
but its ``.dds`` is stale until the next serve, and a new PNG needs a serve. Without the pinned
compressor the serve warns and keeps the plain link. Without ``--compressed`` a folder of links
from an earlier compressed serve is replaced by the plain link again.

``--compressed`` also serves each HDRI's BC6H cube sibling (#424, ``hdri_cube.py``) as
``releases/matterlib-dev/hdris/<identity>.dds`` beside its stamped ``.hdr``: a link into
``library/staging/matterlib-dev/hdris/``, written from the encode cache. Only ``--cubes`` builds a
cube the cache does not hold for the ``.hdr`` as it is (about 7 minutes a sky at the pinned encoder
under emulation, so a first ``--cubes`` serve of the whole library takes hours); without it such a
sky is served as its ``.hdr`` alone, so a deploy never waits on the encoder. A sky whose cube fails is served as its ``.hdr``
alone, and without ``--compressed`` no cube is served.

**Local test articles** (Phase33 D1): an article under ``MatterLibrary/local/materials/`` with its
pictures under ``MatterLibrary/local/textures/`` (git-ignored, laid out as the tree beside it) is
served with the rest, so a licensed picture can be judged in Studio on this machine. Only ``main``
here adds them: ``working_tree_catalog()``, the snapshot, the releases and the Blender library read
``MatterLibrary/materials`` alone, so none of them can publish one. While there are any,
``materials`` and ``textures`` are folders of links, one per file, and a NEW article needs a serve.

The served catalog reports ``release: 0.1.0``: Stage treats the installed release as
``matterlib-<release>`` and every existing composition is stamped ``matterlib-0.1.0``, so they
keep working. The release lifecycle (``stage/freeze/promote/activate_release.py``) is untouched.

``--view COMPOSITION`` then opens USDLiveView on it (``$USDLIVEVIEW``, else the sibling
``../USDLiveView/usdliveview``), resolving from the dev install just served: materials from this
checkout (through its links), skies by their published names (Phase20). Edits save into the
composition, so point it at a scene you can dirty.

HDRIs are served by their published names only (Phase20); a file or thumbnail no entry names is
removed. The names published before ``published_drop_variant`` was set are not kept: nothing had
been released, and each was a second copy of its sky in every Build that carried the dev install
(2026-10-30).
"""

from __future__ import annotations

import argparse
import json
import os
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent.parent
SOURCE = REPO / "MatterLibrary"
sys.path.insert(0, str(REPO / "tools" / "converters"))
from project_runtime_catalog import (  # noqa: E402
    SCHEMA_VERSION, SCHEMA_VERSION_HDRIS, derive_entry, derive_hdri_entry)
import working_tree  # noqa: E402
import groups as G  # noqa: E402  (Phase15: the groups and each group's taxonomy)
sys.path.insert(0, str(HERE))
import hdris as H  # noqa: E402  (the HDRI list, default and thumbnail recipe: Phase14)
import atomic_write as AW  # noqa: E402
# The folder-building (release_folder.py) needs Pillow and numpy and is imported where the serve
# uses it: Stage's mirror check imports this module for working_tree_catalog() alone, under a
# python3 that may have neither (platform #451).

DEV = "matterlib-dev"
SERVED_RELEASE = "0.1.0"
SELECTOR = "active-release.json"
BACKUP = "active-release.before-dev.json"
PORT = 8081
STAGE_EXE = "IMRSV_Stage.exe" if os.name == "nt" else "IMRSV_Stage"


LOCAL = SOURCE / "local"     # git-ignored: this machine's test articles (Phase33 D1)


def local_entries(local: Path = LOCAL) -> list[dict]:
    """The local test articles as catalog entries ([] on a machine with none)."""
    if not (local / "materials").is_dir():
        return []
    return [article_entry(art, local) for art in working_tree.articles(local / "materials")]


def article_entry(art: dict, source: Path = SOURCE) -> dict:
    row = {"id": art["id"], "version": art["version"], "status": art["status"],
           "creator_selectable": art["creator_selectable"]}
    entry = derive_entry(row)
    entry["master"] = art["master"]
    # Phase15 (RD-P15-3, RD-P15-5): the group and each group's taxonomy, read from the FILE.
    # derive_entry reads domain/class off the id's folders, which for a Character article are
    # character/<species>/<part>/, so the file's own values replace them; its domain and
    # class stay as what it is made of. Released catalogs are unchanged (RD-P15-6).
    entry.update(group=art["group"], domain=art["domain"], material_class=art["material_class"],
                 display_name=art["display_name"])
    if art["group"] == "character":
        entry.update(species=art["species"], part=art["part"])
    # Phase16 (RD-P16-11, RD-DS-2) and Phase18 (RD-P18-2): who gave it, its licence and the
    # part mesh its own picture fits, read from the FILE (working_tree.declared)
    entry.update(working_tree.declared(art))
    # CAUGHT: 2026-10-15 — the first sUKN articles (Phase18's fitted teeth and eye) projected
    # to a version-less payload path: SCALE_RE read only sNN (fixed in project_runtime_catalog)
    if not (source / entry["payload_path"]).is_file():
        raise SystemExit(f"cannot serve {art['mtlx']}: expected payload {entry['payload_path']}")
    return entry


def working_tree_catalog() -> dict:
    """Every article on disk, each with its recipe's status (else draft) and its own master
    token (Phase07 7.2, L4): the master lets a consumer route by the article rather than by a
    class table it has to be taught (PlatformDependencies P4)."""
    entries = [article_entry(art) for art in working_tree.articles()]
    # Phase15 (RD-P15-5): the groups, in browse order, with each one's taxonomy and Character's
    # rows: the site file's list, so the engines and the website read one shape. Additive.
    catalog = {"schema_version": SCHEMA_VERSION, "release": SERVED_RELEASE, "materials": entries,
               "groups": G.GROUPS}
    hdris, default = working_tree_hdris()
    if hdris:  # Q-P14-2: schema 3 only when HDRIs are listed
        catalog.update(schema_version=SCHEMA_VERSION_HDRIS, hdris=hdris, default_hdri=default)
    pieces = working_tree_pieces()
    if pieces:  # Phase26 (RD-P26-8): additive, schema_version unchanged
        catalog.update(pieces=pieces, groups=G.DEV_GROUPS)
    return catalog


PIECES = SOURCE / "makeup"


def working_tree_pieces() -> list[dict]:
    """Every makeup piece on disk (``MatterLibrary/makeup/<Name>.json``, written by
    ``gen_makeup_pieces.py``) as a catalog entry: its record's facts, and its record and picture as
    catalog-relative paths (served through the ``makeup`` and ``textures`` links). A picture the
    record names and the disk does not hold refuses the serve, as a missing payload does."""
    entries = []
    for p in sorted(PIECES.glob("*.json"), key=lambda p: p.parts) if PIECES.is_dir() else []:
        rec = json.loads(p.read_text(encoding="utf-8"))
        name = rec["name"]
        parts = name.split("_")                     # Makeup_<Kind>_<Variant>_vNN (RD-P26-8)
        if len(parts) != 4 or parts[0] != "Makeup" or p.stem != name:
            raise SystemExit(f"cannot serve {p}: a piece is named Makeup_<Kind>_<Variant>_vNN, as its file")
        entry = {"id": name, "display_name": f"{parts[1]} ({parts[2]})", "version": parts[3],
                 "group": G.MAKEUP, "kind": rec["kind"], "piece_kind": parts[1],
                 "status": rec.get("status") or "draft", "record_path": f"makeup/{p.name}"}
        entry.update({k: rec[k] for k in ("carries", "defaults", "fits", "size", "summary",
                                          "licence", "contributor", "channels_planned") if k in rec})
        for k in ("coverage", "stamp"):
            if k in rec:
                pic = (p.parent / rec[k]).resolve()
                if not pic.is_file():
                    raise SystemExit(f"cannot serve {name}: its {k} {pic} is not on disk")
                entry[f"{k}_path"] = pic.relative_to(SOURCE).as_posix()
        entries.append(entry)
    return entries


def working_tree_hdris() -> tuple[list[dict], str | None]:
    """Every HDRI on disk as a catalog entry, and the default (Phase14; tools/releases/hdris.py).
    A file that fails the HDRI check refuses the serve, as a missing payload does."""
    listed = H.on_disk()
    entries = []
    for h in listed:
        entry = derive_hdri_entry({"id": h["id"], "version": h["version"],
                                   "status": h["record"].get("status") or "draft"})
        # Phase15 (RD-P15-4): the group and its two axes; Phase16 (RD-P16-2, RD-P16-8): its
        # licence, contributor and full credit. All from H.facts, the same facts the served
        # copy's header is stamped with, so the two cannot disagree. Plus the record's whole
        # tagging (the platform's ask A10).
        f = H.facts(h)
        entry.update({k: f[k] for k in ("group", "when", "sky", "licence", "contributor", "credit")
                      if k in f})
        if h["record"].get("tagging"):
            entry["tagging"] = h["record"]["tagging"]
        entries.append(entry)
    return entries, H.default(listed)


def write_atomic(path: Path, text: str) -> None:
    AW.write_bytes(path, text.encode("utf-8"))


def stage_pids(runtime: Path) -> list[int]:
    exe = (runtime / STAGE_EXE).resolve()
    pids = []
    for proc in Path("/proc").iterdir():
        if proc.name.isdigit():
            try:
                if Path(os.readlink(proc / "exe")) == exe:
                    pids.append(int(proc.name))
            except OSError:
                pass
    return pids


def port_open() -> bool:
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def restart_stage(runtime: Path) -> int:
    for pid in stage_pids(runtime):
        os.kill(pid, signal.SIGINT)
        print(f"stage  stopping pid {pid}")
    for _ in range(50):
        if not stage_pids(runtime) and not port_open():
            break
        time.sleep(0.1)
    else:
        print(f"stage  port {PORT} is still taken (another Stage?) - not started", file=sys.stderr)
        return 1
    env = dict(os.environ)
    env["PXR_PLUGINPATH_NAME"] = f"{runtime / 'lib' / 'usd'}:{runtime / 'plugin' / 'usd'}"
    env["LD_LIBRARY_PATH"] = str(runtime)
    log = open(runtime / "stage.log", "ab")
    proc = subprocess.Popen([str(runtime / STAGE_EXE)], cwd=runtime, env=env,
                            stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
    for _ in range(100):
        if port_open():
            print(f"stage  running, pid {proc.pid}, ws://127.0.0.1:{PORT} (log: {runtime / 'stage.log'})")
            return 0
        if proc.poll() is not None:
            break
        time.sleep(0.1)
    print(f"stage  did not come up - see {runtime / 'stage.log'}", file=sys.stderr)
    return 1


def view(composition: Path, lib: Path) -> None:
    viewer = Path(os.environ.get("USDLIVEVIEW", REPO.parent / "USDLiveView" / "usdliveview"))
    if not viewer.is_file():
        raise SystemExit(f"USDLiveView not found at {viewer} (set USDLIVEVIEW)")
    # Phase20: the dev install, not the checkout. Its materials and textures are links into this
    # checkout, and its HDRIs carry the PUBLISHED names (RD-LBL-5) a scene names; the checkout
    # holds only the source names.
    env = dict(os.environ, IMRSV_MATTER_LIBRARY=str(lib))
    env.pop("IMRSV_MATTER_SOURCE", None)
    subprocess.Popen([str(viewer), str(composition)], env=env, start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"view   USDLiveView on {composition}")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Serve the working tree to a local Stage runtime.")
    ap.add_argument("--runtime", default=os.environ.get("IMRSV_STAGE_RUNTIME"),
                    help="the Stage runtime dir (default: $IMRSV_STAGE_RUNTIME)")
    ap.add_argument("--no-restart", action="store_true", help="don't (re)start the Stage daemon")
    ap.add_argument("--compressed", action="store_true",
                    help="serve each texture's .dds beside its PNG, and each HDRI's BC6H cube .dds beside "
                         "its .hdr when one is built (in library/staging/matterlib-dev)")
    ap.add_argument("--cubes", action="store_true",
                    help="with --compressed, build each missing or stale HDRI cube first (minutes a sky)")
    ap.add_argument("--view", metavar="COMPOSITION", help="then open USDLiveView on this composition")
    ap.add_argument("--off", action="store_true", help="put the previous active release back")
    args = ap.parse_args(argv)
    if args.cubes and not args.compressed:
        ap.error("--cubes builds the cubes --compressed serves: pass both")
    if os.name == "nt" and not args.no_restart:
        # stage_pids / restart_stage read /proc and set LD_LIBRARY_PATH: POSIX only.
        ap.error("on Windows pass --no-restart: the daemon restart is POSIX-only (Studio starts Stage)")

    if not args.runtime:
        print("no Stage runtime: set IMRSV_STAGE_RUNTIME or pass --runtime", file=sys.stderr)
        return 1
    runtime = Path(args.runtime).expanduser().resolve()
    lib = runtime / "MatterLibrary"
    if not (runtime / STAGE_EXE).is_file():
        print(f"not a Stage runtime (no {STAGE_EXE}): {runtime}", file=sys.stderr)
        return 1
    lib.mkdir(exist_ok=True)
    selector, backup = lib / SELECTOR, lib / BACKUP

    if args.off:
        if not backup.exists():
            print("nothing to undo: not serving the working tree", file=sys.stderr)
            return 1
        write_atomic(selector, backup.read_text(encoding="utf-8"))
        backup.unlink()
        print(f"served {json.loads(selector.read_text())['active_release']} again")
    else:
        import release_folder as RF   # it imports this module, for the catalog
        dev = lib / "releases" / DEV
        if args.cubes:
            print("hdris  " + RF.build_cubes(H.on_disk()))
        catalog = RF.dev_install(dev, args.compressed)
        current = json.loads(selector.read_text()).get("active_release") if selector.exists() else None
        if current != DEV:
            backup.write_text(selector.read_text() if selector.exists()
                              else json.dumps({"active_release": ""}) + "\n", encoding="utf-8")
            write_atomic(selector, json.dumps({"active_release": DEV}, indent=2) + "\n")
        print(f"served {len(catalog['materials'])} articles from {SOURCE} -> {dev}")

    rc = 0 if args.no_restart else restart_stage(runtime)
    if rc == 0 and args.view:
        view(Path(args.view).expanduser().resolve(), lib)
    return rc


if __name__ == "__main__":
    raise SystemExit(main())
