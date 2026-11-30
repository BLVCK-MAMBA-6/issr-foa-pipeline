# Repository description, topics and version tags

The README and SVG banner are committed files. The About description and
topics are GitHub repository settings, so pushing a README does not change them.
The copy-ready values are also stored in `repository-about.json`.

## Fill in About

Open https://github.com/BLVCK-MAMBA-6/issr-foa-pipeline and click the gear to the
right of **About**. Paste this description:

> Turn Grants.gov and NSF funding notices into clean JSON/CSV with evidence-backed topic tags, deterministic scoring, and a reproducible offline benchmark.

Add these topics, confirming each one with Enter, then save:

```text
python
cli
grants-gov
nsf
research-funding
information-extraction
natural-language-processing
pydantic
taxonomy
provenance
reproducible-research
data-pipeline
explainability
humanai
gsoc
```

These topics describe a rules-based information-extraction project. They do
not imply an accepted GSoC placement, an official HumanAI affiliation or a
trained language model.

## What v1.0-screening-complete means

It is an annotated Git tag pointing to the completed baseline commit, like a
named bookmark. It does not add a searchable topic, certify the project or
create a GitHub Release. The initial marker points to commit `d15859d`.

The older tag can remain while the main branch receives documentation changes.
GitHub's **Releases** section can still say there is no release because a tag
and a published release are different objects. A future normal release can use
a version such as `v1.0.2`, matching `src/__init__.py`, with its own release notes.
No existing tag is deleted or moved by this documentation update.

Official topic instructions:
https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics
