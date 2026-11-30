"""Stable JSON/CSV exports with all tag fields retained in aligned list columns."""

from __future__ import annotations

import csv
import os
import tempfile
from pathlib import Path
from typing import Any

from src.schema import FOARecord


def _atomic_text(path: Path, content: str) -> None:
    """Replace one UTF-8 file only after a complete write on the same filesystem."""
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary: str | None = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=path.parent,
                                         prefix=".foa-", delete=False) as handle:
            temporary = handle.name
            handle.write(content)
        os.replace(temporary, path)
    finally:
        if temporary and os.path.exists(temporary):
            os.unlink(temporary)


def export_record(record: FOARecord, out_dir: Path) -> tuple[Path, Path]:
    """Write foa.json and a single-row foa.csv in deterministic column/tag order."""
    import io

    data: dict[str, Any] = record.model_dump(exclude={"tags"})
    columns = {"tag_id": "tag_ids", "category": "tag_categories", "label": "tag_labels",
               "confidence": "tag_confidences", "matched_section": "tag_sections", "evidence_span": "tag_evidence"}
    for name, column in columns.items():
        values = [getattr(tag, name) for tag in record.tags]
        data[column] = "; ".join(
            f"{value:.6f}" if name == "confidence" else str(value) for value in values)
    buffer = io.StringIO(newline="")
    writer = csv.DictWriter(buffer, fieldnames=list(data), lineterminator="\n")
    writer.writeheader()
    writer.writerow(data)
    json_path, csv_path = out_dir / "foa.json", out_dir / "foa.csv"
    _atomic_text(json_path, record.model_dump_json(indent=2) + "\n")
    _atomic_text(csv_path, buffer.getvalue())
    return json_path, csv_path


def export_audit(audit: dict[str, Any], out_dir: Path) -> Path:
    """Optionally persist canonical evidence zones and accepted/rejected scores."""
    import json

    path = out_dir / "audit.json"
    _atomic_text(path, json.dumps(audit, indent=2, ensure_ascii=False, allow_nan=False) + "\n")
    return path
