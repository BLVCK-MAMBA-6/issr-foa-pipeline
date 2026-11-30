"""Strict public output models and internal, unnormalized source containers."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator

Category = Literal["research_domains", "methods", "populations", "sponsor_themes"]
Section = Literal["title", "synopsis", "boilerplate"]
Nonempty = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]
Amount = Annotated[float, Field(ge=0, allow_inf_nan=False)]
TAG_THRESHOLD = 0.45
SECTION_WEIGHTS: dict[Section, float] = {"title": 1.0, "synopsis": 0.75, "boilerplate": 0.25}


class TagResult(BaseModel):
    """One emitted concept; evidence is an exact span of its canonical section."""

    model_config = ConfigDict(extra="forbid", strict=True)
    tag_id: Nonempty
    category: Category
    label: Nonempty
    confidence: Annotated[float, Field(ge=0, le=1, allow_inf_nan=False)]
    matched_section: Section
    # Do not strip evidence: leading/trailing whitespace can be part of a match.
    evidence_span: Annotated[str, Field(min_length=1)]


class FOARecord(BaseModel):
    """The exact JSON contract. Unknown fields, dates and nonfinite money fail."""

    model_config = ConfigDict(extra="forbid", strict=True)
    foa_id: Nonempty
    title: Nonempty
    agency: Nonempty
    open_date: str | None = None
    close_date: str | None = None
    eligibility: str | None = None
    description: Nonempty
    award_floor: Amount | None = None
    award_ceiling: Amount | None = None
    source_url: Nonempty
    tags: list[TagResult] = Field(default_factory=list)
    tagging_status: Literal["TAGGED", "ABSTAINED"] = "ABSTAINED"

    @field_validator("open_date", "close_date")
    @classmethod
    def iso_calendar_date(cls, value: str | None) -> str | None:
        """Accept only a complete, real YYYY-MM-DD date in the output schema."""
        if value is not None:
            if len(value) != 10 or date.fromisoformat(value).isoformat() != value:
                raise ValueError("date must be YYYY-MM-DD")
        return value

    @field_validator("source_url")
    @classmethod
    def absolute_https_url(cls, value: str) -> str:
        """Require a real HTTPS source URL without embedded credentials."""
        parsed = urlsplit(value)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("source_url must be an absolute HTTPS URL without credentials")
        return value

    @model_validator(mode="after")
    def coherent_record(self) -> FOARecord:
        """Reject contradictory money, date and tagging states."""
        if self.award_floor is not None and self.award_ceiling is not None:
            if self.award_floor > self.award_ceiling:
                raise ValueError("award_floor exceeds award_ceiling")
        if self.open_date and self.close_date and self.close_date < self.open_date:
            raise ValueError("close_date precedes open_date")
        if (self.tagging_status == "TAGGED") != bool(self.tags):
            raise ValueError("TAGGED requires tags; ABSTAINED requires an empty tags list")
        if len({tag.tag_id for tag in self.tags}) != len(self.tags):
            raise ValueError("tag IDs must be unique")
        if any(tag.confidence < TAG_THRESHOLD for tag in self.tags):
            raise ValueError("emitted tags must clear 0.45")
        for tag in self.tags:
            if tag.confidence > SECTION_WEIGHTS[tag.matched_section]:
                raise ValueError("tag score exceeds the matched section's weight cap")
            text = {"title": self.title, "synopsis": self.description,
                    "boilerplate": self.eligibility or ""}[tag.matched_section]
            if tag.evidence_span not in text:
                raise ValueError("tag evidence must be an exact substring of its output text section")
        return self


@dataclass(frozen=True)
class TextSections:
    """Canonical text used for scoring and verifiable evidence provenance."""

    title: str = ""
    synopsis: str = ""
    boilerplate: str = ""

    def as_dict(self) -> dict[str, str]:
        """Return zones in a stable order."""
        return {"title": self.title, "synopsis": self.synopsis, "boilerplate": self.boilerplate}


@dataclass
class RawFOA:
    """Internal source data; noisy remote values are normalized before validation."""

    source_url: str
    foa_id: str = ""
    title: str = ""
    agency: str = ""
    open_date: Any = None
    close_date: Any = None
    eligibility: str = ""
    description: str = ""
    award_floor: Any = None
    award_ceiling: Any = None
    award_text: str = ""
    raw_text: str = ""
    boilerplate: str = ""
    warnings: list[str] = field(default_factory=list)
    source_kind: str = "html"
    resolved_url: str = ""
    raw_content: bytes = b""
