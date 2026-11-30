# Annotation and scoring policy — frozen mini-benchmark

## Status and scope

The initial labels were drafted by ChatGPT from the source text before running
the new benchmark. They are **provisional assistant annotations**, not expert
or independent human gold. `annotation_freeze.json` records their initial hash.
Do not claim human agreement, scientific validation or superiority over another
system from these draft labels. Independent review may change the results.

The corpus is a purposive 15-notice convenience sample, not random or balanced.
Four opportunities were already seen during development, including NASA (once,
not twice), BJA mental health, AIMing and AI Datasets. The remaining eleven were
selected before their predictions were inspected. Previously seen and new cases
are reported separately; neither split establishes generalization statistically.
Archived notices are valid extraction examples, not recommendations to apply.

All fifteen snapshots are real public Grants.gov `fetchOpportunity` responses.
The optional service-token envelope was removed; the public `data` object was
preserved. Capture dates and exact URLs are in `capture_log.json`; no snapshot
is synthesized. Selection and access-related substitutions are logged.

Direct NSF requests from this environment returned unusable pages; the checked
AI Datasets response was HTTP 202 with a JavaScript robot-verification page.
Those pages were not represented as solicitations. The four NSF opportunities
were captured through Grants.gov instead. This corpus therefore does **not**
benchmark direct NSF HTML ingestion. The user's successful direct NSF CLI run
is a separate smoke test. Current snapshots were captured here, rather than
copied from the user's earlier output folders.

## What counts as a positive label

Use the meaning of the twenty concept labels, not only the matcher's literal
phrase list. A meaningful synonym or paraphrase can require a gold label even
when the implementation cannot match it. Conversely, a literal phrase can be a
negative when it describes a prohibition or a passing motivating example.

- Domains describe central funded topics. Generic human health does not imply
  population/public health. Biomedical computing does not automatically imply NLP.
- The climate/environment concept includes substantive environmental remediation;
  it is not restricted to the phrase "climate change". This broad-label judgment
  is documented explicitly for the brownfields notice and should be reviewed.
- A method qualifies when explicitly supported by the notice. Clinical Trial
  Optional qualifies as a permitted method; Clinical Trial Not Allowed does not.
  The word "intervention" alone is not sufficient evidence for a clinical trial.
- Populations are substantive targeted beneficiaries, not eligible applicants or
  a passing example of a possible setting. Undergraduates are not children.
- Health equity includes substantive work on unequal access or outcomes, even
  when described as systemic barriers rather than using the exact label.
- STEM workforce development requires training/development as a central goal.
  A workforce shortage alone does not qualify. Generic mathematical research or
  conferences alone do not become workforce-development grants.
- Translation/commercialization requires a substantive deployment, transfer or
  commercialization objective. Generic interdisciplinary collaboration is not
  community engagement. Explicit community contribution/governance may qualify.
- Generic dataset use does not automatically imply open science. Generic data-
  security safeguards do not automatically make cybersecurity a research topic;
  building secure computing as a central deliverable may qualify.

Each case has source evidence, rationales and scope notes. The wireless-security,
health-equity, community-contribution and environment judgments are especially
interpretive; a small sample cannot remove that uncertainty. No thresholds,
taxonomy terms or production tagging code were tuned after these labels.

## Metrics, declared before scoring

- **Micro precision/recall/F1:** pool true-positive, false-positive and false-
  negative case/concept decisions. Zero denominators yield zero (`zero_division=0`).
- **Primary Macro-F1:** unweighted mean of F1 over all twenty ontology concepts.
  Concepts absent from the gold set have F1 zero. Report label coverage alongside
  this number; it partly reflects the small corpus's incomplete coverage.
- **Supported-label Macro-F1:** secondary mean over concepts with positive gold
  support, with the number of included concepts shown. This is not interchangeable
  with all-concept macro-F1 or another project's unspecified macro-F1.
- **Exact tag-set accuracy:** fraction of notices whose complete predicted set
  equals the complete gold set. A parse failure is never an exact match.
- **Abstention accuracy:** correct abstentions divided by gold-empty notices.
  This is negative-case specificity, not overall labeling accuracy. Also report
  false abstentions on positive notices. With no negative cases the rate is N/A.
- **Real boilerplate FPR:** emitted concept/notice pairs divided by manually
  annotated boilerplate-only, substantively irrelevant concept/notice pairs.
  It requires source-backed negative annotations, not merely an empty output.
  No such pairs were annotated in this initial compact API corpus: **N/A**, not
  0%. This does not establish a real-world boilerplate error rate.
- **Synthetic boilerplate control:** twenty separate cases, one per concept,
  repeat its primary phrase 100 times in administrative text with neutral core
  content. Compare the section-weighted tagger with the same tagger treating all
  that administrative text as synopsis. Report separately; these invented probes
  never enter the real-notice F1, abstention or source count.

All manifest cases must be present. Source and taxonomy SHA-256 mismatches abort
before prediction. Parse errors are listed and retained in the scoring population:
positive labels become false negatives; failed empty cases are not credited as
abstentions or exact matches. Any parse error makes the evaluator exit nonzero.
No network operation, timestamp, random sampling or bootstrap interval occurs in
the evaluation run. Timing is measured externally rather than embedded in metrics.

## Review and responsible reporting

Read `REVIEW.md` against the linked source and frozen snapshot. Check complete
label sets, evidence, omissions and negative examples. Prefer an independent
reviewer before opening prediction results. Correct labels and record the
reviewer's name and `review_state: "human_reviewed"` only after actual review.
Do not mark ChatGPT's draft as independent human review.

Changing labels creates a new gold fingerprint and requires rerunning evaluation.
Keep the initial freeze receipt as history, and document label revisions. Use
`--require_human_review` to enforce completed review before a final report.
Do not tune on these fifteen notices and then call the same set a held-out test.
Pratik's published result uses different data and concepts; no superiority claim
is justified without an aligned common evaluation.
