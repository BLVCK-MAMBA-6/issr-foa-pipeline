# Validation record

## Frozen-notice mini-benchmark — November 30, 2026

The benchmark addition leaves runtime code and dependencies at version 1.0.2.
All 110 prior tests plus eleven evaluator regression cases pass:

```text
.venv/bin/python -m pytest -q
121 passed in 1.86s
```

The benchmark replays fifteen real Grants.gov JSON snapshots offline. Full-
corpus tests forbid HTTPX client construction and assert byte-identical reports
across repeated runs. Other cases check hand-calculated multilabel metrics,
undefined negative rates, parse-failure accounting, source tampering, unknown
labels, invented evidence, duplicate cases, changed taxonomy and the review gate.

The first evaluation completed in approximately 0.53 seconds in this execution
environment, including process startup. This is not a Windows timing guarantee.
It produced 15 true-positive, 2 false-positive and 11 false-negative labels:
micro precision 0.8824, recall 0.5769 and F1 0.6977. All-concept macro-F1 is
0.2762; supported-concept macro-F1 is 0.3946. Exact set accuracy is 5/15 and
correct abstention on gold-empty notices is 3/3. No source failed to parse.

Labels are **provisional assistant source annotations**, not independent human
gold. Four opportunities were already seen during development. The eleven
newly selected opportunities yield micro-F1 0.6667. Definitions, support and
label uncertainty are documented in `eval/ANNOTATION_POLICY.md`; results are
not directly comparable to another project's data or ontology.

There are no annotated real boilerplate-negative pairs, so that rate is N/A.
Separate synthetic controls produce 0/20 weighted false tags versus 20/20 when
administrative text is flattened into synopsis. No synthetic control enters
the real-notice precision, recall, F1 or abstention calculations.

Direct NSF capture here returned unusable pages; the checked AI Datasets page
returned a JavaScript robot-verification page. The corpus uses the equivalent
NSF opportunities' Grants.gov records and makes no frozen-HTML performance
claim. The user separately reported a successful live NSF 26-512 HTML run
with two tags after applying the TLS option. The user's Windows suite also
passed all 110 prior cases after correcting the case-insensitive environment
variable ordering in the proxy test.

## Version 1.0.2 TLS configuration — November 30, 2026

```text
.venv/bin/python -m pytest -q
110 passed in 0.90s
```

Twelve additional cases verify certificate/hostname checks in both trust modes,
explicit CA-file handling, HTTPX environment configuration, CLI-to-client
plumbing, rejection of conflicting flags, preservation of the chosen roots
during proxy-construction fallback, and offline replay without TLS work.
The tests that copy a public system CA are skipped if the host has no roots;
none was skipped in this run. No new third-party dependency was added.

Fresh live requests for Grants.gov opportunity 355678 succeeded in this
execution environment using both the existing system mode and the new HTTPX
mode. Both exported FOA `80JSC024NA001-FLAGSHIP2` with `ABSTAINED (0 tags)`.
This does not establish which trust source will succeed on the Windows host.

The user's reported live failures are now known to be certificate-chain
validation failures: the API reported a self-signed certificate in its chain,
and the HTML fallback reported a missing local issuer certificate. The issuer,
network path and appropriate private CA, if any, remain unidentified. The
patch enables an explicit verified trust choice, not a verification bypass or
a guaranteed fix for an untrusted private certificate.

## Version 1.0.1 diagnostic update — November 30, 2026

Revalidated in a fresh Python 3.12 environment installed from `requirements.txt`:

```text
.venv/bin/python -m pytest -q
98 passed in 0.73s
```

The five additional test cases cover underlying DNS/TLS errors, separate API
and HTML-fallback causes, a CLI failure with no exports, proxy-URL credential
redaction and termination on cyclic exception chains. Runtime dependencies,
tagging behavior and verified TLS configuration are unchanged.

The real saved Grants.gov response replay succeeded with `ABSTAINED (0 tags)`;
the synthetic Grants fixture succeeded with `TAGGED (9 tags)`. A fresh live
request to opportunity 355678 also succeeded in this execution environment,
with the same FOA ID and abstention outcome listed below. This does not
diagnose or establish connectivity from the user's Windows computer.

The supplied Windows log independently showed all original 93 tests passing,
but a live `ConnectError`. Version 1.0.0 hid the underlying connection error.
Version 1.0.1 now reports both request failures and available underlying causes.
The user's specific network cause remains unknown pending that detailed output.

The remaining sections retain the original validation history and boundaries.

## Original version 1.0.0 validation

Validated on **November 29, 2026**, using Python 3.12 in a fresh virtual
environment installed from this repository's six-package `requirements.txt`.

## Automated suite

```text
.venv/bin/python -m pytest -q
93 passed in 0.83s
```

The suite includes:

- Complete versus partial/invalid calendar dates; US month-first slash dates;
  Grants.gov timestamps; no dependence on the current date.
- Exact amounts, K/M suffixes, shared-unit ranges, one-sided bounds, reversed
  ranges, missing values, negative/nonfinite amounts and zero floors.
- Title/synopsis/administrative separation, including eligibility embedded in
  a description and administrative text with misleading subsection labels.
- Exact Grants.gov POST bodies, numeric/query IDs, opportunity-number lookup,
  ambiguous matches, API error envelopes, invalid JSON, HTTP failures,
  mismatched IDs, HTML fallback and rejection of empty application shells.
- NSF heading/label extraction, program-to-solicitation following, multi-track
  award interpretation and exclusion of program budgets/navigation/footer text.
- Twenty-concept taxonomy validation, word boundaries, hyphenated phrases,
  nonoverlapping aliases, weight caps, diminishing returns and abstention.
- Strict output schema, exact evidence spans, confidence caps, JSON/CSV
  alignment, a real CLI subprocess and byte-identical repeated offline exports.

No live network request runs inside pytest. API behavior is exercised through
`httpx.MockTransport`; HTML fixtures are explicitly synthetic.

## Live Grants.gov check

Executed successfully using the clean environment:

```bash
.venv/bin/python main.py --url "https://www.grants.gov/search-results-detail/355678" --out_dir examples/live_grants_355678 --audit
```

The API responded successfully and the pipeline produced:

| Field | Captured value |
| --- | --- |
| FOA ID | `80JSC024NA001-FLAGSHIP2` |
| Title | `2024 HERO Appendix E: NASA Human Research Program Flagship2 Opportunity` |
| Agency | `NASA Johnson Space Center` |
| Opening date | `2024-07-27` |
| Closing date | `2024-08-26` |
| Award floor | `0.0` |
| Award ceiling | `1925000.0` |
| Tagging status | `ABSTAINED` |
| Emitted tags | `[]` |

This archived NASA record has no qualifying phrase from the intentionally
compact ontology. Abstention is a successful, valid result.

The real response exposed an important field-quality issue: its free-text
`synopsis.agencyName` contained a contact's name. The extractor now prefers
the structured agency directory; a regression test covers this condition.

Replaying the captured public response in
`examples/grants_355678_snapshot.json` produced **byte-identical `foa.json`
and `foa.csv`** to the live check. Optional source fingerprints can differ if
a later API response changes nonessential service data. Service-envelope
tokens are omitted from the stored snapshot and API input fingerprint.

## NSF validation boundary

The referenced live NSF page returned HTTP 202 with an empty body from this
execution environment. Consequently **live NSF extraction is unverified**.
NSF behavior is tested against synthetic HTML modeled on the official
solicitation's heading/metadata structure, with explicit selectors, labels and
regex fallbacks. This is not a claim that every NSF layout is supported.

## Included synthetic examples

| Directory | Result |
| --- | --- |
| `examples/synthetic_grants` | `TAGGED`, 9 concepts; administrative-only cybersecurity/data-sharing phrases excluded. |
| `examples/synthetic_nsf` | `TAGGED`, 7 concepts; program budgets excluded; global floor null because a track has no stated minimum. |

These outputs demonstrate behavior, not performance on a representative,
human-labelled evaluation dataset. No precision, recall or F1 result is claimed.

## Tested direct dependencies

See `requirements-tested.txt` for the six direct versions used in the clean
environment. That file does not pin transitive packages and is not a complete
environment lock. The repository does not depend on packages outside the
requested list, other than their ordinary pip-installed transitive dependencies.

TLS certificate verification remained enabled. Python's OS trust configuration
was necessary for the environment's HTTPS proxy; no verification bypass was used.
