# Frozen-notice mini-benchmark

Annotation status: **ASSISTANT_LABELS_PENDING_HUMAN_REVIEW**.

These are provisional assistant annotations until independently reviewed. This small purposive sample is not a comparison with Pratik Pawar's evaluation set.

| Metric | Value |
| --- | ---: |
| Real notices | 15 |
| Micro precision | 0.8824 |
| Micro recall | 0.5769 |
| Micro F1 | 0.6977 |
| Macro-F1, all 20 labels; absent labels score zero | 0.2762 |
| Macro-F1, 14 supported labels only | 0.3946 |
| Exact tag-set accuracy | 0.3333 |
| Abstention accuracy on 3 gold-empty notices | 1.0000 |
| Real annotated boilerplate-negative FPR (0 pairs) | N/A |
| Ingestion failures | 0 |

A zero-denominator abstention or boilerplate rate is N/A, not zero. Unsupported concepts are listed in metrics.json. A tag can be wrong even when its quoted evidence is genuine.

## Errors for review

| Case | Extra predicted tags | Missed gold tags | Parse error |
| --- | --- | --- | --- |
| grants_353936 | method.nlp | — | — |
| grants_359201 | — | theme.equity | — |
| grants_363659 | — | domain.public_health | — |
| grants_363179 | — | domain.cybersecurity; theme.translation | — |
| grants_361318 | method.clinical_trial | — | — |
| grants_357524 | — | population.rural; population.underserved; theme.equity | — |
| grants_357434 | — | theme.equity | — |
| grants_364202 | — | domain.climate | — |
| grants_363268 | — | theme.community | — |
| grants_348985 | — | theme.workforce | — |

## Separate synthetic administrative-phrase control

Section-weighted tagger: 0/20 false tags. Flattened-context control: 20/20 false tags.

These constructed controls demonstrate the section cap; they are not real-FOA accuracy measurements and are not included in the table's F1 scores.

Gold SHA-256: `489313ea81830558f39d9857a3ea686a588ac37117ea23825fa7e6a313d95592`

Taxonomy SHA-256: `6651b0fcf2f5df18e3399155f20f839f120859679439468f02324fe601e21c3a`
