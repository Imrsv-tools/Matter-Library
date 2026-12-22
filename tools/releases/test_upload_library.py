#!/usr/bin/env python3
"""Units for upload_library.py, against a bucket in memory (moto).

    uv run tools/releases/test_upload_library.py        exit 0 = PASS
"""
import hashlib
import json
import os
import sys
import tempfile
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
os.environ.update(AWS_ACCESS_KEY_ID="test", AWS_SECRET_ACCESS_KEY="test")

import boto3  # noqa: E402
from moto import mock_aws  # noqa: E402

import upload_library as U  # noqa: E402

fails = []
BUCKET = "matterlib-test"


def check(cond, what):
    print(("  [PASS] " if cond else "  [FAIL] ") + what)
    if not cond:
        fails.append(what)


def library(folder: Path, rid: str, content: bytes) -> Path:
    file = folder / f"MatterLibrary-{rid}.txz"
    file.write_bytes(content)
    Path(f"{file}.sha256").write_text(f"{hashlib.sha256(content).hexdigest()}  {file.name}\n")
    return file


def keys(s3):
    return sorted(o["Key"] for o in U.objects(s3, BUCKET, ""))


with mock_aws(), tempfile.TemporaryDirectory() as tmp:
    tmp = Path(tmp)
    s3 = boto3.client("s3", region_name="us-east-1")
    s3.create_bucket(Bucket=BUCKET)

    print("== upload ==")
    one = library(tmp, "matterlib-dev-v0.1.0", b"\x01")
    check(U.upload(s3, BUCKET, one), "a new id goes up")
    check(keys(s3) == ["matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz",
                       "matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz.sha256"],
          "the .txz and its .sha256, to matterlib/<id>/")
    s3.put_object(Bucket=BUCKET, Key="matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz",
                  Body=b"marker")
    check(U.upload(s3, BUCKET, one), "the same checksum again succeeds")
    check(s3.get_object(Bucket=BUCKET, Key="matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz")
          ["Body"].read() == b"marker", "and uploads nothing")
    other = tmp / "other"
    other.mkdir()
    check(not U.upload(s3, BUCKET, library(other, "matterlib-dev-v0.1.0", b"\x02")),
          "the same id under another checksum fails")
    s3.delete_object(Bucket=BUCKET, Key="matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz.sha256")
    check(U.upload(s3, BUCKET, one) and s3.get_object(
        Bucket=BUCKET, Key="matterlib/matterlib-dev-v0.1.0/MatterLibrary-matterlib-dev-v0.1.0.txz")["Body"].read()
          == b"\x01", "a .txz without its .sha256 broke off, and goes up again")

    print("== removal ==")
    for rid in ("matterlib-dev-v0.2.0", "matterlib-dev-v0.3.0", "matterlib-0.1.0"):
        U.upload(s3, BUCKET, library(tmp, rid, b"\x03"))
    s3.put_object(Bucket=BUCKET, Key="studio/nightly/Linux/x/build.json",
                  Body=json.dumps({"matter_library": "matterlib-dev-v0.2.0"}).encode())
    now = datetime.now(UTC)
    check(U.remove_unnamed(s3, BUCKET, "matterlib-dev-v0.3.0", now) == [],
          "nothing that went up within a day is removed")
    later = now + timedelta(days=2)
    check(U.remove_unnamed(s3, BUCKET, "matterlib-dev-v0.3.0", later) == ["matterlib-dev-v0.1.0"],
          "a dev snapshot no Build names, older than a day, is removed")
    left = {k.split("/")[1] for k in keys(s3) if k.startswith("matterlib/")}
    check(left == {"matterlib-dev-v0.2.0", "matterlib-dev-v0.3.0", "matterlib-0.1.0"},
          "kept: the one a build.json names, the one just uploaded, and the approved release")

    stale = tmp / "stale"
    stale.mkdir()
    old = library(stale, "matterlib-dev-v0.4.0", b"\x04")
    old.write_bytes(b"\x05")
    before = keys(s3)
    try:
        U.upload(s3, BUCKET, old)
        check(False, "a .sha256 that does not match its .txz is refused")
    except SystemExit:
        check(keys(s3) == before, "a .sha256 that does not match its .txz is refused, and nothing goes up")

    print("== the file's name ==")
    try:
        U.release_id(tmp / "other.txz")
        check(False, "a file not named MatterLibrary-<id>.txz is refused")
    except SystemExit:
        check(True, "a file not named MatterLibrary-<id>.txz is refused")

print(f"\n{'FAIL' if fails else 'PASS'}: {len(fails)} failed")
sys.exit(1 if fails else 0)
