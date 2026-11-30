# Troubleshooting

## Certificate-chain verification

If a live request fails with `CERTIFICATE_VERIFY_FAILED`, try HTTPX's standard
verified trust configuration:

```powershell
.\.venv\Scripts\python.exe main.py --url "https://www.grants.gov/search-results-detail/355678" --out_dir ./out --audit --tls_trust httpx
```

The default `system` mode uses Python's system/default trust context. The
`httpx` mode uses HTTPX's exported SSL-context factory, including its bundled CA
roots or explicit `SSL_CERT_FILE`/`SSL_CERT_DIR` configuration. Both verify the
server's certificate chain and hostname. The documented Windows live runs
succeeded with `--tls_trust httpx`.

For an approved private CA, provide its actual PEM bundle using `--ca_bundle`.
This option and `--tls_trust` are mutually exclusive. Missing or invalid bundles
fail before fetching. No trust configuration is changed globally.

## Frozen source hash mismatch after a patch transfer

Git's automatic newline conversion can change source-file bytes from LF to
CRLF. A fresh checkout respects the repository's `.gitattributes`, which marks
fingerprinted inputs as byte-preserved. If an earlier patch transfer converted
those files, the supplied repair helper can restore the initial release:

```powershell
.\.venv\Scripts\python.exe tools/repair_eval_snapshots.py
```

It checks all repair candidates before writing and accepts newline/BOM changes
only when the exact original hashes are recovered. It does not regenerate
expected hashes or overwrite independently edited label content. The helper is
pinned to the initial provisional label manifest; reviewed manifests must retain
their own fingerprint/history.

## Empty or verification pages

A successful HTTP response does not always contain a usable funding notice.
The pipeline rejects empty pages, application shells and robot-verification
pages. It does not execute JavaScript or bypass those pages. Saved usable HTML
can be replayed through `--input_file`; the frozen benchmark needs no network.

## Missing dates and award amounts

Optional fields remain `null` when the source has no unambiguous value. An
archive date is not substituted for an application deadline. Recurring rules
are not expanded. Program-wide budgets are not treated as individual awards.

## Interpretation of benchmark results

The initial annotations are assistant drafts. Precision, recall and F1 are
conditional on those labels. `eval/REVIEW.md` contains the source-backed
decisions and `eval/ANNOTATION_POLICY.md` defines their scope. A missing empirical
negative-pair denominator is N/A; synthetic boilerplate probes are reported
separately from real-notice performance.
