#!/usr/bin/env python3
"""A leftover staging folder never fails a release that was frozen without its staged files (Issue #4).

    uv run tools/validators/test_stale_staging.py      # exit 0 = PASS

`library/staging/matterlib-<V>/` is git-ignored, so one machine can hold an old one and another none.
`approval_binds_freeze` and `release_verify` counted its .dds against a freeze record that never
claimed a .dds set, and gave one commit two verdicts. A record that DOES claim the set is still
held to it.
"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_all as ra  # noqa: E402

failures = []


def check(ok: bool, what: str) -> None:
    print(f"  [{'PASS' if ok else 'FAIL'}] {what}")
    if not ok:
        failures.append(what)


def record(root: Path, staging: Path | None) -> None:
    """Freeze the tiny release, and approve exactly what was frozen."""
    rec = ra.fr.compute_freeze(root, "9.2.0", staging)
    releases = root / "library" / "releases"
    (releases / "matterlib-9.2.0.freeze.json").write_text(json.dumps(rec), encoding="utf-8")
    (releases / "matterlib-9.2.0.approval.json").write_text(json.dumps(
        {k: rec[k] for k in ("release", "payload_sha256", "payload_digest")}), encoding="utf-8")


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp).resolve()
    releases = root / "library" / "releases"
    releases.mkdir(parents=True)
    catalog = releases / "matterlib-9.2.0.catalog.json"
    catalog.write_text('{"materials": []}', encoding="utf-8")
    (releases / "matterlib-9.2.0.lock.yaml").write_text("release: 9.2.0\ntextures: []\n", encoding="utf-8")
    staging = root / "library" / "staging" / "matterlib-9.2.0"
    staging.mkdir(parents=True)
    dds = staging / "old.dds"
    dds.write_bytes(b"old")

    record(root, None)
    check(ra.run_approval_binds_freeze(root) is True, "frozen without .dds: a leftover folder passes approval_binds_freeze")
    check(ra.run_release_verify(root) is True, "frozen without .dds: a leftover folder passes release_verify")
    catalog.write_text('{"materials": [], "edited": 1}', encoding="utf-8")
    check(ra.run_approval_binds_freeze(root) is False, "an edited payload still fails approval_binds_freeze beside it")
    check(ra.run_release_verify(root) is False, "an edited payload still fails release_verify beside it")

    record(root, staging)
    check(ra.run_approval_binds_freeze(root) is True, "frozen with .dds: the same files pass approval_binds_freeze")
    check(ra.run_release_verify(root) is True, "frozen with .dds: the same files pass release_verify")
    dds.write_bytes(b"changed")
    check(ra.run_approval_binds_freeze(root) is False, "frozen with .dds: a changed one fails approval_binds_freeze")
    check(ra.run_release_verify(root) is False, "frozen with .dds: a changed one fails release_verify")

print("PASS" if not failures else f"FAIL: {len(failures)}")
sys.exit(1 if failures else 0)
