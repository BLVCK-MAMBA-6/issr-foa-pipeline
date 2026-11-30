<div align="center">

<img src="docs/assets/foa-pipeline-banner.svg" alt="ISSR FOA Pipeline — funding pages become structured data with traceable topic tags" width="1100" />

<br />

**One funding notice. Clean data. Evidence you can inspect.**

<a href="https://github.com/BLVCK-MAMBA-6/issr-foa-pipeline/actions/workflows/tests.yml"><img src="https://github.com/BLVCK-MAMBA-6/issr-foa-pipeline/actions/workflows/tests.yml/badge.svg?branch=main" alt="Tests and offline benchmark" /></a>
<img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white" alt="Tested on Python 3.12" />
<img src="https://img.shields.io/badge/Pydantic-v2-E92063" alt="Pydantic v2" />
<a href="eval/ANNOTATION_POLICY.md"><img src="https://img.shields.io/badge/Benchmark-provisional-F4B942" alt="Benchmark labels pending independent human review" /></a>

[Try it](#try-it) · [See the output](#what-you-get) · [How it works](#how-it-works) · [Benchmark](#benchmark) · [Project map](#project-map)

</div>

## Funding notices, without the formatting headache

Grants.gov and NSF publish opportunities in different formats. This CLI turns
one URL into a consistent record: **who funds it, when it's due, who can apply,
how much an award can be, and which topics the notice actually mentions.**

Each topic tag comes with its source section, an exact evidence span and a
repeatable score. The pipeline can also abstain when the evidence is weak.

<table>
<tr>
<td width="33%"><strong>🧭 20 concepts</strong><br />Domains, methods, populations and sponsor themes.</td>
<td width="33%"><strong>🔎 Evidence attached</strong><br />Inspect the words and context behind every emitted tag.</td>
<td width="33%"><strong>📦 Ready to use</strong><br />Typed JSON, spreadsheet-friendly CSV and an optional audit.</td>
</tr>
</table>

Built as an independent implementation of the **HumanAI / ISSR funding-intelligence
screening exercise**. Tagging runs locally with rules: no LLM, embeddings, API key
or browser automation. This is an educational project, not an official HumanAI submission.

## Try it

**Start with the offline demo.** It uses clearly labelled synthetic input and
produces **9 tags**, so you can inspect the output without a network request.

```bash
git clone https://github.com/BLVCK-MAMBA-6/issr-foa-pipeline.git
cd issr-foa-pipeline
python -m venv .venv
```

Python **3.11+** is recommended. The tested runtime and CI use **3.12**.

<details open>
<summary><strong>🪟 Windows PowerShell</strong></summary>

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py --url "https://www.grants.gov/search-results-detail/355678" --input_file tests/fixtures/grants_api.json --out_dir ./out-demo --audit
```

</details>

<details>
<summary><strong>🐧 Linux / macOS</strong></summary>

```bash
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py --url "https://www.grants.gov/search-results-detail/355678" --input_file tests/fixtures/grants_api.json --out_dir ./out-demo --audit
```

</details>

No activation script is needed when you use the environment's interpreter directly.

<details>
<summary><strong>🌐 Process a real funding notice</strong></summary>

This real mental-health notice is an archived/closed example, suitable for
checking extraction and tagging rather than finding a currently open award:

```powershell
.\.venv\Scripts\python.exe main.py --url "https://www.grants.gov/search-results-detail/363602" --out_dir ./out-live --audit --tls_trust httpx
```

For direct NSF HTML:

```powershell
.\.venv\Scripts\python.exe main.py --url "https://www.nsf.gov/funding/opportunities/ai-datasets-unlocking-dataset-value-ai-enabled-scientific-discovery/nsf26-512/solicitation" --out_dir ./out-nsf --audit --tls_trust httpx
```

Both input routes have successful reported live checks. Web layouts and access
controls can change. See [troubleshooting](docs/troubleshooting.md) for certificate
trust, blocked pages and date interpretation.

</details>

The basic entry point, with dependencies available in your active Python, is:

```bash
python main.py --url "<Grants.gov-or-NSF-URL>" --out_dir ./out
```

## What you get

| File | Open it when you want to… |
| --- | --- |
| **`foa.json`** | Work with a strict Pydantic v2 record, nested tags and evidence. |
| **`foa.csv`** | Inspect the notice in a spreadsheet or feed another data tool. |
| **`audit.json`** | Examine text zones, accepted/rejected candidates, scores and fingerprints. Enabled with `--audit`. |

Here is a **real tag from the frozen BJA mental-health example**:

```json
{
  "tag_id": "domain.mental_health",
  "category": "research_domains",
  "label": "Mental health",
  "confidence": 0.71266,
  "matched_section": "synopsis",
  "evidence_span": "Mental Health"
}
```

The banner illustrates that same record; it is not a screenshot of a web application.
A score such as `0.71266` is a **rule score, not a probability**.

<details>
<summary><strong>CLI options at a glance</strong></summary>

| Flag | Purpose |
| --- | --- |
| `--url` | One Grants.gov or NSF source URL. Required. |
| `--out_dir` | Directory for exported files. Required. |
| `--audit` | Include the detailed audit JSON. |
| `--input_file` | Replay a saved Grants.gov JSON or NSF/Grants HTML source offline. |
| `--taxonomy` | Use another validated taxonomy file. |
| `--timeout` | HTTP timeout in seconds. |
| `--tls_trust httpx` | Use HTTPX's verified certificate configuration instead of the default system roots. |
| `--ca_bundle` | Use an approved PEM CA bundle; mutually exclusive with `--tls_trust`. |

In offline mode, the URL identifies the source and selects the parser; it is not
fetched. TLS certificate and hostname verification stay enabled in live mode.

</details>

## How it works

```mermaid
flowchart TD
    A["Grants.gov API or NSF HTML"] --> B["Extract fields and normalize metadata"]
    B --> C{"Match concept phrases by section"}
    C --> T["Title · cap 1.00"]
    C --> S["Synopsis · cap 0.75"]
    C --> P["Boilerplate · cap 0.25"]
    T --> M["Take the highest section score"]
    S --> M
    P --> M
    M --> G{"Score at least 0.45?"}
    G -->|Yes| E["Emit tag with exact evidence"]
    G -->|No| R["Reject candidate; abstain if none qualify"]
    E --> O["JSON + CSV + optional audit"]
    R --> O
```

**Context matters.** A topic mentioned in research objectives carries more weight
than the same words in a standard submission requirement. Repetition has diminishing
returns, and administrative text alone cannot reach the tagging threshold.

<details>
<summary><strong>The exact scoring rule</strong></summary>

```text
section_score = section_weight × (1 − exp(−nonoverlapping_hit_count))
confidence = max(title_score, synopsis_score, boilerplate_score)
```

| Section | Weight / cap | One phrase hit | Clears 0.45 alone? |
| --- | ---: | ---: | :---: |
| Title | 1.00 | 0.632121 | Yes |
| Synopsis | 0.75 | 0.474090 | Yes |
| Administrative boilerplate | 0.25 | 0.158030 | No |

Weights are caps, not fixed single-hit scores. Multiple synopsis hits can outscore
one title hit. Section scores are never summed. Evidence is an exact substring of
the cleaned canonical section, not a raw HTML byte offset.

With no qualifying concept, the record receives `ABSTAINED` and `tags: []`.
That is a valid export, not a download error.

</details>

<details>
<summary><strong>What's in the vocabulary?</strong></summary>

| Category | Five concepts |
| --- | --- |
| Research domains | Artificial intelligence · Public health · Mental health · Climate/environment · Cybersecurity |
| Methods | NLP · Clinical trials · Geospatial analysis · Causal inference · Mixed methods |
| Populations | Children/adolescents · Older adults · Rural communities · Underserved populations · Veterans |
| Sponsor themes | Health equity · STEM workforce · Open science/data sharing · Translation/commercialization · Community engagement |

Primary phrases and synonyms are editable in [`ontology/taxonomy.json`](ontology/taxonomy.json).
The small vocabulary is intentionally incomplete; outside topics can legitimately
produce abstention.

</details>

## Benchmark

**121 tests pass** in the validated baseline. CI runs the tests and frozen-notice
replay on **Ubuntu and Windows**, using Python 3.12.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe eval/evaluate.py --out_dir eval/results
```

> **Provisional labels, visible limitations.** The benchmark uses assistant-drafted
> annotations awaiting independent human review. Scores describe this small sample;
> they do not establish performance on all funding notices or superiority over
> another project's dataset.

| Measure | Initial result |
| --- | ---: |
| Frozen real notices | **15** |
| Micro precision | **0.8824** — 15/17 emitted labels |
| Micro recall | **0.5769** — 15/26 expected labels |
| Micro-F1 | **0.6977** |
| Exact tag-set accuracy | **5/15** |
| Correct abstentions on gold-empty notices | **3/3** |
| Ingestion failures | **0/15** |

<details>
<summary><strong>Macro-F1, boilerplate controls and sampling details</strong></summary>

| Measure | Result / interpretation |
| --- | --- |
| Macro-F1 over all 20 concepts | **0.2762**; unsupported concepts score zero. |
| Macro-F1 over 14 positively supported concepts | **0.3946**; a different averaging convention. |
| Real-data boilerplate-only FPR | **N/A**: zero annotated negative pairs. |
| Separate synthetic boilerplate control | **0/20** false tags with section weighting; **20/20** with flattened context. |

The synthetic probes never enter real-notice F1 or abstention figures. All frozen
inputs are real **Grants.gov JSON**, including NSF-issued opportunities. Direct NSF
HTML is covered by separate fixtures and a successful reported smoke test, not this
frozen corpus. Four notices were previously seen; eleven were selected before their
predictions were inspected. No tagger or taxonomy tuning followed labeling.

</details>

📄 **Explore the evidence:** [Report](eval/results/REPORT.md) ·
[Complete counts](eval/results/metrics.json) · [Errors CSV](eval/results/errors.csv) ·
[Review draft labels](eval/REVIEW.md) · [Annotation policy](eval/ANNOTATION_POLICY.md) ·
[Validation history](VALIDATION.md)

## Project map

| Area | What's inside |
| --- | --- |
| [`src/`](src/) | Ingestion, normalization, schema validation, tagging and exports. |
| [`ontology/`](ontology/) | The twenty-concept vocabulary. |
| [`tests/`](tests/) | Offline contracts, fixtures and regression checks. |
| [`eval/`](eval/) | Frozen notices, reviewable labels, metrics and error reports. |
| [`examples/`](examples/) | Clearly labelled synthetic demos and a captured public NASA record. |
| [`docs/`](docs/) | Troubleshooting, repository presentation and artwork. |
| [`tools/`](tools/) | Publish-copy preparation and hash-preserving snapshot repair. |

<details>
<summary><strong>Module responsibilities</strong></summary>

| Module | Job |
| --- | --- |
| `main.py` | CLI arguments, status and export orchestration. |
| `src/ingestor.py` | Grants.gov ID resolution, API calls and HTML extraction. |
| `src/normalizer.py` | ISO dates, money bounds and structural text zones. |
| `src/schema.py` | Strict fields and cross-field/evidence validation. |
| `src/tagger.py` | Phrase matching, section scores and abstention. |
| `src/pipeline.py` | Connect the stages and assemble the audit. |
| `src/exporter.py` | Stable JSON/CSV and atomic per-file writes. |
| `src/tls.py`, `src/diagnostics.py` | Verified trust options and useful error causes. |

Only six direct packages are required: `httpx`, `beautifulsoup4`, `lxml`,
`pydantic>=2.0`, `python-dateutil` and `pytest`.

</details>

## Limits worth knowing

- **Literal matching has blind spots.** The draft benchmark includes a false-positive
  NLP motivating example and a misread “Clinical Trial Not Allowed” title. It also
  misses paraphrases for equity, rural/underserved groups and workforce training.
- **The schema keeps uncertainty visible.** Unclear optional values remain `null`.
  A program budget is distinct from an individual award, and an archive date is
  distinct from an application deadline.
- **HTML and schedules evolve.** Blocked pages, layout changes and multiple due
  dates remain limits. The current single `close_date` uses an explicit date;
  annual recurrence rules are not expanded. PDF extraction is outside scope.

<details>
<summary><strong>Quick questions</strong></summary>

**Which LLM provider does it use?** None. Retrieval uses government endpoints;
classification uses local rules. A Grants.gov API request is not a model call.

**Why did the NASA notice abstain?** Opportunity `355678` is a real archived 2024
crew-health notice with no qualifying phrase in this compact vocabulary. The offline
synthetic fixture reuses the numeric ID for request-contract testing and is explicitly
marked synthetic.

**What is `v1.0-screening-complete`?** A named Git bookmark for the completed baseline
commit. It is separate from GitHub's searchable Topics and from a published Release.
See [repository presentation notes](docs/repository-presentation.md).

**Where do I start contributing?** Review a proposed label against its frozen source,
reproduce an error in `eval/results/errors.csv`, or improve an extraction edge case.
Keep a separate evaluation set for claims about changes tuned on this benchmark.

</details>

## Built on public sources

[HumanAI ISSR exercise](https://humanai.foundation/gsoc/2026/proposal_ISSR4.html) ·
[Grants.gov fetch API](https://www.grants.gov/api/common/fetchopportunity) ·
[Grants.gov search API](https://www.grants.gov/api/common/search2) ·
[Related GSoC project by Pratik Pawar](https://github.com/PratikPawar1401/funding-intelligence)

Publishing an existing working folder? Follow [`PUBLISHING.md`](PUBLISHING.md).
