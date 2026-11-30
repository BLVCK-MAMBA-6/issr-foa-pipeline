r"""Restore the original benchmark bytes after Git/Windows newline conversion.

Run from your existing issr-foa-pipeline folder:
    .\.venv\Scripts\python.exe tools/repair_eval_snapshots.py

Only LF/CRLF and a leading UTF-8 BOM are considered. A proposed repair must
match the original SHA-256 exactly. Labels, expected hashes and evaluator
logic are never rewritten. All files are checked before any file is changed.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from typing import Sequence

# Initial label-manifest fingerprint, recorded before benchmark scoring.
EXPECTED_GOLD_SHA256 = "489313ea81830558f39d9857a3ea686a588ac37117ea23825fa7e6a313d95592"


def digest(data: bytes) -> str:
    """Fingerprint exact bytes, without parsing or reserializing JSON."""
    return hashlib.sha256(data).hexdigest()


def original_bytes(path: Path, expected: str) -> tuple[bytes, bytes]:
    """Accept intact bytes or restore formatting only when the old hash matches."""
    before = path.read_bytes()
    if digest(before) == expected:
        return before, before
    candidate = before.removeprefix(b"\xef\xbb\xbf").replace(b"\r\n", b"\n")
    if digest(candidate) != expected:
        raise ValueError(
            f"{path.name}: changes extend beyond supported line-ending/BOM conversion. "
            "Stopped without changing any files. Do not change the expected hashes."
        )
    return before, candidate


def repair(project_dir: Path, *, check_only: bool = False) -> dict[str, int]:
    """Preflight the frozen manifest and every snapshot, then restore approved bytes."""
    base = (project_dir.resolve() / "eval").resolve()
    gold_path = base / "gold_foas.json"
    before, canonical = original_bytes(gold_path, EXPECTED_GOLD_SHA256)
    manifest = json.loads(canonical.decode("utf-8"))
    cases = manifest["cases"]
    if manifest["case_count"] != 15 or len(cases) != 15:
        raise ValueError("Unexpected benchmark case count; no files changed.")
    plan: list[tuple[Path, bytes, bytes]] = [(gold_path, before, canonical)]
    seen: set[Path] = {gold_path}
    for case in cases:
        relative = Path(case["snapshot"])
        path = (base / relative).resolve()
        if (relative.is_absolute() or not relative.parts or relative.parts[0] != "snapshots"
                or not path.is_relative_to(base / "snapshots") or path in seen):
            raise ValueError("Unexpected/unsafe snapshot path; no files changed.")
        seen.add(path)
        expected = case["snapshot_sha256"]
        if re.fullmatch(r"[0-9a-f]{64}", expected) is None:
            raise ValueError("Invalid frozen fingerprint; no files changed.")
        before, canonical = original_bytes(path, expected)
        plan.append((path, before, canonical))

    changed = [(p, old, new) for p, old, new in plan if old != new]
    # Check the entire preflight remains current before starting any writes.
    if any(path.read_bytes() != before for path, before, _ in plan):
        raise ValueError("A file changed during preflight; no files changed.")
    if not check_only:
        for path, _, canonical in changed:
            temporary: str | None = None
            try:
                with tempfile.NamedTemporaryFile(dir=path.parent, prefix="snapshot-repair-", delete=False) as handle:
                    temporary = handle.name
                    handle.write(canonical)
                os.chmod(temporary, stat.S_IMODE(path.stat().st_mode))
                os.replace(temporary, path)
                temporary = None
            finally:
                if temporary is not None:
                    Path(temporary).unlink(missing_ok=True)
        if any(path.read_bytes() != canonical for path, _, canonical in plan):
            raise OSError("Post-write verification failed; rerun the repair before evaluation.")
    return {"verified_files": len(plan), "restored_files": 0 if check_only else len(changed),
            "repairable_files": len(changed)}


def main(argv: Sequence[str] | None = None) -> int:
    """Exit 0 only after all original fingerprints have been verified."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project_dir", type=Path, default=Path.cwd())
    parser.add_argument("--check", action="store_true", help="Validate repair candidates without writing")
    args = parser.parse_args(argv)
    try:
        result = repair(args.project_dir, check_only=args.check)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"repair error: {error}", file=sys.stderr)
        return 1
    if args.check:
        print(f"Verified {result['verified_files']} original fingerprints; {result['repairable_files']} files need newline/BOM restoration.")
    else:
        print(f"Verified {result['verified_files']} frozen files; restored {result['restored_files']} files to their original bytes.")
        print("Source hashes and gold labels are unchanged. You can rerun evaluation and pytest.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
