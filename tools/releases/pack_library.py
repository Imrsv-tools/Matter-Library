#!/usr/bin/env python3
"""Pack the checkout's dev release into a Library file, the one file a Studio Build carries or downloads.

    pack_library.py [--into DIR]        prints the Library file's path last

The release is made as a self-contained release folder (``release_folder.self_contained``: real
files, only what the checkout holds, every PNG with its .dds), afresh in
``library/staging/pack/matterlib-dev/`` (git-ignored), and packed as
``DIR/MatterLibrary-<id>.txz`` beside its ``.sha256`` (default DIR: ``library/staging/pack/``). The
release workflow (``.github/workflows/release.yml``) uploads what this packs; a Studio Build on a
machine without the bucket packs it here itself.

The id and the format are ``docs/specs/Distribution/ReleaseModel.md`` §The Library file's. The
pinned texture encoder is required: without it the textures would go in without their ``.dds``.

A Library file of the same id already in DIR, matching its ``.sha256``, is not packed again: one id
packs to the same bytes, and a Studio Build packs on every run.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import serve_to_stage as S  # noqa: E402
import release_folder as RF  # noqa: E402
import atomic_write as AW  # noqa: E402
import compress_textures as CT  # noqa: E402  (on the path serve_to_stage puts it on)

PACKED = S.REPO / "library" / "staging" / "pack"     # git-ignored (library/staging/)


def _git(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, check=check)


def release_id(repo: Path = S.REPO) -> str:
    """The id of what ``repo``'s checkout holds: ``matterlib-dev-<tag>`` on a ``v*`` tag, else
    ``matterlib-dev-<12-digit commit>``. Refused while the checkout has uncommitted changes."""
    changes = _git(repo, "status", "--porcelain").stdout.strip()
    if changes:
        raise SystemExit("the checkout has uncommitted changes; a Library file is named by its commit and must "
                        "hold that commit, so commit them first:\n" + "\n".join(changes.splitlines()[:10]))
    tag = _git(repo, "describe", "--tags", "--exact-match", "--match", "v*", "HEAD", check=False)
    if tag.returncode == 0:
        return f"{S.DEV}-{tag.stdout.strip()}"
    return f"{S.DEV}-{_git(repo, 'rev-parse', '--short=12', 'HEAD').stdout.strip()}"


def already_packed(rid: str, into: Path) -> Path | None:
    """``into``/MatterLibrary-<rid>.txz when it is there with a ``.sha256`` that matches it, else None."""
    file = into / f"MatterLibrary-{rid}.txz"
    sha = Path(f"{file}.sha256")
    if file.is_file() and sha.is_file() and sha.read_text().split()[:1] == [CT.sha256(file)]:
        return file
    return None


def pack(release: Path, rid: str, into: Path) -> Path:
    """``into``/MatterLibrary-<rid>.txz and its .sha256 from the release folder ``release``. Returns the file."""
    catalog = release / f"{release.name}.catalog.json"
    if not catalog.is_file():
        raise SystemExit(f"{release} is not a release: it has no {catalog.name}")
    into.mkdir(parents=True, exist_ok=True)
    file = into / f"MatterLibrary-{rid}.txz"
    with AW.replacing(file) as writing:
        with writing.open("wb") as out:
            # xz, not Python's lzma: a release is gigabytes, and only xz compresses on every core.
            xz = subprocess.Popen(["xz", "-T0", "-6", "-c"], stdin=subprocess.PIPE, stdout=out)
            try:
                with tarfile.open(fileobj=xz.stdin, mode="w|", format=tarfile.PAX_FORMAT) as tar:
                    _add_folder(tar, release, rid, {catalog: f"{rid}.catalog.json"})
            finally:
                # Waited for on every path: until xz exits it holds the file open, and Windows cannot delete it then.
                xz.stdin.close()
                xz.wait()
        if xz.returncode != 0:
            raise SystemExit(f"xz failed (exit {xz.returncode}) writing {file}")
    AW.write_bytes(Path(f"{file}.sha256"), f"{CT.sha256(file)}  {file.name}\n".encode())
    return file


def _add_folder(tar: tarfile.TarFile, folder: Path, name: str, renamed: dict[Path, str]) -> None:
    """folder as `name`/ and all under it; a file in `renamed` goes in under its new name."""
    tar.addfile(_entry(name, tarfile.DIRTYPE, 0o755))
    for child in sorted(folder.iterdir(), key=lambda path: path.name):
        child_name = f"{name}/{renamed.get(child, child.name)}"
        if child.is_dir():
            _add_folder(tar, child, child_name, renamed)
        else:
            entry = _entry(child_name, tarfile.REGTYPE, 0o644)
            entry.size = child.stat().st_size
            with child.open("rb") as content:
                tar.addfile(entry, content)


def _entry(name: str, kind: bytes, mode: int) -> tarfile.TarInfo:
    entry = tarfile.TarInfo(name)
    entry.type, entry.mode, entry.mtime = kind, mode, 0
    entry.uid = entry.gid = 0
    entry.uname = entry.gname = ""
    return entry


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Pack the checkout's dev release into a Library file.")
    ap.add_argument("--into", type=Path, default=PACKED, help=f"where the file goes (default {PACKED})")
    args = ap.parse_args(argv)
    rid = release_id()
    if file := already_packed(rid, args.into.resolve()):
        print(f"already packed: {file.name} matches its .sha256")
        print(file)
        return 0
    if not CT._check_encoder():
        raise SystemExit("the pinned texture encoder is missing (see compress_textures.py): a Library file carries "
                        "each texture's .dds")
    release = PACKED / S.DEV
    RF.self_contained(release)
    file = pack(release, rid, args.into.resolve())
    print(file)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
