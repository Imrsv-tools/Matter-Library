#!/usr/bin/env python3
"""Units for pack_library.py: the id a checkout packs under, and the Library file's format.

    uv run tools/releases/test_pack_library.py        exit 0 = PASS

A small release folder of links stands in for a served one, so no encoder is needed.
"""
import hashlib
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import pack_library as P  # noqa: E402

fails = []


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def refused(fn):
    try:
        fn()
    except SystemExit as e:
        return str(e)
    return None


with tempfile.TemporaryDirectory() as tmp:
    repo = Path(tmp)
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "t@example.invalid")
    git(repo, "config", "user.name", "t")
    (repo / "a.txt").write_text("a")
    git(repo, "add", "a.txt")
    git(repo, "commit", "-qm", "a")
    commit = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short=12", "HEAD"],
                            capture_output=True, text=True).stdout.strip()

    print("== the id ==")
    check(P.release_id(repo) == f"matterlib-dev-{commit}", "off a tag: the 12-digit commit")
    git(repo, "tag", "unreal-runtime-v1")
    check(P.release_id(repo) == f"matterlib-dev-{commit}", "a tag that is not v* does not name it")
    git(repo, "tag", "v0.1.0")
    check(P.release_id(repo) == "matterlib-dev-v0.1.0", "on a v* tag: the tag")
    (repo / "b.txt").write_text("b")
    check("uncommitted" in (refused(lambda: P.release_id(repo)) or ""), "an untracked file is refused")
    (repo / "b.txt").unlink()
    (repo / "a.txt").write_text("changed")
    check("uncommitted" in (refused(lambda: P.release_id(repo)) or ""), "a changed file is refused")

with tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    source, dev = tmp / "checkout", tmp / "matterlib-dev"
    (source / "textures" / "wood").mkdir(parents=True)
    (source / "textures" / "wood" / "Oak_basecolor.png").write_bytes(b"png")
    (dev / "thumbnails").mkdir(parents=True)
    (dev / "textures").symlink_to(source / "textures", target_is_directory=True)
    (dev / "thumbnails" / "Oak.jpg").write_bytes(b"jpg")
    (dev / "matterlib-dev.catalog.json").write_text('{"release": "0.1.0"}\n')

    print("== the Library file ==")
    file = P.pack(dev, "matterlib-dev-v0.1.0", tmp / "out")
    check(file.name == "MatterLibrary-matterlib-dev-v0.1.0.txz", "named MatterLibrary-<id>.txz")
    digest = hashlib.sha256(file.read_bytes()).hexdigest()
    check(Path(f"{file}.sha256").read_text() == f"{digest}  {file.name}\n", "its .sha256 is '<sha256>  <name>'")
    with tarfile.open(file, "r:xz") as tar:
        members = tar.getmembers()
        names = [m.name for m in members]
        check(names == ["matterlib-dev-v0.1.0",
                        "matterlib-dev-v0.1.0/matterlib-dev-v0.1.0.catalog.json",
                        "matterlib-dev-v0.1.0/textures",
                        "matterlib-dev-v0.1.0/textures/wood",
                        "matterlib-dev-v0.1.0/textures/wood/Oak_basecolor.png",
                        "matterlib-dev-v0.1.0/thumbnails",
                        "matterlib-dev-v0.1.0/thumbnails/Oak.jpg"],
              "one top folder <id>/, in name order, the catalog renamed to <id>.catalog.json")
        check(all(m.isdir() or m.isfile() for m in members), "links followed: only folders and files")
        check(all(m.mtime == 0 and m.uid == 0 and m.gid == 0 and not m.uname and not m.gname for m in members),
              "dated 0, owned by nobody")
        check(tar.extractfile("matterlib-dev-v0.1.0/matterlib-dev-v0.1.0.catalog.json").read()
              == b'{"release": "0.1.0"}\n', "the catalog's own release field is left as it is")
    again = P.pack(dev, "matterlib-dev-v0.1.0", tmp / "again")
    check(again.read_bytes() == file.read_bytes(), "the same folder packs to the same bytes")

    (dev / "broken").symlink_to(tmp / "nowhere")
    check("link to nothing" in (refused(lambda: P.pack(dev, "x", tmp / "bad")) or ""),
          "a link to nothing is refused")
    check(not list((tmp / "bad").glob("*")), "and leaves no file behind")
    (dev / "broken").unlink()
    (dev / "matterlib-dev.catalog.json").unlink()
    check("not a release" in (refused(lambda: P.pack(dev, "x", tmp / "bad")) or ""),
          "a folder without its catalog is refused")

print(f"\n{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
sys.exit(1 if fails else 0)
