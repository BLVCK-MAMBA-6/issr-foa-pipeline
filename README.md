# ISSR FOA Pipeline

A deterministic Python CLI that turns a single federal Funding Opportunity
Announcement (FOA) into validated metadata and evidence-backed taxonomy tags.
It supports Grants.gov API records and NSF HTML, then exports JSON and CSV.

An independent educational implementation of the HumanAI ISSR funding-
intelligence screening task. It uses **no LLM, embedding model, API key or
browser automation**. This repository is not an official HumanAI submission.

## Quick start

Python 3.11+ is recommended; validation uses Python 3.12. Clone this repository,
open a terminal in its directory, and run the Windows PowerShell commands:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --url "https://www.grants.gov/search-results-detail/355678" --input_file tests/fixtures/grants_api.json --out_dir ./out-demo --audit
```

The explicitly synthetic fixture produces `TAGGED (9 tags)` without network
access. On Linux/macOS use `.venv/bin/python` instead of the Windows interpreter
path. The six direct dependencies are httpx, beautifulsoup4, lxml, Pydantic v2,
python-dateutil and pytest.

For a live notice:

```powershell
.\.venv\Scripts\python.exe main.py --url "https://www.grants.gov/search-results-detail/363602" --out_dir ./out-live --audit --tls_trust httpx
```

That notice is an archived/closed test example. Its mental-health topic should
qualify; it is not presented as a currently open opportunity. For the archived
NASA opportunity `355678`, the expected result is `ABSTAINED (0 tags)` with this
compact vocabulary. Successful abstention still produces a complete export.

The required entry point also works when dependencies are in the active Python:

```text
python main.py --url "<Grants.gov-or-NSF-URL>" --out_dir ./out
```

## Outputs and options

| Output | Contents |
| --- | --- |
| `foa.json` | Strict Pydantic v2 record with metadata, tags, scores and exact evidence spans. |
| `foa.csv` | One row with aligned semicolon-separated tag columns. |
| `audit.json` | Optional canonical sections, scores for accepted/rejected candidates, warnings and fingerprints. |

`--audit` enables the audit file. `--input_file` replays saved Grants.gov JSON
or NSF/Grants HTML offline. `--taxonomy` selects another validated vocabulary.
`--timeout` controls HTTP timeout. TLS verification stays enabled: choose Python
system roots (default), `--tls_trust httpx`, or an approved PEM `--ca_bundle`.
See [troubleshooting](docs/troubleshooting.md).

## Processing and architecture

The pipeline fetches source data, extracts fields, normalizes dates/currency,
validates the record, scores concept matches by section, and writes exports.

| Module | Responsibility |
| --- | --- |
| `main.py` | Argument parsing, CLI status and export orchestration. |
| `src/ingestor.py` | Grants.gov ID resolution/API calls and explicit HTML extraction. |
| `src/normalizer.py` | ISO dates, award bounds and structural section separation. |
| `src/schema.py` | Strict fields and cross-field/evidence validation. |
| `src/tagger.py` | Phrase/synonym matching, saturation and abstention. |
| `src/pipeline.py` | Connect processing steps and build the audit. |
| `src/exporter.py` | Stable UTF-8 JSON/CSV and atomic per-file writes. |
| `src/tls.py`, `src/diagnostics.py` | Verified certificate configuration and useful error causes. |
| `ontology/taxonomy.json` | Twenty concepts across domains, methods, populations and sponsor themes. |
| `eval/` | Frozen real notices, provisional labels, evaluator and reports. |

Grants.gov numeric opportunity IDs use the unauthenticated `fetchOpportunity`
POST endpoint. Opportunity numbers use `search2` for exact resolution first.
API errors trigger an HTML fallback; unusable application shells are rejected.
NSF parsing uses headings, CSS selectors and regex fallbacks, and may follow
one explicitly linked HTML solicitation. PDF parsing is outside this dependency
budget. Missing optional values remain `null`.

## Scoring and abstention

For each concept, count nonoverlapping phrase/synonym matches in each zone:

```text
section_score = section_weight * (1 - exp(-hit_count))
confidence = max(title_score, synopsis_score, boilerplate_score)
```

| Section | Weight/cap | Score for one hit |
| --- | ---: | ---: |
| Title | 1.00 | 0.632121 |
| Synopsis | 0.75 | 0.474090 |
| Administrative boilerplate | 0.25 | 0.158030 |

Only scores at least `0.45` produce tags. Repeated administrative mentions
cannot clear that threshold. With no qualifying tags, the status is `ABSTAINED`.
Scores are heuristics, not calibrated probabilities. Evidence is an exact span
of the cleaned canonical section, rather than a raw HTML byte offset.

## Tests and frozen-notice benchmark

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe eval/evaluate.py --out_dir eval/results
```

The validated baseline has **121 passing tests**. Tests cover normalization,
API contracts, HTML fixtures, strict records, evidence, abstention, TLS options,
metric arithmetic, frozen-input integrity and byte-repeatable offline reports.
GitHub Actions is configured for Python 3.12 on Ubuntu and Windows.

**Provisional assistant-labelled benchmark; independent human review pending.**
Fifteen real Grants.gov JSON records include NSF-issued opportunities. Four
were previously seen during development; eleven were selected before their
predictions were inspected. No tagger or vocabulary tuning followed labeling.

| Metric | Initial result |
| --- | ---: |
| Micro precision | 0.8824 (15/17) |
| Micro recall | 0.5769 (15/26) |
| Micro-F1 | 0.6977 |
| Macro-F1 across all 20 concepts; unsupported concepts score zero | 0.2762 |
| Macro-F1 across the 14 positively supported concepts | 0.3946 |
| Exact tag-set accuracy | 0.3333 (5/15) |
| Correct abstention on gold-empty notices | 1.0000 (3/3) |
| Real-data boilerplate-only false-positive rate | N/A: no annotated negative pairs |
| Ingestion failures | 0/15 |

Separate synthetic administrative-phrase controls yield 0/20 false tags with
section weighting and 20/20 with flattened context. Those invented probes are
excluded from real-notice metrics. The different macro conventions are shown
explicitly; label coverage and the small sample limit interpretation.

Source-backed labels and scope judgments are in [eval/REVIEW.md](eval/REVIEW.md).
Definitions and limitations are in [the annotation policy](eval/ANNOTATION_POLICY.md).
See [the report](eval/results/REPORT.md), [counts/errors](eval/results/metrics.json)
and [validation history](VALIDATION.md). The optional `--require_human_review`
gate rejects unreviewed annotation metadata.

## Known limits

Literal rules can miss paraphrases and confuse negation or incidental examples.
The draft benchmark exposes an NLP motivating example and a "Clinical Trial
Not Allowed" title as false positives, plus missed equity, rural/underserved
and workforce concepts. These remain documented baseline weaknesses.

The frozen benchmark covers Grants.gov JSON, not direct NSF HTML. NSF HTML
has separate synthetic fixtures and a successful reported live smoke test;
capture here encountered a verification page. Layout changes, blocked pages,
multiple deadlines and recurring schedules remain ingestion limits. The current
single `close_date` uses an explicit date rather than expanding annual rules.
Program budgets are kept distinct from per-award amounts.

These draft scores do not establish performance on a representative corpus or
superiority over another system's different data and taxonomy.

## References

- [HumanAI ISSR task](https://humanai.foundation/gsoc/2026/proposal_ISSR4.html)
- [Grants.gov fetch API](https://www.grants.gov/api/common/fetchopportunity)
- [Grants.gov search API](https://www.grants.gov/api/common/search2)
- [Related GSoC funding-intelligence project by Pratik Pawar](https://github.com/PratikPawar1401/funding-intelligence)

To prepare a new repository from an existing working folder, see
[PUBLISHING.md](PUBLISHING.md).
