"""The small orchestration boundary between ingestion, normalization and tagging."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import httpx

from src import __version__
from src.ingestor import ingest
from src.normalizer import normalize
from src.schema import FOARecord
from src.tagger import DEFAULT_TAXONOMY, SECTION_WEIGHTS, THRESHOLD, load_taxonomy, tag_sections
from src.tls import TLSMode


def run_pipeline(url: str, *, input_file: Path | None = None, taxonomy_path: Path = DEFAULT_TAXONOMY,
                 client: httpx.Client | None = None, timeout: float = 25.0,
                 tls_trust: TLSMode = "system", ca_bundle: Path | None = None) -> tuple[FOARecord, dict[str, Any]]:
    """Return a fully validated record and an audit without writing any files."""
    raw = ingest(url, client=client, input_file=input_file, timeout=timeout,
                 tls_trust=tls_trust, ca_bundle=ca_bundle)
    record, sections = normalize(raw)
    taxonomy = load_taxonomy(taxonomy_path)
    tags, decisions = tag_sections(sections, taxonomy)
    data = record.model_dump()
    data.update(tags=[tag.model_dump() for tag in tags], tagging_status="TAGGED" if tags else "ABSTAINED")
    record = FOARecord.model_validate(data)
    audit = {"pipeline_version": __version__, "source_kind": raw.source_kind,
             "source_url": url, "resolved_url": raw.resolved_url,
             "source_content_sha256": hashlib.sha256(raw.raw_content).hexdigest(),
             "taxonomy_sha256": taxonomy.sha256, "threshold": THRESHOLD,
             "section_weights": SECTION_WEIGHTS, "score_type": "uncalibrated deterministic lexical score",
             "score_formula": "max_s(weight_s * (1 - exp(-nonoverlapping_hits_s)))",
             "sections": sections.as_dict(), "decisions": decisions,
             "warnings": list(dict.fromkeys(raw.warnings))}
    return record, audit
