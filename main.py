"""CLI: python main.py --url '<FOA-URL>' --out_dir ./out."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Sequence

import httpx
from pydantic import ValidationError

from src.diagnostics import describe_error
from src.exporter import export_audit, export_record
from src.ingestor import IngestionError
from src.pipeline import run_pipeline
from src.tagger import DEFAULT_TAXONOMY


def build_parser() -> argparse.ArgumentParser:
    """Construct the documented CLI, including optional offline replay/audit flags."""
    parser = argparse.ArgumentParser(description="Normalize and deterministically tag one Grants.gov or NSF FOA.")
    parser.add_argument("--url", required=True, help="HTTPS Grants.gov or NSF opportunity URL")
    parser.add_argument("--out_dir", required=True, type=Path, help="Directory for foa.json and foa.csv")
    parser.add_argument("--input_file", type=Path, help="Offline replay: saved Grants.gov API JSON or NSF/Grants HTML")
    parser.add_argument("--taxonomy", type=Path, default=DEFAULT_TAXONOMY, help="Alternative four-category taxonomy JSON")
    parser.add_argument("--audit", action="store_true", help="Also write audit.json with canonical evidence zones and all scores")
    parser.add_argument("--timeout", type=float, default=25.0, help="Positive HTTP timeout in seconds (default: 25)")
    tls = parser.add_mutually_exclusive_group()
    tls.add_argument("--tls_trust", choices=["system", "httpx"], default="system",
                     help="Verified TLS using Python system roots (default) or HTTPX's default CA configuration")
    tls.add_argument("--ca_bundle", type=Path, help="Verified TLS using this trusted PEM CA bundle")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Return 0 for a valid export (including abstention), 1 for operational failure."""
    parser = build_parser()
    args = parser.parse_args(argv)
    if not 0 < args.timeout <= 300:
        parser.error("--timeout must be greater than 0 and at most 300")
    try:
        record, audit = run_pipeline(args.url, input_file=args.input_file,
                                     taxonomy_path=args.taxonomy, timeout=args.timeout,
                                     tls_trust=args.tls_trust, ca_bundle=args.ca_bundle)
        json_path, csv_path = export_record(record, args.out_dir)
        if args.audit:
            export_audit(audit, args.out_dir)
    except (httpx.HTTPError, ValidationError, ValueError, OSError, json.JSONDecodeError) as error:
        # IngestionError already contains both API and HTML failure details.
        detail = str(error) if isinstance(error, IngestionError) else describe_error(error)
        print(f"error: {detail}", file=sys.stderr)
        return 1
    for warning in audit["warnings"]:
        print(f"warning: {warning}", file=sys.stderr)
    print(f"{record.foa_id}: {record.tagging_status} ({len(record.tags)} tags)")
    print(f"Wrote {json_path} and {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
