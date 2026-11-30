# Offline mini-benchmark — Project 1

This adds measurement to the existing version 1.0.2 pipeline. It does not tune
the tagger, expand the taxonomy or call an LLM. All six direct dependencies stay
unchanged. Fifteen actual federal opportunities are saved as public Grants.gov
API JSON; the optional service-token envelope has been removed.

**Label status: assistant annotations pending independent human review.**
These numbers are preliminary, not expert gold or evidence of outperforming
Pratik Pawar's different evaluation. Reviewable labels include semantic
paraphrases, prohibited methods and incidental examples, not just exact phrases.

## Run on Windows

From the project folder, after applying `issr-foa-evaluation.patch`:

```powershell
.\.venv\Scripts\python.exe eval/evaluate.py --out_dir eval/results
.\.venv\Scripts\python.exe -m pytest -q
Get-Content .\eval\results\REPORT.md
```

No network connection or new package installation is required. Exit 0 means the
declared corpus was scored and reports were written; it is not an assertion of
high accuracy. Invalid input or a parse failure returns exit 1. Usage errors
return 2. Outputs are stable for the same code, source bytes, taxonomy and labels.

## Files

| Path | Purpose |
| --- | --- |
| `gold_foas.json` | Proposed complete label sets, source evidence, review states and snapshot hashes. |
| `snapshots/` | Fifteen real API responses, not synthetic notices. |
| `evaluate.py` | Offline end-to-end replay, metrics, per-case errors and separate synthetic controls. |
| `ANNOTATION_POLICY.md` | Exact label and metric definitions, ambiguity and limitations. |
| `REVIEW.md` | Source text, evidence and rationales for reviewing the draft labels. |
| `annotation_freeze.json` | Hash receipt for the initial labels before the first scoring run. |
| `selection_plan.json` | Selection criteria and access-related source substitutions. |
| `capture_log.json` | Exact source URLs, dates, byte counts and capture failures. |
| `results/metrics.json` | Complete counts, per-label/category metrics, source-code/gold hashes and split results. |
| `results/errors.csv` | Predictions, missed/extra tags and failures for every notice. |
| `results/REPORT.md` | Reproducible summary table and error analysis. |

## Reading the results

Primary Macro-F1 averages all twenty concepts, including six concepts without
positive support. Supported-label Macro-F1 averages only the fourteen supported
concepts. Always name the convention when reporting either number. Micro-F1 is
a third, distinct calculation. Fifteen purposively selected cases cannot
establish reliable performance on all twenty concepts or general federal grants.

Three notices have empty gold label sets: NASA crew physiology, algebra/number
theory and topology. These are off-ontology, not necessarily non-research. They
test abstention on subjects outside the vocabulary. Four opportunities were
already observed during development; eleven were newly selected. The report
includes separate results for both groups.

The real-data boilerplate FPR is **N/A**: there are zero annotated boilerplate-
only negative pairs in these API synopsis/eligibility records. A separate twenty-
pair synthetic stress test compares the section cap with flattened context.
Never report its 0/20 result as an empirical real-notice boilerplate error rate.

The full NSF pages returned unusable HTML here, including a JavaScript
verification page for AI Datasets. Their Grants.gov counterparts were captured
before predictions were inspected. This corpus benchmarks Grants.gov ingestion,
normalization and tagging; direct NSF HTML remains covered by fixture tests and
the user's successful live smoke test, not by these fifteen frozen JSON cases.

## Finish the annotation review

Review `REVIEW.md` and the corresponding snapshots against the policy. Correct
the complete label sets as needed and record the actual reviewer's name. Mark
each case `human_reviewed` only after that review. Then enforce it with:

```powershell
.\.venv\Scripts\python.exe eval/evaluate.py --require_human_review --out_dir eval/results-reviewed
```

The initial run deliberately does not pass that gate. Changing labels changes
the gold hash and metrics; preserve the initial receipt as history. The gate
checks declared review metadata, not a human's identity or actual work.

## Commit the finished project locally

Follow [PUBLISHING.md](../PUBLISHING.md) to prepare a clean source copy, create
an empty remote, commit and push. The tag identifies the current software; it
does not certify human gold labels. Retain this reproducible baseline and
record later work normally.
