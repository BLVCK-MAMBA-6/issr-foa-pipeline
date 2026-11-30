"""Strict output validation, repeatable exports, CLI execution and clean failures."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic import ValidationError

from main import main
from src.exporter import export_record
from src.pipeline import run_pipeline
from src.schema import FOARecord

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"
URL = "https://www.grants.gov/search-results-detail/355678"


def test_pipeline_provenance_and_csv_roundtrip(tmp_path: Path) -> None:
    """Every emitted evidence span must exist in the persisted canonical zone."""
    record, audit = run_pipeline(URL, input_file=FIXTURES / "grants_api.json")
    ids = {tag.tag_id for tag in record.tags}
    assert record.tagging_status == "TAGGED"
    assert "domain.ai" in ids
    assert "domain.cybersecurity" not in ids
    assert "theme.open_science" not in ids
    assert all(tag.evidence_span in audit["sections"][tag.matched_section] for tag in record.tags)
    json_path, csv_path = export_record(record, tmp_path)
    assert FOARecord.model_validate_json(json_path.read_text()) == record
    with csv_path.open(newline="", encoding="utf-8") as handle:
        row = next(csv.DictReader(handle))
    assert row["tag_ids"].split("; ") == [tag.tag_id for tag in record.tags]
    assert row["tag_confidences"].split("; ") == [f"{tag.confidence:.6f}" for tag in record.tags]


def test_replay_produces_byte_identical_outputs(tmp_path: Path) -> None:
    """No timestamps/random IDs/order drift may enter an identical-input export."""
    for directory in [tmp_path / "first", tmp_path / "second"]:
        assert main(["--url", URL, "--out_dir", str(directory), "--input_file", str(FIXTURES / "grants_api.json"), "--audit"]) == 0
    for filename in ["foa.json", "foa.csv", "audit.json"]:
        assert (tmp_path / "first" / filename).read_bytes() == (tmp_path / "second" / filename).read_bytes()


def test_cli_as_a_real_subprocess(tmp_path: Path) -> None:
    """Exercise argparse/import paths exactly as a user runs main.py."""
    result = subprocess.run([sys.executable, "main.py", "--url", URL, "--out_dir", str(tmp_path),
                             "--input_file", "tests/fixtures/grants_api.json"], cwd=ROOT, text=True, capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    assert "TAGGED" in result.stdout
    assert sorted(path.name for path in tmp_path.iterdir()) == ["foa.csv", "foa.json"]


def test_cli_failure_does_not_export_a_partial_record(tmp_path: Path) -> None:
    """A malformed source must fail before producing new output files."""
    assert main(["--url", "https://example.com/", "--out_dir", str(tmp_path)]) == 1
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize("update", [
    {"open_date": "2026-2-1"}, {"open_date": "2026-02-30"},
    {"award_floor": "50000"}, {"award_floor": -1.0}, {"award_ceiling": float("inf")},
    {"award_floor": 10.0, "award_ceiling": 5.0},
    {"unknown_field": "not allowed"}, {"tags": [], "tagging_status": "TAGGED"},
    {"open_date": "2026-12-01", "close_date": "2026-01-01"},
])
def test_strict_schema_rejects_invalid_or_contradictory_values(update: dict) -> None:
    """Schema strictness must be effective, not merely a README claim."""
    base = {"foa_id": "TEST", "title": "Example", "agency": "NSF", "description": "Research.", "source_url": URL}
    with pytest.raises(ValidationError):
        FOARecord.model_validate(base | update)


def test_abstention_is_a_valid_export(tmp_path: Path) -> None:
    """A successful ingest with no confident concepts is not an operational error."""
    record = FOARecord(foa_id="TEST", title="Unthemed research", agency="NSF", description="Migration.", source_url=URL)
    json_path, _ = export_record(record, tmp_path)
    assert json.loads(json_path.read_text())["tags"] == []
    assert record.tagging_status == "ABSTAINED"


@pytest.mark.parametrize(("section", "evidence", "score"), [
    ("title", "imaginary evidence", 0.6), ("synopsis", "Research.", 0.9),
    ("boilerplate", "Research.", 0.45),
])
def test_record_enforces_provenance_and_section_caps(section: str, evidence: str, score: float) -> None:
    """A hand-built JSON record must obey the same invariants as tagger output."""
    with pytest.raises(ValidationError):
        FOARecord(foa_id="TEST", title="Example", agency="NSF", description="Research.",
                  eligibility="Research.", source_url=URL, tagging_status="TAGGED",
                  tags=[{"tag_id": "test", "category": "methods", "label": "Test", "confidence": score,
                         "matched_section": section, "evidence_span": evidence}])
