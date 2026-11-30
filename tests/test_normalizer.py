"""Calendar, money, structural-zone and boilerplate-abstention contract tests."""

from datetime import datetime

import pytest

from src.normalizer import extract_dates, normalize, parse_currency_range, parse_date, split_sections
from src.schema import RawFOA
from src.tagger import load_taxonomy, tag_sections


@pytest.mark.parametrize(("raw", "expected"), [
    ("2026-02-28", "2026-02-28"), ("02/05/2026", "2026-02-05"),
    ("November 4, 2026", "2026-11-04"), ("4 Nov 2026", "2026-11-04"),
    ("Oct 11, 2023 12:00:00 AM EDT", "2023-10-11"),
    ("2026-01-15-00-00-00", "2026-01-15"),
    ("2026-01-15T23:30:00-05:00", "2026-01-15"),
    (datetime(2024, 2, 29), "2024-02-29"),
    ("Posted: January 15, 2026", "2026-01-15"),
    ("2026-02-30", None), ("February 2026", None), ("November 4", None),
    ("2026", None), ("TBD", None), ("Proposals accepted anytime", None),
    ("01/05/26", None), (None, None), (1740000000, None),
    ("January 1, 2026 to February 1, 2026", None),
    ("nonsense January 1, 2026", None),
])
def test_dates(raw: object, expected: str | None) -> None:
    """Partial/invalid dates must not silently inherit today's components."""
    assert parse_date(raw) == expected


@pytest.mark.parametrize(("raw", "expected"), [
    ("$500,000", (500000.0, 500000.0)), ("$50,000", (50000.0, 50000.0)),
    ("Up to $1.5M", (None, 1500000.0)), ("Up to $1.5 million", (None, 1500000.0)),
    ("$100K - $250K", (100000.0, 250000.0)),
    ("from $100,000 to $250,000", (100000.0, 250000.0)),
    ("$100,000 - 250,000", (100000.0, 250000.0)),
    ("100,000 to $250,000", (100000.0, 250000.0)),
    ("$1-2 million", (1000000.0, 2000000.0)),
    ("$500,000 - $1.5 million", (500000.0, 1500000.0)),
    ("at least $50,000", (50000.0, None)), (0, (0.0, 0.0)),
    ("$250K - $100K", (None, None)), ("$-5", (None, None)),
    (float("nan"), (None, None)), (True, (None, None)),
    ("25 awards", (None, None)), (None, (None, None)),
    ("$1M for research and $5M total", (None, None)),
])
def test_currency_ranges(raw: object, expected: tuple[float | None, float | None]) -> None:
    """Amounts preserve exact, ceiling-only, floor-only and range semantics."""
    assert parse_currency_range(raw) == expected


def test_section_splitting_and_administrative_boundary() -> None:
    """A document heading, rather than keyword content, establishes each zone."""
    result = split_sections("Program\nSynopsis\nPublic health research.\nEligibility\nAI compliance.\nII. Program Description\nCausal inference.", title="Program")
    assert result.title == "Program"
    assert result.synopsis == "Public health research.\nCausal inference."
    assert result.boilerplate == "AI compliance."


def test_embedded_eligibility_in_description_is_not_core() -> None:
    """An API HTML description can contain administrative subheadings."""
    result = split_sections("", title="Program", synopsis="Research on wildlife.\nEligibility:\nArtificial intelligence compliance.")
    assert "Artificial intelligence" not in result.synopsis
    assert "Artificial intelligence" in result.boilerplate


def test_explicit_boilerplate_cannot_promote_its_own_headings() -> None:
    """A 'Description' label inside an eligibility field cannot gain core weight."""
    result = split_sections("", title="Program", synopsis="Wildlife studies.", boilerplate="Description:\nArtificial intelligence requirements.")
    assert result.synopsis == "Wildlife studies."
    assert "Artificial intelligence" in result.boilerplate


def test_boilerplate_abstention() -> None:
    """Even 1,000 repeated administrative keywords cannot produce a tag."""
    raw = RawFOA(source_url="https://www.nsf.gov/funding/opportunities/example", title="General program",
                 agency="NSF", description="Studies of migration.", eligibility="Artificial intelligence cybersecurity data sharing. " * 1000)
    record, sections = normalize(raw)
    tags, decisions = tag_sections(sections, load_taxonomy())
    assert tags == []
    assert all(decision["confidence"] <= 0.25 for decision in decisions)
    assert record.tagging_status == "ABSTAINED"


def test_complete_dates_are_deduplicated_and_sorted() -> None:
    """Recurring prose alone does not generate synthetic future deadlines."""
    assert extract_dates("March 3, 2027; November 4, 2026; November 4, 2026; annually") == ["2026-11-04", "2027-03-03"]


def test_missing_identifier_is_stable_and_zero_floor_is_retained() -> None:
    """URL IDs never use timestamps, random state or Python's randomized hash."""
    raw = RawFOA(source_url="https://www.nsf.gov/funding/opportunities/example", title="General program",
                 agency="NSF", description="Migration studies.", award_floor=0, award_ceiling="$50,000")
    first, _ = normalize(raw)
    second, _ = normalize(raw)
    assert first.foa_id == second.foa_id
    assert first.foa_id.startswith("URL-")
    assert (first.award_floor, first.award_ceiling) == (0.0, 50000.0)
