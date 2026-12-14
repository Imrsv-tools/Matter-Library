#!/usr/bin/env python3
"""Validator orchestrator (Phase 53) — runs the full §6 automated gate set.

    uv run tools/validators/run_all.py [--strict] [--only L,…] [--skip L,…] [--list] [--fresh] [--repo-root <dir>]

--only / --skip run part of the gate by lane name (--list prints the names). A partial run
reports each lane it left out as NOT RUN and never reads ALL PASS; --strict refuses one.
The compression and staging lanes encode only what the encode cache (compress_textures.py)
does not hold, so adding one article encodes only its textures; a cold cache, or --fresh
(before a release), encodes them all: about an hour with the emulated encoder.

Each lane reports PASS, FAIL or SKIP (a surface or tool not present, with the reason):
  1. grammar fixtures        — fixtures/grammar_cases.json (must-pass / must-fail)
  2. per-material            — validate_material.py over MatterLibrary/materials/**.mtlx
  3. manifest                — validate_manifest.py over the newest library/releases/*.lock.yaml
  4. determinism             — recipe .mtlx assembly byte-stability
  4b. recipe                 — validate_recipe.py over every recipe (G1 keys, G2 schema,
                               G3 taxonomy, G5 path, G6 plausibility, G7 layers) + the RED
                               fixtures/recipes/*.json, each rejected by its own guard
  5. catalog freshness/valid — projected runtime catalog is byte-current + rejects dangling ids
  6. provenance / projection — promotion-metadata gates + no-runtime-projection guard
  6b. asset library current  — the COMMITTED blender/asset_library/MatterLibrary.blend carries
                               every Creator-selectable article in the tree and none that left it
                               (verify_asset_library.py in Blender; skips without Blender)
  (7. fixture sync — REMOVED from the gate 2026-09-23: it read a consumer's checkout, and a
      producer gate must not (R1). The check lives on as tools/validators/check_fixture_sync.py,
      moving to the consumer side — docs/Planning/PlatformDependencies.md P8.)
  8. compression negative    — the compressed-output validator REJECTS corrupt/mismatched .dds
  9. compression             — source textures compress to deterministic, valid BCn .dds
                               (encoder-gated: skips if compressonatorcli is absent)
 9b. staging                 — the release-staging producer assembles a complete, self-contained
                               {png, dds} per-release snapshot (encoder-gated)
 10. approval gate           — the external release-level approval artifact is well-formed +
                               references the frozen-payload hashes (positive + shallow-negative)
 11. freeze lock             — the complete-payload hash-lock is deterministic + tamper-detecting
                               (RD-4: catalog/manifest/.mtlx/textures[/.dds])
 12. approval binds freeze   — a PROMOTED approval artifact references the release's ACTUAL frozen
                               hashes (RD-1/RD-4: the approved release IS the frozen candidate);
                               skips pre-promotion
 12b. release verify        — every COMMITTED freeze record still reproduces from the tree (a
                               shipped file edited in place, or LFS pointer files, fail here);
                               the staged .dds/.hdr sets are re-verified when the staging tree is
                               present (or, for a release without HDRIs, the encoder can build it)
 13. activation             — activate_release.py verifies install-readiness + switches the
                               active-release selector ATOMICALLY (a failure leaves the prior
                               release active — RD-3/RD-5); skips pre-promotion
 14. tool tests             — every test_*.py under tools/ and blender/, under the interpreter
                               its imports need (Blender for bpy, the USD-tools Python for pxr);
                               SKIPs a script whose interpreter is absent, naming it (Phase20)

Exit 0 iff no lane FAILs — and, with --strict, no lane SKIPs either (the full check before merging).
"""

from __future__ import annotations

import argparse
import json
import signal
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "converters"))
sys.path.insert(0, str(HERE.parent / "compressors"))
sys.path.insert(0, str(HERE.parent / "releases"))

import validate_material as vm        # noqa: E402
import validate_manifest as vman      # noqa: E402
import validate_recipe as vr          # noqa: E402
from assemble_mtlx import assemble, MaterialSpec  # noqa: E402
import project_runtime_catalog as prc  # noqa: E402
import compress_textures as ct        # noqa: E402
import validate_approval as va        # noqa: E402
import freeze_release as fr           # noqa: E402
import stage_release as sr           # noqa: E402
import activate_release as ar        # noqa: E402

# A lane returns True (PASS), False (FAIL) or SKIP. A skip is NOT a pass: the summary names it,
# and --strict (the full check before merging) fails on it. Before 2026-09-23 every skip returned True and read as PASS.
SKIP = "SKIP"


def encoder_absent() -> str:
    return (f"pinned encoder compressonatorcli {ct.PINNED_VERSION} not found at {ct.COMPRESSONATOR}; "
            f"set COMPRESSONATORCLI to run this lane")


def run_grammar_fixtures() -> bool:
    cases = json.loads((HERE / "fixtures" / "grammar_cases.json").read_text(encoding="utf-8"))
    ok = True
    print("== grammar fixtures ==")
    for name in cases["must_pass"]:
        errs = vm.check_grammar(name)
        good = not errs
        print(f"  [{'PASS' if good else 'FAIL'}] must-pass {name}: {'ok' if good else errs}")
        ok = ok and good
    for name in cases["must_fail"]:
        errs = vm.check_grammar(name)
        good = bool(errs)
        print(f"  [{'PASS' if good else 'FAIL'}] must-fail {name}: {'rejected' if good else 'WRONGLY ACCEPTED'}")
        ok = ok and good
    return ok


def run_materials(root: Path) -> bool:
    materials = sorted((root / "MatterLibrary" / "materials").rglob("*.mtlx"))
    if not materials:
        print("== per-material == (skip: no .mtlx under MatterLibrary/materials)")
        return SKIP
    print("== per-material ==")
    rc = vm.main([str(p) for p in materials])
    return rc == 0


def run_manifest(root: Path) -> bool:
    releases = sorted((root / "library" / "releases").glob("*.lock.yaml")) \
        if (root / "library" / "releases").exists() else []
    if not releases:
        print("== manifest == (skip: no library/releases/*.lock.yaml)")
        return SKIP
    print("== manifest ==")
    rc = vman.main([str(releases[-1])])
    return rc == 0


def run_determinism(root: Path) -> bool:
    recipes = sorted((root / "tools" / "converters" / "recipes").glob("*.json")) \
        if (root / "tools" / "converters" / "recipes").exists() else []
    if not recipes:
        print("== determinism == (skip: no tools/converters/recipes/*.json)")
        return SKIP
    print("== determinism ==")
    ok = True
    for r in recipes:
        spec = MaterialSpec.from_dict(json.loads(r.read_text(encoding="utf-8")))
        stable = assemble(spec) == assemble(spec)
        print(f"  [{'PASS' if stable else 'FAIL'}] {spec.name}: {'byte-stable' if stable else 'NON-DETERMINISTIC'}")
        ok = ok and stable
    return ok


# Each RED recipe fixture and the guard that must reject it (fixtures/recipes/).
# FALSE RED: 2026-10-14 — Phase16 16.1 made `contributor` required and the fixtures lacked it, so
# ten failed on G2 before their own guard; wrong_type "passed" G2 on that same missing key. Each
# fixture now has the key, so it fails only on its own defect (Phase16 16.1).
RECIPE_FIXTURES = {
    "unknown_key.json": "G1",
    "wrong_type.json": "G2",
    "class_not_in_taxonomy.json": "G3",
    "path_disagrees.json": "G5",
    "albedo_above_one.json": "G6",
    "ior_implausible.json": "G6",
    "overlay_missing_texture.json": "G7",
    "too_many_overlays.json": "G7",
    "dead_mask.json": "G7",
    "virtual_with_layers.json": "G7",
    "deposit_wrong_slot.json": "G7",     # Phase10: a deposit's colour is its own slot's port
    "set_port_wrong_master.json": "G7",  # Phase12: the see-through colour port off its masters
    "missing_contributor.json": "G2",    # Phase16: every article says who gave it (RD-P16-11)
    # Phase18 (RD-P18-5): a fitted picture against its part mesh; pictures in fixtures/recipes/pictures/
    "fit_unknown_mesh.json": "G2",       # fits names no part mesh (the schema's enum)
    "fit_wrong_size.json": "G8",         # 1024 for a 2048 mesh
    "fit_island_bare.json": "G8",        # one island left unpainted
    "off_scale.json": "G9",              # Phase19 (RD-P19-2): a 0.8 m tile tagged s1
}


def run_recipe(root: Path) -> bool:
    """Phase03 3.2: every real recipe passes the recipe guards, and every RED fixture is
    rejected FOR ITS REASON (the named guard), so the lane is shown working both ways."""
    recipes = sorted((root / "tools" / "converters" / "recipes").glob("*.json"))
    if not recipes:
        print("== recipe == (skip: no tools/converters/recipes/*.json)")
        return SKIP
    print("== recipe ==")
    schema = vr.load_schema()
    ok = vr.main([str(r) for r in recipes]) == 0
    fxdir = HERE / "fixtures" / "recipes"
    found = {p.name for p in fxdir.glob("*.json")}
    for name in sorted(set(RECIPE_FIXTURES) | found):
        guard = RECIPE_FIXTURES.get(name)
        if guard is None or name not in found:
            print(f"  [FAIL] fixture {name}: {'not registered in RECIPE_FIXTURES' if guard is None else 'missing'}")
            ok = False
            continue
        errs = vr.check_recipe(json.loads((fxdir / name).read_text(encoding="utf-8")), schema)
        hit = any(e.startswith(guard + " ") for e in errs)
        print(f"  [{'PASS' if hit else 'FAIL'}] RED {name}: "
              + (f"rejected by {guard}" if hit else f"NOT rejected by {guard} (got {errs or 'no error'})"))
        ok = ok and hit
    return ok


def run_catalog_freshness(root: Path) -> bool:
    """Phase 56: the committed runtime catalog is byte-current with — and deterministic
    from — the authored lockfile. Re-project and diff: a drift between the YAML lockfile
    and the committed .catalog.json (or a non-deterministic projector) fails here, so the
    two can't independently 'validate' while out of sync."""
    releases = root / "library" / "releases"
    locks = sorted(releases.glob("*.lock.yaml")) if releases.exists() else []
    if not locks:
        print("== catalog freshness == (skip: no library/releases/*.lock.yaml)")
        return SKIP
    print("== catalog freshness ==")
    ok = True
    materials_root = root / "MatterLibrary" / "materials"
    for lock in locks:
        catalog = lock.with_name(lock.name.replace(".lock.yaml", ".catalog.json"))
        try:
            projected = prc.project_to_string(lock, materials_root)
        except Exception as exc:  # noqa: BLE001
            print(f"  [FAIL] {lock.name}: projection error: {exc}")
            ok = False
            continue
        if not catalog.exists():
            print(f"  [FAIL] {lock.name}: committed {catalog.name} missing (run project_runtime_catalog.py)")
            ok = False
            continue
        committed = catalog.read_text(encoding="utf-8")
        # determinism: a second projection is byte-identical to the first
        deterministic = (projected == prc.project_to_string(lock, materials_root))
        fresh = (committed == projected)
        good = deterministic and fresh
        detail = "byte-current + deterministic" if good else (
            ("NON-DETERMINISTIC; " if not deterministic else "") +
            ("DRIFTED from lockfile" if not fresh else ""))
        print(f"  [{'PASS' if good else 'FAIL'}] {catalog.name}: {detail}")
        ok = ok and good
    return ok


def run_catalog_validation(root: Path) -> bool:
    """Phase 56: the projector REJECTS a malformed / dangling-id manifest (validation, not a
    silent empty projection). Drives the negative fixture through project_to_string and asserts
    it raises."""
    fixture = HERE / "fixtures" / "dangling_manifest.lock.yaml"
    if not fixture.exists():
        print("== catalog validation == (skip: no dangling_manifest fixture)")
        return SKIP
    print("== catalog validation ==")
    materials_root = root / "MatterLibrary" / "materials"
    try:
        prc.project_to_string(fixture, materials_root)
        print(f"  [FAIL] {fixture.name}: WRONGLY ACCEPTED a dangling id")
        return False
    except Exception:  # noqa: BLE001
        print(f"  [PASS] {fixture.name}: rejected (dangling id)")
        return True


def run_provenance_gate(root: Path) -> bool:
    """Phase 60: the shipped-pixel no-ship gate REJECTS a promoted texture without provenance
    and a promoted material binding an under-promoted texture (validation, not silent pass).
    Drives the RED fixtures through validate_manifest and asserts each FAILS for its reason."""
    fixtures = [
        ("provenance_missing.lock.yaml", "promoted texture missing provenance"),
        ("coverage_underpromoted.lock.yaml", "promoted material binds under-promoted texture"),
        ("approved_rank_shallow_evidence.lock.yaml",
         "approved ambientCG texture with shallow (doc-path) evidence, not {url, sha256}"),
    ]
    materials_root = root / "MatterLibrary" / "materials"
    present = [(HERE / "fixtures" / f, why) for f, why in fixtures if (HERE / "fixtures" / f).exists()]
    if not present:
        print("== provenance gate == (skip: no provenance RED fixtures)")
        return SKIP
    print("== provenance gate ==")
    ok = True
    for fixture, why in present:
        results = vman.validate_manifest(fixture, materials_root)
        rejected = any(not good for _, good, _ in results)
        print(f"  [{'PASS' if rejected else 'FAIL'}] {fixture.name}: "
              f"{'rejected (' + why + ')' if rejected else 'WRONGLY ACCEPTED — gate is tautological'}")
        ok = ok and rejected
    return ok


def run_no_projection_guard(root: Path) -> bool:
    """Phase 60: provenance/license/evidence and per-texture status are authoring/promotion
    metadata and must NEVER reach the runtime catalog (RuntimeCatalog 'not v1'; no runtime
    consumer). Projects every lockfile and asserts none of those tokens appear in the JSON.
    A regression that starts projecting provenance fails here."""
    releases = root / "library" / "releases"
    locks = sorted(releases.glob("*.lock.yaml")) if releases.exists() else []
    if not locks:
        print("== no-projection guard == (skip: no lockfiles)")
        return SKIP
    print("== no-projection guard ==")
    materials_root = root / "MatterLibrary" / "materials"
    banned = ("provenance", "evidence", "license")
    ok = True
    for lock in locks:
        try:
            projected = prc.project_to_string(lock, materials_root)
        except Exception as exc:  # noqa: BLE001
            print(f"  [FAIL] {lock.name}: projection error: {exc}")
            ok = False
            continue
        leaked = [tok for tok in banned if tok in projected]
        good = not leaked
        print(f"  [{'PASS' if good else 'FAIL'}] {lock.name}: "
              f"{'no promotion metadata projected' if good else 'LEAKED ' + ', '.join(leaked)}")
        ok = ok and good
    return ok


def run_compression_negative(root: Path) -> bool:
    """Phase 60sq2.4: the compressed-output validator REJECTS corrupt/mismatched .dds.

    Drives the deliberately-corrupt negative fixtures through
    compress_textures.read_dds_header / validate_output and asserts each is
    rejected for its intended reason — the RED half of the compression validation
    gate (§14a). Needs NO encoder, so it always runs."""
    fxdir = Path(ct.__file__).resolve().parent / "fixtures"
    structural = ["bad_magic.dds", "truncated_header.dds", "truncated_dx10.dds"]
    present = [f for f in structural if (fxdir / f).exists()]
    mismatch = fxdir / "format_mismatch.dds"
    if not present and not mismatch.exists():
        print("== compression negative == (skip: no negative .dds fixtures)")
        return SKIP
    print("== compression negative ==")
    ok = True
    for name in present:
        try:
            ct.read_dds_header(fxdir / name)
            print(f"  [FAIL] {name}: WRONGLY PARSED a corrupt .dds")
            ok = False
        except ValueError:
            print(f"  [PASS] {name}: rejected (corrupt structure)")
    if mismatch.exists():
        # A structurally-valid BC4 (ATI1) .dds fails when the record expected BC7.
        rec = {"dst": str(mismatch), "w": 4, "h": 4, "mips": 1, "bc": "BC7"}
        good, detail = ct.validate_output(rec)
        rejected = not good
        print(f"  [{'PASS' if rejected else 'FAIL'}] format_mismatch.dds: "
              f"{'rejected (' + detail + ')' if rejected else 'WRONGLY ACCEPTED a role<->format mismatch'}")
        ok = ok and rejected
    return ok


def run_compression(root: Path, fresh: bool = False) -> bool:
    """Phase 60sq2.4: the source texture tree compresses to deterministic, structurally
    valid, mip-complete BCn .dds: compress_textures.prove_tree (two encodes, the same bytes;
    its header says what the encode cache spares and what --fresh, passed on as fresh, redoes).

    Encoder-gated: skips with a note when compressonatorcli is absent (CI without the
    pinned encoder) — mirrors run_all's skip-if-surface-absent policy."""
    src_root = root / "MatterLibrary" / "textures"
    if not src_root.exists():
        print("== compression == (skip: no MatterLibrary/textures)")
        return SKIP
    if not Path(ct.COMPRESSONATOR).exists() or not ct._check_encoder():
        print(f"== compression == (skip: {encoder_absent()})")
        return SKIP
    print("== compression ==")
    return ct.prove_tree(src_root, fresh=fresh)


def run_staging(root: Path) -> bool:
    """Phase 60sq2.5: the release-staging producer assembles a COMPLETE, self-contained
    {png, dds} snapshot for every shipped source texture, at the per-release staging layout.

    Builds the newest release into a TEMP staging root, then verify()s completeness (every
    source PNG present + a valid, role-correct, mip-complete .dds sibling). Distinct from the
    `compression` lane: that proves the ENCODER is deterministic over the source tree; this
    proves the PRODUCER assembles the full release snapshot at the right layout — it FAILs if
    the producer drops a texture, misses a PNG, or emits a wrong-format/corrupt .dds (§14a).

    Encoder-gated: skips with a note when compressonatorcli is absent (build needs it)."""
    releases = root / "library" / "releases"
    catalogs = sorted(releases.glob("matterlib-*.catalog.json"), key=lambda p: p.name) \
        if releases.exists() else []
    if not catalogs:
        print("== staging == (skip: no release catalog)")
        return SKIP
    version = catalogs[-1].name[len("matterlib-"):-len(".catalog.json")]  # newest, e.g. 0.1.0
    if not Path(ct.COMPRESSONATOR).exists() or not ct._check_encoder():
        print(f"== staging == (skip: {encoder_absent()})")
        return SKIP
    print("== staging ==")
    import tempfile as _tf
    staging_root = Path(_tf.mkdtemp(prefix="mtc_stage_"))
    try:
        ok, records = sr.build(root, version, staging_root)
        if not ok:
            print("  [FAIL] staging build errored (see above)")
            return False
        errs = sr.verify(root, version, staging_root)
        for e in errs:
            print(f"  [FAIL] {e}")
        good = not errs
        if good:
            print(f"  [PASS] {version}: {len(records)} textures staged as a complete "
                  f"{{png, dds}} snapshot")
        return good
    finally:
        import shutil as _sh
        _sh.rmtree(staging_root, ignore_errors=True)


def run_approval_gate(root: Path) -> bool:
    """Phase 60sq2.3.2 (RD-1): the external release-level approval artifact is well-formed and
    references the frozen-payload hashes.

    A validator only CHECKS; the artifact is CREATED by the terminal promotion (promote_release.py,
    60sq2.12), so no real approval exists pre-promotion and the real-surface check skips-if-absent.
    A POSITIVE fixture proves the validator ACCEPTS a well-formed approval; the SHALLOW negative
    fixture (empty payload_sha256 — a promotion that never actually froze) proves it REJECTS, the
    RED half that keeps the gate non-tautological (§14a)."""
    fxdir = HERE.parent / "releases" / "fixtures"
    releases = root / "library" / "releases"
    real = sorted(releases.glob("*.approval.json")) if releases.exists() else []
    valid_fx = fxdir / "approval_valid.approval.json"
    shallow_fx = fxdir / "approval_shallow.approval.json"
    if not real and not valid_fx.exists() and not shallow_fx.exists():
        print("== approval gate == (skip: no approval artifacts or fixtures)")
        return SKIP
    print("== approval gate ==")
    ok = True
    for ap in real:  # any real approval MUST validate clean
        errs = [d for _, good, d in va.validate_approval(ap, releases) if not good]
        print(f"  [{'PASS' if not errs else 'FAIL'}] {ap.name}: {'valid' if not errs else '; '.join(errs)}")
        ok = ok and not errs
    if valid_fx.exists():  # the positive fixture MUST validate clean
        errs = [d for _, good, d in va.validate_approval(valid_fx, None) if not good]
        print(f"  [{'PASS' if not errs else 'FAIL'}] {valid_fx.name}: {'valid' if not errs else '; '.join(errs)}")
        ok = ok and not errs
    if shallow_fx.exists():  # the negative fixture MUST be rejected (else the gate is tautological)
        rejected = any(not good for _, good, _ in va.validate_approval(shallow_fx, None))
        print(f"  [{'PASS' if rejected else 'FAIL'}] {shallow_fx.name}: "
              f"{'rejected (shallow approval)' if rejected else 'WRONGLY ACCEPTED — gate is tautological'}")
        ok = ok and rejected
    return ok


def run_freeze_lock(root: Path) -> bool:
    """Phase 60sq2.3.3 (RD-4): the complete-payload hash-lock is deterministic, self-consistent,
    and verify() catches tampering.

    Freezes the newest release, re-freezes (byte-identical payload_digest), self-verifies against
    the on-disk payload, and flips one recorded hash to prove verify() REJECTS — the RED half that
    keeps the hash-lock non-tautological (§14a). Skips if no release catalog is present."""
    releases = root / "library" / "releases"
    catalogs = sorted(releases.glob("matterlib-*.catalog.json"), key=lambda p: p.name)
    if not catalogs:
        print("== freeze lock == (skip: no release catalog)")
        return SKIP
    version = catalogs[-1].name[len("matterlib-"):-len(".catalog.json")]  # newest, e.g. 0.1.0
    print("== freeze lock ==")
    try:
        rec = fr.compute_freeze(root, version)
        rec2 = fr.compute_freeze(root, version)
    except Exception as exc:  # noqa: BLE001
        print(f"  [FAIL] {version}: compute error: {exc}")
        return False
    ok = True
    det = rec["payload_digest"] == rec2["payload_digest"]
    print(f"  [{'PASS' if det else 'FAIL'}] {version} determinism: "
          f"{'byte-identical payload_digest' if det else 'NON-DETERMINISTIC'}")
    ok = ok and det
    clean = fr.verify_freeze(root, rec)
    print(f"  [{'PASS' if not clean else 'FAIL'}] {version} self-verify: "
          f"{'matches on-disk payload' if not clean else '; '.join(clean)}")
    ok = ok and not clean
    import copy
    tampered = copy.deepcopy(rec)
    tampered["payload_sha256"]["catalog"] = "f" * 64  # not the real catalog hash
    rejected = bool(fr.verify_freeze(root, tampered))
    print(f"  [{'PASS' if rejected else 'FAIL'}] {version} tamper-detection: "
          f"{'a mutated payload hash is rejected' if rejected else 'WRONGLY ACCEPTED — hash-lock is tautological'}")
    ok = ok and rejected
    return ok


STAGED_SETS = ("dds_set", "hdris_set")  # the parts of a freeze that live only in the staging tree


def run_approval_binds_freeze(root: Path) -> bool:
    """Phase 60sq2.11 regression wall (RD-1/RD-4): a REAL (promoted) approval artifact must
    reference the ACTUAL frozen payload — not merely a well-formed hash set.

    validate_approval (the approval_gate lane) checks only the artifact's SHAPE (64-hex map);
    it cannot see whether those hashes are the release's real frozen hashes. This lane pins the
    audience-proof invariant 'the approved release IS the qualified candidate, byte-for-byte':
      (1) approval.payload_sha256 + payload_digest EQUAL the release's committed freeze record
          (a promotion that referenced the wrong / a shallow hash set fails — pure JSON, no encoder);
      (2) that committed freeze STILL verifies against the on-disk complete payload incl. .dds
          (when the staging tree is present — a post-approval payload mutation fails).
    Skips if no real approval exists (pre-promotion). RED-demoable: mutate one approval hash -> FAIL."""
    releases = root / "library" / "releases"
    approvals = sorted(releases.glob("*.approval.json")) if releases.exists() else []
    if not approvals:
        print("== approval binds freeze == (skip: no promoted approval artifacts)")
        return SKIP
    print("== approval binds freeze ==")
    ok = True
    for ap in approvals:
        data = json.loads(ap.read_text(encoding="utf-8"))
        version = data.get("release", "")
        freeze = releases / f"matterlib-{version}.freeze.json"
        if not freeze.exists():
            print(f"  [FAIL] {ap.name}: references release {version!r} with NO freeze record")
            ok = False
            continue
        rec = json.loads(freeze.read_text(encoding="utf-8"))
        hashes_match = (data.get("payload_sha256") == rec.get("payload_sha256")
                        and data.get("payload_digest") == rec.get("payload_digest"))
        staging_dir = root / "library" / "staging" / f"matterlib-{version}"
        if staging_dir.exists():
            # only a record that claims staged files is held to them: the folder is git-ignored, and
            # an old one beside a release frozen without its .dds is not a drift (Issue #4)
            staged = any(k in rec.get("payload_sha256", {}) for k in STAGED_SETS)
            drift = fr.verify_freeze(root, rec, staging_dir if staged else None)
            ondisk = (f"freeze matches on-disk payload ({'incl .dds' if staged else 'it claims no staged files'})"
                      if not drift else "; ".join(drift[:2]))
        else:
            drift = []  # no staging/encoder: the approval<->freeze hash-binding still pins the
                        # reference; the on-disk .dds re-verify is covered by the staging/freeze_lock lanes.
            ondisk = "on-disk re-verify skipped (no staging tree)"
        good = hashes_match and not drift
        detail = (f"references the frozen candidate byte-for-byte; {ondisk}" if good
                  else ("approval hashes != freeze record (references a non-frozen payload)"
                        if not hashes_match else ondisk))
        print(f"  [{'PASS' if good else 'FAIL'}] {ap.name}: {detail}")
        ok = ok and good
    return ok


# CAUGHT: 2026-09-25 — freeze/staging hashed EVERY PNG on disk, so one new draft texture broke the frozen
#   hash of matterlib-0.1.0; the selector now reads the lock (Phase03 3.3, the release-scope commit).
def run_release_verify(root: Path):
    """Phase02 2.2: every SHIPPED release still reproduces, byte for byte, from this tree.

    Re-verifies each COMMITTED freeze record (library/releases/*.freeze.json) against the files
    on disk — unlike `freeze_lock`, which checks only a record it has just computed itself, and
    `approval_binds_freeze`, which compares JSON to JSON. This is the lane that fails when a
    shipped texture or .mtlx is edited in place, or when the textures are Git LFS pointer files
    rather than the real pixels (a clone without git-lfs).

    The staged sets (`.dds`, and the stamped `.hdr` of a release that lists HDRIs, #426) are
    re-verified when the release's staging tree exists, or when the pinned encoder can build one
    for a release without HDRIs (a release's cubes take minutes a sky, so it is never rebuilt
    here); otherwise the lane checks every other part and names the staged sets as not re-verified. This is the hash MECHANISM only: the vNN immutability rule
    is Version Management's."""
    releases = root / "library" / "releases"
    records = sorted(releases.glob("*.freeze.json")) if releases.exists() else []
    if not records:
        print("== release verify == (skip: no committed library/releases/*.freeze.json)")
        return SKIP
    print("== release verify ==")
    import shutil as _sh
    encoder = Path(ct.COMPRESSONATOR).exists() and ct._check_encoder()
    ok = True
    for path in records:
        rec = json.loads(path.read_text(encoding="utf-8"))
        version = rec.get("release", "")
        # The freeze record hashes .dds PATHS as well as bytes, relative to the repo root, so the
        # set can only be re-verified at its canonical place: library/staging/matterlib-<V>/
        # (gitignored; where `stage_release.py build` writes). Build it there only if absent, and
        # remove only what this lane created.
        created = None
        staging_root = sr.default_staging_root(root)
        staging = staging_root / f"matterlib-{version}"
        staged_sets = [k for k in STAGED_SETS if k in rec.get("payload_sha256", {})]
        if not staging.is_dir() and staged_sets and "hdris_set" not in staged_sets and encoder:
            created = staging
            built, _ = sr.build(root, version, staging_root)
            if not built:
                print(f"  [FAIL] matterlib-{version}: staging build for the .dds re-verify errored")
                ok = False
                _sh.rmtree(created, ignore_errors=True)
                continue
        fresh = None
        # fixed now: a staging dir this lane built is removed below. A leftover folder beside a
        # record that claims no staged files is not part of that release (Issue #4).
        full = bool(staged_sets) and staging.is_dir()
        try:
            if full:  # the complete payload, .dds included
                errs = fr.verify_freeze(root, rec, staging)
                note = "complete payload incl. the staged files"
                if errs:
                    fresh = fr.compute_freeze(root, version, staging)
            else:  # every part but the staged sets, key by key
                try:
                    fresh = fr.compute_freeze(root, version, None)
                    ps = fresh["payload_sha256"]
                    errs = [f"payload_sha256[{k}] mismatch: recorded {v[:12]}… != on-disk {str(ps.get(k))[:12]}…"
                            for k, v in rec.get("payload_sha256", {}).items()
                            if k not in staged_sets and ps.get(k) != v]
                except FileNotFoundError as exc:
                    errs = [f"cannot recompute: {exc}"]
                why = ("no staging tree; a release with HDRIs is not rebuilt here" if "hdris_set" in staged_sets
                       else encoder_absent())
                note = (f"every part except {' and '.join(staged_sets)} (not re-checked: {why})"
                        if staged_sets else "complete payload")
        finally:
            if created is not None:
                _sh.rmtree(created, ignore_errors=True)
                try:
                    staging_root.rmdir()  # only if now empty — never another release's staging
                except OSError:
                    pass
        for e in errs:
            print(f"  [FAIL] matterlib-{version}: {e}")
        if errs and fresh is not None:  # name the files, not just the set
            def _by_path(files):
                return {e["path"]: e["sha256"] for group in files.values() for e in group}
            was, now = _by_path(rec.get("files", {})), _by_path(fresh.get("files", {}))
            if not full:
                was = {p: h for p, h in was.items() if not p.endswith((".dds", ".hdr"))}
            changed = sorted(p for p in was if p in now and was[p] != now[p])
            missing = sorted(p for p in was if p not in now)
            added = sorted(p for p in now if p not in was)
            for label, paths in (("changed", changed), ("missing", missing), ("added", added)):
                for p in paths[:5]:
                    print(f"         {label}: {p}")
                if len(paths) > 5:
                    print(f"         … and {len(paths) - 5} more {label}")
        if not errs:
            print(f"  [PASS] matterlib-{version}: reproduces from the tree — {note}")
        ok = ok and not errs
    return ok


def run_activation(root: Path) -> bool:
    """Phase 60sq2.13 (RD-3/RD-5): activate_release.py verifies install-readiness and switches the
    active-release selector ATOMICALLY — a failure before the switch leaves the prior release active.

    Builds a SELF-CONTAINED synthetic runtime install root from the committed release artifacts (the
    approved release's catalog + a materials/ payload dir + the whole staged release folder when
    present: textures/, hdris/, thumbnails/) and drives:
      (1) positive  — a ready install activates (selector switches) + resolve-check resolves;
      (2) atomicity — a corrupt installed catalog is REFUSED and the PRIOR selector is UNCHANGED,
                      the RED half that proves the switch is guarded (§14a).
    Needs a promoted approval; skips pre-promotion. The .dds/.hdr re-check needs the staging tree
    (falls back to catalog-only when it is absent — the catalog guard is still failable)."""
    import tempfile as _tf
    import shutil as _sh
    releases = root / "library" / "releases"
    approvals = sorted(releases.glob("*.approval.json")) if releases.exists() else []
    if not approvals:
        print("== activation == (skip: no promoted approval artifact)")
        return SKIP
    version = json.loads(approvals[-1].read_text(encoding="utf-8")).get("release", "")
    src_catalog = releases / f"matterlib-{version}.catalog.json"
    if not src_catalog.exists():
        print(f"== activation == (skip: no catalog for approved release {version})")
        return SKIP
    print("== activation ==")
    staging = root / "library" / "staging" / f"matterlib-{version}"
    rt = Path(_tf.mkdtemp(prefix="mtc_activate_"))
    ok = True
    try:
        inst = rt / "releases" / f"matterlib-{version}"
        check_files = staging.is_dir()
        if check_files:
            _sh.copytree(staging, inst)
        (inst / "materials").mkdir(parents=True, exist_ok=True)
        _sh.copy2(src_catalog, inst / f"matterlib-{version}.catalog.json")
        # A prior selector must survive a BLOCKED activation.
        (rt / "active-release.json").write_text('{"active_release": "matterlib-PRIOR"}\n', encoding="utf-8")

        # (1) positive — a ready install activates + resolves.
        pos = ar.activate(root, rt, version, None, check_files) == 0
        active = ar._read_active(rt)
        resolves = ar.resolve_check(rt) == 0
        good1 = pos and active == f"matterlib-{version}" and resolves
        print(f"  [{'PASS' if good1 else 'FAIL'}] positive: "
              f"{'ready install activated + resolves (.dds/.hdr ' + ('re-checked' if check_files else 'skipped — no staging') + ')' if good1 else 'a ready install did NOT activate/resolve'}")
        ok = ok and good1

        # (2) atomicity — corrupt the installed catalog; activation must REFUSE and NOT touch the selector.
        (rt / "active-release.json").write_text('{"active_release": "matterlib-PRIOR"}\n', encoding="utf-8")
        cat = inst / f"matterlib-{version}.catalog.json"
        cat.write_bytes(cat.read_bytes() + b"\x00tamper")  # no longer the frozen catalog hash
        refused = ar.activate(root, rt, version, None, check_files) != 0
        unchanged = ar._read_active(rt) == "matterlib-PRIOR"
        good2 = refused and unchanged
        print(f"  [{'PASS' if good2 else 'FAIL'}] atomicity: "
              f"{'corrupt install REFUSED; prior selector unchanged' if good2 else 'a corrupt install was NOT refused, or the selector was switched anyway'}")
        ok = ok and good2

        # (3) break-glass separation (RD-5 pilot-recovery lane) — an installed but UN-APPROVED release:
        #     normal `activate` REJECTS it; `recover-unapproved` requires --confirm; the audited
        #     break-glass switch works offline. Proves the two paths are distinct + activate stays strict.
        unver = "0.0.0-recovery-test"
        uinst = rt / "releases" / f"matterlib-{unver}"
        (uinst / "materials").mkdir(parents=True, exist_ok=True)
        _sh.copy2(src_catalog, uinst / f"matterlib-{unver}.catalog.json")  # installed; NO approval exists for it
        (rt / "active-release.json").write_text('{"active_release": "matterlib-PRIOR"}\n', encoding="utf-8")
        act_refused = ar.activate(root, rt, unver, None, False) != 0          # no approval -> normal activate refuses
        noconfirm_refused = ar.recover_unapproved(rt, unver, "test", False) != 0  # recover needs --confirm
        sel_intact = ar._read_active(rt) == "matterlib-PRIOR"                 # neither rejection touched the selector
        if ar._studio_running():
            recovered, rnote = True, "recover-switch skipped (Studio running — offline guard active)"
        else:
            recovered = (ar.recover_unapproved(rt, unver, "pilot recovery regression test", True) == 0
                         and ar._read_active(rt) == f"matterlib-{unver}"
                         and (rt / "recovery-audit.jsonl").exists())
            rnote = "un-approved release recovered via audited break-glass"
        good3 = act_refused and noconfirm_refused and sel_intact and recovered
        print(f"  [{'PASS' if good3 else 'FAIL'}] break-glass: "
              f"{'normal activate REJECTS unapproved + recover needs --confirm; ' + rnote if good3 else 'the break-glass/normal-activate separation did NOT hold'}")
        ok = ok and good3
        return ok
    finally:
        _sh.rmtree(rt, ignore_errors=True)


NO_BLENDER = "needs Blender (set MATTER_BLENDER or put `blender` on PATH)"


def _blender():
    """The Blender the tools run — $MATTER_BLENDER, else `blender` on PATH, else None — and an env
    without the host's USD/Python variables (Blender bundles its own; see check_exporter.sh)."""
    import os
    import shutil
    drop = ("LD_LIBRARY_PATH", "PYTHONPATH", "PXR_MTLX_STDLIB_SEARCH_PATHS", "PXR_AR_DEFAULT_SEARCH_PATH")
    return (os.environ.get("MATTER_BLENDER") or shutil.which("blender"),
            {k: v for k, v in os.environ.items() if k not in drop})


CHILD_TIMEOUT = 600  # seconds


def _run_child(argv, root: Path, env):
    """subprocess.run, output captured. A child still running after CHILD_TIMEOUT is killed and
    comes back with returncode None and what it printed so far: its lane reports a FAIL and the
    gate goes on (until 2026-11-15 the timeout was an exception that ended the whole gate)."""
    import subprocess
    try:
        return subprocess.run(argv, cwd=root, env=env, capture_output=True, text=True, timeout=CHILD_TIMEOUT)
    except subprocess.TimeoutExpired as e:  # its output arrives as bytes, even with text=True
        text = lambda b: b.decode(errors="replace") if isinstance(b, bytes) else (b or "")
        return subprocess.CompletedProcess(argv, None, text(e.stdout), text(e.stderr))


def _print_tail(proc, n: int = 8) -> None:
    for line in (proc.stdout + proc.stderr).strip().splitlines()[-n:]:
        print(f"      {line}")


def _tool_test_runner(script: Path, scratch: Path):
    """How to run one tool test script: (argv, env) or (None, the reason it cannot run here).
    Chosen by what the script imports, never by a list of names, so a new test joins by itself:
    ``bpy`` -> inside Blender (as check_exporter.sh runs its selection test); ``pxr`` -> the
    USD-tools Python check_exporter.sh uses; anything else -> this Python."""
    import os
    import re
    text = script.read_text(encoding="utf-8")
    if re.search(r"^\s*import bpy\b", text, re.M):
        blender, env = _blender()
        if not blender:
            return None, NO_BLENDER
        # --python-exit-code: without it a test that raises leaves Blender exiting 0, a PASS
        return [blender, "--background", "--factory-startup", "--python-exit-code", "1",
                "--python", str(script), "--", str(scratch)], env
    if re.search(r"^\s*from pxr import\b", text, re.M):
        envp = Path(os.environ.get("USD_TOOLS_ENV", Path.home() / ".conda" / "envs" / "imrsv-usd-tools"))
        inst = Path(os.environ.get("USD_TOOLS_ROOT", Path.home() / "usd-tools")) / "inst" / "usd-26.03"
        py = envp / "bin" / "python"
        if not (py.is_file() and (inst / "lib" / "python").is_dir()):
            return None, f"needs the USD-tools Python ({py} with {inst / 'lib' / 'python'})"
        return [str(py), str(script)], dict(os.environ, PYTHONPATH=str(inst / "lib" / "python"))
    return [sys.executable, str(script)], None


def run_tool_tests(root: Path):
    """Phase20 20.1 (Q-P20-1, taken on the lead's go-ahead 2026-10-16): every tool's own test
    script, `test_*.py` under tools/ and blender/, each run as its docstring says (exit 0 = PASS).
    Until then the gate ran none of them, and a broken test_hdri.py stayed green (F-LBL-13).
    FAIL if any ran and failed (a Blender test that raises, or a test past CHILD_TIMEOUT, is a
    FAIL since 2026-11-15); SKIP (naming each) if none failed but one could not run here."""
    import tempfile
    print("== tool tests (Phase20) ==")
    scripts = sorted(p for top in ("tools", "blender") for p in (root / top).rglob("test_*.py")
                     if "__pycache__" not in p.parts)
    if not scripts:
        print("  [SKIP] no test_*.py under tools/ or blender/")
        return SKIP
    failed, unrun = [], []
    for script in scripts:
        rel = script.relative_to(root)
        with tempfile.TemporaryDirectory(prefix="tool_test_") as scratch:
            argv, env = _tool_test_runner(script, Path(scratch))
            if argv is None:
                print(f"  [SKIP] {rel}: {env}")
                unrun.append(str(rel))
                continue
            proc = _run_child(argv, root, env)
        if proc.returncode == 0:
            print(f"  [PASS] {rel}")
        else:
            failed.append(str(rel))
            why = f"still running after {CHILD_TIMEOUT} s" if proc.returncode is None else f"exit {proc.returncode}"
            print(f"  [FAIL] {rel} ({why}); its last lines:")
            _print_tail(proc)
    if failed:
        return False
    if unrun:
        print(f"  not run here: {', '.join(unrun)}")
        return SKIP
    return True


def run_asset_library_current(root: Path):
    """The COMMITTED blender/asset_library/MatterLibrary.blend is current (backlog Open 17(b),
    2026-11-15): verify_asset_library.py in Blender against it, exit 0 = PASS; SKIPs without
    Blender. Fix a FAIL by rebuilding with check_asset_library.sh and copying its .blend and
    cats file in."""
    lib = root / "blender" / "asset_library" / "MatterLibrary.blend"
    if not lib.is_file():
        print("== asset library current == (skip: no committed blender/asset_library/MatterLibrary.blend)")
        return SKIP
    blender, env = _blender()
    if not blender:
        print(f"== asset library current == (skip: {NO_BLENDER})")
        return SKIP
    print("== asset library current ==")
    # --python-exit-code: without it a script that raises leaves Blender exiting 0
    proc = _run_child([blender, "--background", "--factory-startup", "--python-exit-code", "1", str(lib),
                       "--python", str(root / "tools" / "conformance" / "verify_asset_library.py")], root, env)
    shown = [ln.strip() for ln in proc.stdout.splitlines()
             if ln.strip().startswith(("[FAIL]", "Blender:", "WARN:", "=> asset-library"))]
    for ln in shown:
        print(f"  {ln}")
    if proc.returncode is None or (proc.returncode != 0 and not any(ln.startswith("[FAIL]") for ln in shown)):
        why = f"was still running after {CHILD_TIMEOUT} s" if proc.returncode is None else f"exited {proc.returncode}"
        print(f"  [FAIL] the verifier {why} without a verdict; its last lines:")
        _print_tail(proc)
    elif proc.returncode != 0:
        print("  fix: tools/conformance/check_asset_library.sh <scratch>, then copy its .blend and cats file in")
    return proc.returncode == 0


# Run order. Each lane takes the repo root and returns True (PASS), False (FAIL) or SKIP;
# --only/--skip select by these names.
LANES = [
    ("grammar", lambda root: run_grammar_fixtures()),
    ("materials", run_materials),
    ("manifest", run_manifest),
    ("determinism", run_determinism),
    ("recipe", run_recipe),
    ("catalog_freshness", run_catalog_freshness),
    ("catalog_validation", run_catalog_validation),
    ("provenance_gate", run_provenance_gate),
    ("no_projection_guard", run_no_projection_guard),
    ("asset_library_current", run_asset_library_current),
    ("compression_negative", run_compression_negative),
    ("compression", run_compression),
    ("staging", run_staging),
    ("approval_gate", run_approval_gate),
    ("freeze_lock", run_freeze_lock),
    ("approval_binds_freeze", run_approval_binds_freeze),
    ("release_verify", run_release_verify),
    ("activation", run_activation),
    ("tool_tests", run_tool_tests),
]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Run the full Phase-53 validator gate set.")
    ap.add_argument("--repo-root", default=str(HERE.parent.parent))
    ap.add_argument("--strict", action="store_true",
                    help="treat a SKIPPED lane as a failure: every lane must run (the full check before merging)")
    lane_list = lambda s: [n.strip() for n in s.split(",") if n.strip()]  # noqa: E731
    ap.add_argument("--only", type=lane_list, default=[], metavar="LANE[,LANE…]",
                    help="run only these lanes (a partial run: it never reports ALL PASS)")
    ap.add_argument("--skip", type=lane_list, default=[], metavar="LANE[,LANE…]",
                    help="run every lane but these")
    ap.add_argument("--list", action="store_true", help="print the lane names in run order and exit")
    ap.add_argument("--fresh", action="store_true",
                    help="the compression lane trusts no earlier proof: every texture encoded twice "
                         "anew (about an hour), as before a release")
    args = ap.parse_args(argv)
    root = Path(args.repo_root)

    names = [name for name, _ in LANES]
    if args.list:
        print("\n".join(names))
        return 0
    only, skip = args.only, args.skip
    unknown = [n for n in only + skip if n not in names]
    if unknown:
        ap.error(f"unknown lane(s): {', '.join(unknown)} (--list prints them)")
    if args.strict and (only or skip):
        ap.error("--strict is the full check before merging: it cannot be combined with --only or --skip")
    selected = [n for n in names if (not only or n in only) and n not in skip]
    if not selected:
        ap.error("--only/--skip leave no lane to run")
    not_run = [n for n in names if n not in selected]

    # A SIGTERM (a stopped background run) would otherwise kill the process without running any
    # lane's `finally`, leaving its temp folders behind (~1.5 GB from the compression lane,
    # 2026-11-13). As SystemExit it unwinds through them; a running encoder child is killed by
    # subprocess.run on the way out.
    signal.signal(signal.SIGTERM, lambda signum, frame: sys.exit(128 + signum))

    lanes = dict(LANES, compression=lambda root: run_compression(root, fresh=args.fresh))
    results = {name: lanes[name](root) for name in selected}
    print("\n=== SUMMARY ===")
    for k, v in results.items():
        print(f"  {k}: {'SKIP' if v == SKIP else 'PASS' if v else 'FAIL'}")
    for k in not_run:
        print(f"  {k}: NOT RUN (deselected)")
    passed = [k for k, v in results.items() if v is True]
    skipped = [k for k, v in results.items() if v == SKIP]
    failed = [k for k, v in results.items() if v is False]
    print(f"{len(results)} of {len(names)} lanes run: {len(passed)} PASS, {len(skipped)} SKIP, {len(failed)} FAIL"
          + (f", {len(not_run)} NOT RUN" if not_run else "")
          + (" (--strict: a SKIP fails the run)" if args.strict else ""))
    ok = not failed and not (args.strict and skipped)
    if failed:
        print("OVERALL: FAIL —", ", ".join(failed))
    elif skipped and args.strict:
        print("OVERALL: FAIL (strict) — skipped:", ", ".join(skipped))
    elif skipped or not_run:
        print("OVERALL: PASS, PARTIAL — not checked:", ", ".join(skipped + not_run))
    else:
        print("OVERALL: ALL PASS — every lane ran")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
