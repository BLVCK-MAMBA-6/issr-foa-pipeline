"""Run: python eval/evaluate.py --out_dir eval/results. No network or new packages."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path
from typing import Any, Literal, Sequence

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from bs4 import BeautifulSoup
from pydantic import BaseModel, ConfigDict, Field, model_validator

from src import __version__
from src.pipeline import run_pipeline
from src.schema import TextSections
from src.tagger import DEFAULT_TAXONOMY, Taxonomy, load_taxonomy, tag_sections


class Annotation(BaseModel):
    """A proposed concept decision backed by a verbatim source passage."""

    model_config = ConfigDict(extra="forbid", strict=True)
    tag_id: str = Field(min_length=1)
    evidence_span: str = Field(min_length=1)
    rationale: str = Field(min_length=1)


class GoldCase(BaseModel):
    """One frozen source and a complete, explicitly attributed label set."""

    model_config = ConfigDict(extra="forbid", strict=True)
    case_id: str = Field(pattern=r"^[a-z0-9_]+$")
    source_url: str
    snapshot: str
    snapshot_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    expected_foa_id: str
    split: Literal["previously_seen", "newly_selected"]
    review_state: Literal["assistant_provisional", "human_reviewed"]
    reviewer: str = Field(min_length=1)
    expected_tags: list[Annotation]
    boilerplate_negatives: list[Annotation]
    scope_notes: str = Field(min_length=1)

    @model_validator(mode="after")
    def distinct_decisions(self) -> GoldCase:
        """Do not score duplicate or contradictory gold decisions."""
        positive = [a.tag_id for a in self.expected_tags]
        negative = [a.tag_id for a in self.boilerplate_negatives]
        if len(set(positive)) != len(positive) or len(set(negative)) != len(negative):
            raise ValueError("duplicate annotation tag ID")
        if set(positive) & set(negative):
            raise ValueError("a gold tag cannot also be a boilerplate negative")
        return self


class GoldSet(BaseModel):
    """Versioned manifest; hashes prevent evaluating changed inputs silently."""

    model_config = ConfigDict(extra="forbid", strict=True)
    format_version: Literal[1]
    annotation_policy: str
    taxonomy_sha256: str = Field(pattern=r"^[a-f0-9]{64}$")
    case_count: int = Field(ge=1)
    cases: list[GoldCase] = Field(min_length=1)

    @model_validator(mode="after")
    def correct_count(self) -> GoldSet:
        """Require the complete, uniquely identified declared corpus."""
        if self.case_count != len(self.cases):
            raise ValueError("case_count differs from manifest length")
        if len({c.case_id for c in self.cases}) != len(self.cases):
            raise ValueError("duplicate case_id")
        if len({c.source_url for c in self.cases}) != len(self.cases):
            raise ValueError("duplicate source URL")
        return self


def sha256(content: bytes) -> str:
    """Fingerprint exact frozen bytes."""
    return hashlib.sha256(content).hexdigest()


def _squash(text: str) -> str:
    """Ignore only whitespace variation when checking quoted source evidence."""
    return re.sub(r"\s+", " ", text).strip()


def _source_text(path: Path) -> str:
    """Extract source strings for annotation checks without running the tagger."""
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() != ".json":
        return _squash(BeautifulSoup(text, "lxml").get_text(" ", strip=True))
    payload = json.loads(text)

    def strings(value: Any) -> list[str]:
        if isinstance(value, str):
            return [BeautifulSoup(value, "lxml").get_text(" ", strip=True) if "<" in value else value]
        if isinstance(value, list):
            return [s for v in value for s in strings(v)]
        if isinstance(value, dict):
            return [s for v in value.values() for s in strings(v)]
        return []

    return _squash(" ".join(strings(payload)))


def validate_inputs(gold_path: Path, taxonomy: Taxonomy, require_human: bool = False) -> tuple[GoldSet, list[Path]]:
    """Validate all inputs before any prediction; missing/corrupt data is fatal."""
    manifest = GoldSet.model_validate_json(gold_path.read_text(encoding="utf-8"))
    if manifest.taxonomy_sha256 != taxonomy.sha256:
        raise ValueError("Taxonomy fingerprint differs from this benchmark; create a reviewed new benchmark version.")
    known = {c.id for _, c in taxonomy.concepts}
    base = gold_path.resolve().parent
    paths: list[Path] = []
    identities: set[str] = set()
    for case in manifest.cases:
        if require_human and case.review_state != "human_reviewed":
            raise ValueError(f"{case.case_id}: independent human label review is still pending")
        if case.expected_foa_id in identities:
            raise ValueError("duplicate opportunity identity would double-count a notice")
        identities.add(case.expected_foa_id)
        path = (base / case.snapshot).resolve()
        if not path.is_relative_to(base) or not path.is_file():
            raise ValueError(f"{case.case_id}: missing/unsafe snapshot path")
        if sha256(path.read_bytes()) != case.snapshot_sha256:
            raise ValueError(f"{case.case_id}: snapshot SHA-256 mismatch")
        source_text = _source_text(path)
        for annotation in case.expected_tags + case.boilerplate_negatives:
            if annotation.tag_id not in known:
                raise ValueError(f"{case.case_id}: unknown gold tag {annotation.tag_id}")
            if _squash(annotation.evidence_span) not in source_text:
                raise ValueError(f"{case.case_id}: annotation evidence is absent from the source")
        paths.append(path)
    return manifest, paths


def prf(tp: int, fp: int, fn: int) -> dict[str, Any]:
    """Compute multilabel counts and metrics, using zero_division=0."""
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * tp / (2 * tp + fp + fn) if 2 * tp + fp + fn else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "support": tp + fn,
            "precision": precision, "recall": recall, "f1": f1}


def summarize(rows: list[dict[str, Any]], labels: dict[str, str]) -> dict[str, Any]:
    """Score all declared cases, retaining parse failures in the denominators.

    Primary Macro-F1 averages all taxonomy labels, with zero for unsupported
    labels. A supported-label macro is also reported with its support count.
    Abstention accuracy is specificity on gold-empty notices, not tag accuracy.
    """
    per_label: dict[str, Any] = {}
    for label in sorted(labels):
        tp = sum(label in r["gold"] and label in r["predicted"] for r in rows)
        fp = sum(label not in r["gold"] and label in r["predicted"] for r in rows)
        fn = sum(label in r["gold"] and label not in r["predicted"] for r in rows)
        per_label[label] = {"category": labels[label], **prf(tp, fp, fn)}
    micro = prf(sum(v["tp"] for v in per_label.values()), sum(v["fp"] for v in per_label.values()), sum(v["fn"] for v in per_label.values()))
    supported = [v for v in per_label.values() if v["support"]]
    negative_cases = [r for r in rows if not r["gold"]]
    correct_abstentions = sum(not r["error"] and not r["predicted"] for r in negative_cases)
    bp_denominator = sum(len(r["boilerplate_negative_ids"]) for r in rows)
    bp_fp = sum(len(set(r["predicted"]) & set(r["boilerplate_negative_ids"])) for r in rows)
    categories = {}
    for category in sorted(set(labels.values())):
        values = [v for v in per_label.values() if v["category"] == category]
        categories[category] = prf(sum(v["tp"] for v in values), sum(v["fp"] for v in values), sum(v["fn"] for v in values))
    return {"case_count": len(rows), "ingestion_failures": sum(bool(r["error"]) for r in rows),
            "micro": micro, "macro_f1_all_labels": sum(v["f1"] for v in per_label.values()) / len(labels),
            "macro_f1_supported_labels": sum(v["f1"] for v in supported) / len(supported) if supported else None,
            "supported_label_count": len(supported), "taxonomy_label_count": len(labels),
            "exact_match_accuracy": sum(not r["error"] and set(r["gold"]) == set(r["predicted"]) for r in rows) / len(rows) if rows else None,
            "abstention_accuracy": correct_abstentions / len(negative_cases) if negative_cases else None,
            "correct_abstentions": correct_abstentions, "gold_empty_cases": len(negative_cases),
            "false_abstentions": sum(not r["error"] and bool(r["gold"]) and not r["predicted"] for r in rows),
            "boilerplate_false_positive_rate": bp_fp / bp_denominator if bp_denominator else None,
            "boilerplate_false_positives": bp_fp, "boilerplate_negative_pairs": bp_denominator,
            "per_label": per_label, "per_category": categories}


def boilerplate_controls(taxonomy: Taxonomy) -> dict[str, Any]:
    """Separate synthetic stress test; never mixed into real-notice F1.

    Repeat one concept phrase 100 times in an administrative zone. Also run
    a context-free control that treats that administrative zone as synopsis.
    This demonstrates the cap, not empirical performance on actual notices.
    """
    weighted_fp = flat_fp = 0
    for _, concept in taxonomy.concepts:
        administrative = "Submission requirements: " + (concept.primary_phrases[0] + ". ") * 100
        weighted, _ = tag_sections(TextSections(title="General funding notice", synopsis="Support for investigations.", boilerplate=administrative), taxonomy)
        flat, _ = tag_sections(TextSections(title="General funding notice", synopsis="Support for investigations. " + administrative), taxonomy)
        weighted_fp += any(tag.tag_id == concept.id for tag in weighted)
        flat_fp += any(tag.tag_id == concept.id for tag in flat)
    count = len(taxonomy.concepts)
    return {"kind": "synthetic_administrative_phrase_stress_test", "pairs": count,
            "section_weighted_false_positives": weighted_fp, "section_weighted_fpr": weighted_fp / count,
            "flattened_control_false_positives": flat_fp, "flattened_control_fpr": flat_fp / count}


def evaluate(gold_path: Path, taxonomy_path: Path = DEFAULT_TAXONOMY, require_human: bool = False) -> dict[str, Any]:
    """Re-run the entire ingestion/normalization/tagging pipeline from snapshots."""
    taxonomy = load_taxonomy(taxonomy_path)
    manifest, paths = validate_inputs(gold_path, taxonomy, require_human)
    rows: list[dict[str, Any]] = []
    for case, path in zip(manifest.cases, paths, strict=True):
        row: dict[str, Any] = {"case_id": case.case_id, "source_url": case.source_url,
            "foa_id": case.expected_foa_id, "split": case.split, "review_state": case.review_state,
            "gold": sorted(a.tag_id for a in case.expected_tags), "predicted": [],
            "boilerplate_negative_ids": sorted(a.tag_id for a in case.boilerplate_negatives),
            "error": None, "tags": [], "warnings": []}
        try:
            record, audit = run_pipeline(case.source_url, input_file=path, taxonomy_path=taxonomy_path)
            if record.foa_id != case.expected_foa_id:
                raise ValueError("Parsed opportunity ID differs from the frozen gold identity")
            row.update(predicted=sorted(tag.tag_id for tag in record.tags),
                       title=record.title, tags=[tag.model_dump() for tag in record.tags], warnings=audit["warnings"])
        except (ValueError, OSError, TypeError, KeyError) as error:
            row["error"] = f"{type(error).__name__}: {error}"
        row["false_positives"] = sorted(set(row["predicted"]) - set(row["gold"]))
        row["false_negatives"] = sorted(set(row["gold"]) - set(row["predicted"]))
        rows.append(row)
    labels = {concept.id: category for category, concept in taxonomy.concepts}
    source = {p.relative_to(ROOT).as_posix(): p.read_text(encoding="utf-8") for p in sorted((ROOT / "src").glob("*.py"))}
    pending = sum(c.review_state != "human_reviewed" for c in manifest.cases)
    return {"format_version": 1, "annotation_status": "ASSISTANT_LABELS_PENDING_HUMAN_REVIEW" if pending else "HUMAN_REVIEWED_LABELS",
            "pending_review_cases": pending, "pipeline_version": __version__,
            "pipeline_code_sha256": sha256(json.dumps(source, sort_keys=True).encode()),
            "taxonomy_sha256": taxonomy.sha256, "gold_sha256": sha256(gold_path.read_bytes()),
            "metric_policy": "zero_division=0; primary macro over every taxonomy label; unsupported-label F1=0; failures retained; no bootstrap confidence intervals",
            "overall": summarize(rows, labels),
            "by_split": {split: summarize([r for r in rows if r["split"] == split], labels) for split in sorted({r["split"] for r in rows})},
            "synthetic_boilerplate_controls": boilerplate_controls(taxonomy), "cases": rows}


def markdown_report(report: dict[str, Any]) -> str:
    """Make a reproducible, candid table suitable for the repository README."""
    metrics = report["overall"]

    def number(value: Any) -> str:
        return "N/A" if value is None else f"{value:.4f}"

    table = ["# Frozen-notice mini-benchmark", "", f"Annotation status: **{report['annotation_status']}**.", "",
             "These are provisional assistant annotations until independently reviewed. This small purposive sample is not a comparison with Pratik Pawar's evaluation set.", "",
             "| Metric | Value |", "| --- | ---: |",
             f"| Real notices | {metrics['case_count']} |",
             f"| Micro precision | {number(metrics['micro']['precision'])} |",
             f"| Micro recall | {number(metrics['micro']['recall'])} |",
             f"| Micro F1 | {number(metrics['micro']['f1'])} |",
             f"| Macro-F1, all {metrics['taxonomy_label_count']} labels; absent labels score zero | {number(metrics['macro_f1_all_labels'])} |",
             f"| Macro-F1, {metrics['supported_label_count']} supported labels only | {number(metrics['macro_f1_supported_labels'])} |",
             f"| Exact tag-set accuracy | {number(metrics['exact_match_accuracy'])} |",
             f"| Abstention accuracy on {metrics['gold_empty_cases']} gold-empty notices | {number(metrics['abstention_accuracy'])} |",
             f"| Real annotated boilerplate-negative FPR ({metrics['boilerplate_negative_pairs']} pairs) | {number(metrics['boilerplate_false_positive_rate'])} |",
             f"| Ingestion failures | {metrics['ingestion_failures']} |", "",
             "A zero-denominator abstention or boilerplate rate is N/A, not zero. Unsupported concepts are listed in metrics.json. A tag can be wrong even when its quoted evidence is genuine.", "",
             "## Errors for review", "", "| Case | Extra predicted tags | Missed gold tags | Parse error |", "| --- | --- | --- | --- |"]
    for row in report["cases"]:
        if row["false_positives"] or row["false_negatives"] or row["error"]:
            table.append(f"| {row['case_id']} | {'; '.join(row['false_positives']) or '—'} | {'; '.join(row['false_negatives']) or '—'} | {(row['error'] or '—').replace('|', '/')} |")
    control = report["synthetic_boilerplate_controls"]
    table += ["", "## Separate synthetic administrative-phrase control", "",
              f"Section-weighted tagger: {control['section_weighted_false_positives']}/{control['pairs']} false tags. Flattened-context control: {control['flattened_control_false_positives']}/{control['pairs']} false tags.", "",
              "These constructed controls demonstrate the section cap; they are not real-FOA accuracy measurements and are not included in the table's F1 scores.", "",
              f"Gold SHA-256: `{report['gold_sha256']}`", "", f"Taxonomy SHA-256: `{report['taxonomy_sha256']}`", ""]
    return "\n".join(table)


def write_report(report: dict[str, Any], out_dir: Path) -> None:
    """Write byte-stable metrics, annotation errors and Markdown without a clock."""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "metrics.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    (out_dir / "REPORT.md").write_text(markdown_report(report), encoding="utf-8", newline="\n")
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=["case_id", "source_url", "gold", "predicted", "false_positives", "false_negatives", "error"], lineterminator="\n")
    writer.writeheader()
    for row in report["cases"]:
        writer.writerow({key: "; ".join(row[key]) if isinstance(row[key], list) else row[key] for key in writer.fieldnames})
    (out_dir / "errors.csv").write_text(buffer.getvalue(), encoding="utf-8", newline="\n")


def main(argv: Sequence[str] | None = None) -> int:
    """Exit 0 after scoring, 1 on input/parse failures; low F1 is not a crash."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--gold", type=Path, default=Path(__file__).with_name("gold_foas.json"))
    parser.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY)
    parser.add_argument("--out_dir", type=Path, default=Path(__file__).with_name("results"))
    parser.add_argument("--require_human_review", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.gold, args.taxonomy, args.require_human_review)
        write_report(report, args.out_dir)
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(f"evaluation error: {error}", file=sys.stderr)
        return 1
    print(markdown_report(report))
    print(f"Wrote {args.out_dir / 'metrics.json'}, {args.out_dir / 'errors.csv'} and {args.out_dir / 'REPORT.md'}")
    return 1 if report["overall"]["ingestion_failures"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
