"""Section-weighted lexical tags with saturation, stable order and abstention."""

from __future__ import annotations

import hashlib
import json
import math
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Annotated, cast

from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from src.schema import SECTION_WEIGHTS, TAG_THRESHOLD, Category, Section, TagResult, TextSections

THRESHOLD = TAG_THRESHOLD
DEFAULT_TAXONOMY = Path(__file__).resolve().parents[1] / "ontology" / "taxonomy.json"
Phrase = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class Concept(BaseModel):
    """Validated taxonomy concept; arbitrary executable patterns are not allowed."""

    model_config = ConfigDict(extra="forbid", strict=True)
    id: Phrase
    label: Phrase
    primary_phrases: list[Phrase] = Field(min_length=1)
    synonyms: list[Phrase]


@dataclass(frozen=True)
class Taxonomy:
    """Immutable loaded concepts and the digest of their exact source bytes."""

    concepts: tuple[tuple[Category, Concept], ...]
    sha256: str


def load_taxonomy(path: Path = DEFAULT_TAXONOMY) -> Taxonomy:
    """Validate four categories, concept types, and globally unique IDs."""
    content = path.read_bytes()
    payload = json.loads(content)
    expected = {"research_domains", "methods", "populations", "sponsor_themes"}
    if not isinstance(payload, dict) or set(payload) != expected:
        raise ValueError("taxonomy must contain exactly the four supported categories")
    concepts: list[tuple[Category, Concept]] = []
    seen: set[str] = set()
    for category in sorted(expected):
        if not isinstance(payload[category], list) or not payload[category]:
            raise ValueError(f"taxonomy category {category} must be a nonempty list")
        for item in payload[category]:
            concept = Concept.model_validate(item)
            if concept.id in seen:
                raise ValueError(f"duplicate taxonomy ID: {concept.id}")
            seen.add(concept.id)
            concepts.append((cast(Category, category), concept))
    return Taxonomy(tuple(sorted(concepts, key=lambda pair: pair[1].id)), hashlib.sha256(content).hexdigest())


def _phrase_pattern(phrase: str) -> str:
    """Match literal words with flexible spaces/hyphens and word boundaries."""
    tokens = re.split(r"[\s\-\u2010-\u2015]+", phrase)
    return r"(?<!\w)" + r"[\s\-\u2010-\u2015]+".join(re.escape(token) for token in tokens) + r"(?!\w)"


def _hits(text: str, concept: Concept) -> list[re.Match[str]]:
    """Find non-overlapping matches, avoiding double-counted phrase/synonym aliases."""
    phrases = sorted(set(concept.primary_phrases + concept.synonyms), key=lambda p: (-len(p), p.casefold(), p))
    pattern = re.compile("|".join(_phrase_pattern(p) for p in phrases), re.IGNORECASE)
    return list(pattern.finditer(text))


def tag_sections(sections: TextSections, taxonomy: Taxonomy) -> tuple[list[TagResult], list[dict[str, object]]]:
    """Emit qualifying tags and an optional audit of all candidate decisions.

    score(section) = weight * (1 - exp(-number_of_nonoverlapping_hits)).
    confidence = max(section scores), not their sum. Consequently boilerplate
    alone can NEVER reach 0.45, even across repeated aliases or many sections.
    'confidence' is a deterministic heuristic score, not a calibrated probability.
    """
    tags: list[TagResult] = []
    decisions: list[dict[str, object]] = []
    for category, concept in taxonomy.concepts:
        best_section: Section = "title"
        best_score = 0.0
        evidence = ""
        scores: dict[str, float] = {}
        counts: dict[str, int] = {}
        for section, weight in SECTION_WEIGHTS.items():
            text = getattr(sections, section)
            hits = _hits(text, concept)
            score = round(weight * -math.expm1(-len(hits)), 6)
            counts[section], scores[section] = len(hits), score
            if score > best_score:
                best_section, best_score = section, score
                evidence = hits[0].group()
        emitted = best_score >= THRESHOLD
        decisions.append({"tag_id": concept.id, "counts": counts, "section_scores": scores,
                          "confidence": best_score, "emitted": emitted})
        if emitted:
            tag = TagResult(tag_id=concept.id, category=category, label=concept.label,
                            confidence=best_score, matched_section=best_section, evidence_span=evidence)
            if tag.evidence_span not in getattr(sections, tag.matched_section):
                raise ValueError("evidence provenance invariant failed")
            tags.append(tag)
    return tags, decisions
