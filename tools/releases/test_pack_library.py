#!/usr/bin/env python3
"""Units for pack_library.py: the id a checkout packs under, and the Library file's format.

    uv run tools/releases/test_pack_library.py        exit 0 = PASS

A small release folder stands in for a made one, so no encoder is needed.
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
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True).stdout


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
    commit = git(repo, "rev-parse", "--short=12", "HEAD").strip()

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
    dev = tmp / "matterlib-dev"
    (dev / "textures" / "wood").mkdir(parents=True)
    (dev / "textures" / "wood" / "Oak_basecolor.png").write_bytes(b"png")
    (dev / "thumbnails").mkdir(parents=True)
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
        check(all(m.isdir() or m.isfile() for m in members), "only folders and files")
        check(all(m.mtime == 0 and m.uid == 0 and m.gid == 0 and not m.uname and not m.gname for m in members),
              "dated 0, owned by nobody")
        check(tar.extractfile("matterlib-dev-v0.1.0/matterlib-dev-v0.1.0.catalog.json").read()
              == b'{"release": "0.1.0"}\n', "the catalog's own release field is left as it is")
    again = P.pack(dev, "matterlib-dev-v0.1.0", tmp / "again")
    check(again.read_bytes() == file.read_bytes(), "the same folder packs to the same bytes")

    print("== a Library file already packed ==")
    check(P.already_packed("matterlib-dev-v0.1.0", tmp / "out") == file, "one matching its .sha256 is taken")
    check(P.already_packed("matterlib-dev-v0.2.0", tmp / "out") is None, "another id is not")
    Path(f"{again}.sha256").unlink()
    check(P.already_packed("matterlib-dev-v0.1.0", tmp / "again") is None, "one without its .sha256 is not")
    file.write_bytes(file.read_bytes()[:-1])
    check(P.already_packed("matterlib-dev-v0.1.0", tmp / "out") is None, "one that does not match it is not")

    (dev / "matterlib-dev.catalog.json").unlink()
    check("not a release" in (refused(lambda: P.pack(dev, "x", tmp / "bad")) or ""),
          "a folder without its catalog is refused")

print(f"\n{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
sys.exit(1 if fails else 0)
