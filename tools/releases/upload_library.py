#!/usr/bin/env python3
"""Upload a Library file (``pack_library.py``) to the bucket Studio's download page reads.

    upload_library.py FILE BUCKET        AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY in the environment

The bucket is Hetzner Object Storage in Falkenstein, spoken to as S3; Studio uploads its Builds to
it (``IMRSV_Studio/.github/CI.md``). ``FILE`` goes to ``matterlib/<id>/``:

* the ``.txz`` first, its ``.sha256`` last, so a ``.txz`` without one is an upload that broke off,
  and goes up again;
* nothing goes up when the ``.sha256`` is there with the same checksum;
* a different checksum for the same id fails, naming both: one id is one set of bytes.

Then each dev snapshot (``matterlib/matterlib-dev-*/``) that no Studio Build names (no
``build.json`` under ``studio/``), that is not the one just uploaded and that nothing went up to for
a day is removed: a snapshot is uploaded before a Build names it, and a day leaves room for that.
An approved release (``matterlib-<version>``) is never removed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

import boto3
from botocore.config import Config

ENDPOINT = "https://fsn1.your-objectstorage.com"
REGION = "fsn1"
LIBRARIES = "matterlib/"
BUILDS = "studio/"
BUILD_JSON = "build.json"
DEV = "matterlib-dev-"
UNNAMED_KEPT = timedelta(days=1)
PREFIX, SUFFIX = "MatterLibrary-", ".txz"


def client():
    # An empty key would send boto3 on to any credentials the machine has. Checksums only where S3 requires them:
    # boto3's default CRC headers are AWS's, and S3-compatible stores such as Hetzner's refuse them. upload_file sends a
    # file over 8 MB in parts, as one PUT stops at 5 GB.
    for key in ("AWS_ACCESS_KEY_ID", "AWS_SECRET_ACCESS_KEY"):
        if not os.environ.get(key):
            sys.exit(f"upload_library: {key} is empty")
    return boto3.client(
        "s3", endpoint_url=ENDPOINT, region_name=REGION,
        config=Config(request_checksum_calculation="when_required", response_checksum_validation="when_required"))


def release_id(file: Path) -> str:
    if not (file.name.startswith(PREFIX) and file.name.endswith(SUFFIX)) or file.name == PREFIX + SUFFIX:
        sys.exit(f"upload_library: {file.name} is not a Library file's name: {PREFIX}<id>{SUFFIX}")
    return file.name.removeprefix(PREFIX).removesuffix(SUFFIX)


def read_key(s3, bucket: str, key: str) -> str | None:
    try:
        return s3.get_object(Bucket=bucket, Key=key)["Body"].read().decode()
    except s3.exceptions.NoSuchKey:
        return None


def _pages(s3, bucket: str, prefix: str, **listing):
    # A listing returns at most 1000 entries a page.
    return s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix=prefix, **listing)


def objects(s3, bucket: str, prefix: str) -> list[dict]:
    return [o for page in _pages(s3, bucket, prefix) for o in page.get("Contents", [])]


def folders(s3, bucket: str, prefix: str) -> list[str]:
    return [p["Prefix"] for page in _pages(s3, bucket, prefix, Delimiter="/") for p in page.get("CommonPrefixes", [])]


def upload(s3, bucket: str, file: Path) -> bool:
    """`file` and its .sha256 to matterlib/<id>/. False, said, when the bucket holds the id under another checksum."""
    folder = f"{LIBRARIES}{release_id(file)}/"
    sha = Path(f"{file}.sha256")
    wanted, name = sha.read_text(encoding="utf-8").split()
    with file.open("rb") as f:
        actual = hashlib.file_digest(f, "sha256").hexdigest()
    if (wanted, name) != (actual, file.name):
        raise SystemExit(f"upload_library: {sha.name} does not describe {file.name} (an older pack's?): pack again")
    there = read_key(s3, bucket, f"{folder}{sha.name}")
    if there is None:
        for path in (file, sha):
            s3.upload_file(str(path), bucket, f"{folder}{path.name}")
        print(f"uploaded {file.name} to s3://{bucket}/{folder}")
    elif (got := there.split()[0]) != wanted:
        print(f"upload_library: s3://{bucket}/{folder} holds checksum {got}, but {file.name} has {wanted}: one id "
              "packed to different bytes", file=sys.stderr)
        return False
    else:
        print(f"s3://{bucket}/{folder} holds {file.name} already")
    return True


def remove_unnamed(s3, bucket: str, keep: str, now: datetime) -> list[str]:
    """Each dev snapshot no build.json under studio/ names, other than `keep`, nothing went up to for UNNAMED_KEPT."""
    named = {keep}
    for o in objects(s3, bucket, BUILDS):
        # A build.json a Studio job removes between the listing and the read names nothing any more.
        if o["Key"].endswith(f"/{BUILD_JSON}") and (text := read_key(s3, bucket, o["Key"])):
            named.add(json.loads(text)["matter_library"])
    removed = []
    for folder in folders(s3, bucket, LIBRARIES):
        rid = folder.removeprefix(LIBRARIES).rstrip("/")
        if not rid.startswith(DEV) or rid in named:
            continue
        held = objects(s3, bucket, folder)
        if all(o["LastModified"] < now - UNNAMED_KEPT for o in held):
            # One at a time: S3's bulk delete requires a checksum header, which S3-compatible stores may refuse. The
            # .sha256 first, as it goes up last: a removal cut short leaves nothing that looks complete.
            for o in sorted(held, key=lambda o: not o["Key"].endswith(".sha256")):
                s3.delete_object(Bucket=bucket, Key=o["Key"])
            print(f"removed s3://{bucket}/{folder} (no Build in s3://{bucket}/{BUILDS} names it)")
            removed.append(rid)
    return removed


def main() -> int:
    ap = argparse.ArgumentParser(description="Upload a Library file to the bucket.")
    ap.add_argument("file", type=Path, help="MatterLibrary-<id>.txz, its .sha256 beside it")
    ap.add_argument("bucket")
    args = ap.parse_args()
    file, bucket = args.file, args.bucket
    s3 = client()
    if not upload(s3, bucket, file):
        return 1
    remove_unnamed(s3, bucket, release_id(file), datetime.now(UTC))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
