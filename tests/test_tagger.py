"""Meaningful scoring, boundary, overlap and evidence-provenance tests."""

import math

import pytest

from src.schema import TextSections
from src.tagger import load_taxonomy, tag_sections


def test_taxonomy_has_twenty_concepts_in_four_categories() -> None:
    """The shipped ontology is compact and balanced."""
    taxonomy = load_taxonomy()
    assert len(taxonomy.concepts) == 20
    assert {category for category, _ in taxonomy.concepts} == {"research_domains", "methods", "populations", "sponsor_themes"}


@pytest.mark.parametrize(("section", "weight", "emitted"), [("title", 1.0, True), ("synopsis", 0.75, True), ("boilerplate", 0.25, False)])
def test_single_hit_weights_and_threshold(section: str, weight: float, emitted: bool) -> None:
    """A genuine core match clears the threshold; an eligibility-only hit cannot."""
    tags, decisions = tag_sections(TextSections(**{section: "Artificial intelligence"}), load_taxonomy())
    decision = next(item for item in decisions if item["tag_id"] == "domain.ai")
    assert decision["confidence"] == round(weight * (1 - math.exp(-1)), 6)
    assert bool(tags) is emitted


def test_evidence_is_exact_and_winning_section_is_reported() -> None:
    """Matching ignores case/hyphens without changing the quoted evidence."""
    sections = TextSections(title="Natural-Language Processing", synopsis="NLP approaches.")
    tags, _ = tag_sections(sections, load_taxonomy())
    tag = next(tag for tag in tags if tag.tag_id == "method.nlp")
    assert tag.matched_section == "title"
    assert tag.evidence_span == "Natural-Language Processing"
    assert tag.evidence_span in sections.title


def test_word_boundaries_and_overlapping_aliases() -> None:
    """AI must not match 'paid', and phrase aliases cannot double count a span."""
    tags, decisions = tag_sections(TextSections(title="Paid mixed-methods research"), load_taxonomy())
    assert "domain.ai" not in {tag.tag_id for tag in tags}
    decision = next(item for item in decisions if item["tag_id"] == "method.mixed_methods")
    assert decision["counts"]["title"] == 1


def test_diminishing_returns_and_boilerplate_noninterference() -> None:
    """Extra hits have smaller gains and admin-only text cannot boost core scores."""
    taxonomy = load_taxonomy()
    scores = []
    for n in [1, 2, 3]:
        tags, _ = tag_sections(TextSections(synopsis="AI " * n), taxonomy)
        scores.append(next(tag.confidence for tag in tags if tag.tag_id == "domain.ai"))
    assert scores[2] - scores[1] < scores[1] - scores[0]
    first, _ = tag_sections(TextSections(synopsis="AI"), taxonomy)
    second, _ = tag_sections(TextSections(synopsis="AI", boilerplate="AI " * 10000), taxonomy)
    assert first == second


def test_order_and_results_are_stable() -> None:
    """Taxonomy declaration order does not affect exported tag order."""
    sections = TextSections(title="Mental health and artificial intelligence", synopsis="NLP for rural communities.")
    first, _ = tag_sections(sections, load_taxonomy())
    second, _ = tag_sections(sections, load_taxonomy())
    assert first == second
    assert [tag.tag_id for tag in first] == sorted(tag.tag_id for tag in first)
