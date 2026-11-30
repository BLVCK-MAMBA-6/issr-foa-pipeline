"""Metric arithmetic, frozen inputs, offline execution and honest review status."""

import copy
import json
import shutil
import subprocess
import sys
from pathlib import Path

import httpx
import pytest

from eval.evaluate import evaluate, summarize, validate_inputs, write_report
from src.tagger import load_taxonomy

ROOT = Path(__file__).resolve().parents[1]
GOLD = ROOT / "eval/gold_foas.json"


def row(gold: list[str], predicted: list[str], negatives: list[str] | None = None, error: str | None = None) -> dict:
    """Build a small scoring observation independently of the tagger."""
    return {"gold": gold, "predicted": predicted, "boilerplate_negative_ids": negatives or [], "error": error}


def test_multilabel_metrics_against_hand_calculated_counts() -> None:
    """Check precision/recall/macros and negative rates on a known confusion table."""
    result = summarize([row(["a", "b"], ["a", "c"], ["c"]), row(["b"], ["b"]),
                        row([], []), row([], ["c"], ["c"])], {"a": "domains", "b": "domains", "c": "methods"})
    assert (result["micro"]["tp"], result["micro"]["fp"], result["micro"]["fn"]) == (2, 2, 1)
    assert result["micro"]["precision"] == 0.5
    assert result["micro"]["recall"] == pytest.approx(2 / 3)
    assert result["micro"]["f1"] == pytest.approx(4 / 7)
    assert result["macro_f1_all_labels"] == pytest.approx((1 + 2 / 3) / 3)
    assert result["macro_f1_supported_labels"] == pytest.approx((1 + 2 / 3) / 2)
    assert result["exact_match_accuracy"] == 0.5
    assert result["abstention_accuracy"] == 0.5
    assert result["boilerplate_false_positive_rate"] == 1.0


def test_undefined_negative_rates_are_not_reported_as_zero() -> None:
    """No eligible negative examples means N/A, not an apparent perfect score."""
    result = summarize([row(["a"], [])], {"a": "domains"})
    assert result["abstention_accuracy"] is None
    assert result["boilerplate_false_positive_rate"] is None
    assert result["false_abstentions"] == 1


def test_parse_failure_is_not_credited_as_correct_abstention() -> None:
    """A failed empty record and a missed positive record must remain failures."""
    result = summarize([row([], [], error="parse failed"), row(["a"], [], error="parse failed")], {"a": "domains"})
    assert result["ingestion_failures"] == 2
    assert result["abstention_accuracy"] == 0
    assert result["exact_match_accuracy"] == 0
    assert result["micro"]["fn"] == 1


@pytest.fixture
def one_case(tmp_path: Path) -> Path:
    """Copy one real frozen source to exercise input-integrity failure paths."""
    payload = json.loads(GOLD.read_text())
    payload["cases"] = payload["cases"][:1]
    payload["case_count"] = 1
    case = payload["cases"][0]
    target = tmp_path / case["snapshot"]
    target.parent.mkdir(parents=True)
    shutil.copyfile(GOLD.parent / case["snapshot"], target)
    path = tmp_path / "gold.json"
    path.write_text(json.dumps(payload))
    return path


def test_changed_snapshot_is_rejected_before_scoring(one_case: Path) -> None:
    """A silently edited source must not produce a deceptively comparable score."""
    case = json.loads(one_case.read_text())["cases"][0]
    path = one_case.parent / case["snapshot"]
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        validate_inputs(one_case, load_taxonomy())


@pytest.mark.parametrize("change", ["unknown_tag", "missing_evidence", "duplicate_case", "taxonomy"])
def test_invalid_gold_cannot_silently_change_the_evaluation(change: str, one_case: Path) -> None:
    """Check label vocabulary, evidence, case identity and ontology fingerprints."""
    data = json.loads(one_case.read_text())
    case = data["cases"][0]
    if change == "unknown_tag":
        case["expected_tags"] = [{"tag_id": "invented", "evidence_span": case["expected_foa_id"], "rationale": "test"}]
    elif change == "missing_evidence":
        case["expected_tags"] = [{"tag_id": "domain.ai", "evidence_span": "THIS QUOTE DOES NOT EXIST", "rationale": "test"}]
    elif change == "duplicate_case":
        data["cases"].append(copy.deepcopy(case))
        data["case_count"] = 2
    else:
        data["taxonomy_sha256"] = "0" * 64
    one_case.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        validate_inputs(one_case, load_taxonomy())


def test_provisional_labels_do_not_pass_human_review_gate(one_case: Path) -> None:
    """A generated draft must not be presented as independently human reviewed."""
    with pytest.raises(ValueError, match="human label review"):
        validate_inputs(one_case, load_taxonomy(), require_human=True)


def test_full_corpus_evaluation_is_offline_and_byte_repeatable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Evaluate every frozen notice with network-client construction forbidden."""
    def no_network(*args: object, **kwargs: object) -> None:
        pytest.fail("Offline evaluator attempted to construct a network client")
    monkeypatch.setattr(httpx, "Client", no_network)
    first = evaluate(GOLD)
    second = evaluate(GOLD)
    assert first == second
    assert first["overall"]["case_count"] == 15
    assert first["annotation_status"] == "ASSISTANT_LABELS_PENDING_HUMAN_REVIEW"
    assert first["synthetic_boilerplate_controls"]["pairs"] == 20
    assert first["synthetic_boilerplate_controls"]["section_weighted_false_positives"] == 0
    for name, report in [("a", first), ("b", second)]:
        write_report(report, tmp_path / name)
    for filename in ["metrics.json", "REPORT.md", "errors.csv"]:
        assert (tmp_path / "a" / filename).read_bytes() == (tmp_path / "b" / filename).read_bytes()


def test_evaluation_cli_works_outside_project_directory(tmp_path: Path) -> None:
    """The documented script must resolve imports and default data reliably."""
    result = subprocess.run([sys.executable, str(ROOT / "eval/evaluate.py"), "--out_dir", str(tmp_path / "report")],
                            cwd=tmp_path, text=True, capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    assert "ASSISTANT_LABELS_PENDING_HUMAN_REVIEW" in result.stdout
    assert (tmp_path / "report/metrics.json").is_file()
