"""Create a fresh publish folder from an explicit project-file allowlist.

Run from the working project: python tools/prepare_publish.py
The default destination is a new sibling folder named PROJECT-publish.
This performs no Git/GitHub operation and never deletes the working project.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Sequence

ROOT_FILES = ("main.py", "README.md", "VALIDATION.md", "PUBLISHING.md",
              "requirements.txt", "requirements-tested.txt", "pytest.ini", ".gitignore", ".gitattributes")
ROOT_DIRS = ("src", "ontology", "tests", "eval", "examples", "tools", "docs", ".github")
SKIP_DIRS = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", "ci-results", "results-reviewed"}
EXTENSIONS = {".py", ".json", ".csv", ".html", ".md", ".txt", ".ini", ".yml", ".yaml", ".svg"}


def fingerprint(path: Path) -> str:
    """Hash bytes without newline translation."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_frozen_inputs(root: Path) -> None:
    """Reject damaged frozen data before creating a publish copy."""
    manifest = json.loads((root / "eval/gold_foas.json").read_text(encoding="utf-8"))
    if fingerprint(root / "ontology/taxonomy.json") != manifest["taxonomy_sha256"]:
        raise ValueError("Taxonomy hash mismatch; stop and check the working project.")
    if len(manifest["cases"]) != manifest["case_count"]:
        raise ValueError("Incomplete evaluation manifest.")
    for case in manifest["cases"]:
        path = (root / "eval" / case["snapshot"]).resolve()
        if not path.is_relative_to(root / "eval/snapshots") or not path.is_file():
            raise ValueError(f"Missing/unsafe source for {case['case_id']}")
        if fingerprint(path) != case["snapshot_sha256"]:
            raise ValueError(f"{case['case_id']}: frozen snapshot changed; repair it before publishing.")


def prepare(source: Path, destination: Path) -> int:
    """Copy only publishable paths, verify bytes, and refuse an existing target."""
    source, destination = source.resolve(), destination.resolve()
    if destination == source or destination.is_relative_to(source):
        raise ValueError("Use a destination outside the working project.")
    if destination.exists():
        raise ValueError(f"Destination already exists: {destination}. Choose a new --out_dir; nothing was overwritten.")
    if not destination.parent.is_dir():
        raise ValueError("Destination parent directory does not exist.")
    validate_frozen_inputs(source)
    files = [source / name for name in ROOT_FILES]
    for folder in ROOT_DIRS:
        path = source / folder
        if not path.is_dir() or path.is_symlink():
            raise ValueError(f"Required project directory is missing: {folder}")
        for child in path.rglob("*"):
            relative = child.relative_to(source)
            if any(part in SKIP_DIRS for part in relative.parts):
                continue
            if child.is_symlink():
                raise ValueError(f"Unexpected symlink in publish inputs: {relative}")
            if child.is_file() and child.suffix.lower() in EXTENSIONS:
                if child.name.startswith(".env") or child.name.endswith((".key", ".pem")):
                    continue
                files.append(child)
    for path in files:
        if not path.is_file() or path.is_symlink() or not path.resolve().is_relative_to(source):
            raise ValueError(f"Required publish file is missing or is a symlink: {path.name}")
    temporary = Path(tempfile.mkdtemp(prefix=destination.name + "-staging-", dir=destination.parent))
    try:
        for path in sorted(set(files)):
            target = temporary / path.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
            if fingerprint(target) != fingerprint(path):
                raise OSError(f"Copy verification failed for {path.name}")
        validate_frozen_inputs(temporary)
        temporary.rename(destination)
    except BaseException:
        shutil.rmtree(temporary, ignore_errors=True)
        raise
    return len(set(files))


def main(argv: Sequence[str] | None = None) -> int:
    """Prepare source for the user's first GitHub commit; no authentication needed."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project_dir", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--out_dir", type=Path)
    args = parser.parse_args(argv)
    source = args.project_dir.resolve()
    destination = args.out_dir or source.parent / (source.name + "-publish")
    try:
        count = prepare(source, destination)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"publish preparation error: {error}", file=sys.stderr)
        return 1
    print(f"Prepared {count} files in: {destination.resolve()}")
    print("Frozen source hashes verified. The original project, environment and local outputs remain in place.")
    print("Follow PUBLISHING.md in the new folder to commit and push.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
