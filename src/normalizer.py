"""Conservative, clock-independent date, currency and structural normalization."""

from __future__ import annotations

import hashlib
import math
import re
from datetime import date, datetime
from typing import Any

from bs4 import BeautifulSoup
from dateutil import parser as date_parser

from src.schema import FOARecord, RawFOA, TextSections

MONTH = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Sept|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)"
DATE_PATTERN = re.compile(
    rf"\b(?:\d{{4}}-\d{{2}}-\d{{2}}|\d{{1,2}}/\d{{1,2}}/\d{{4}}|{MONTH}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}|\d{{1,2}}\s+{MONTH}\.?\s+\d{{4}})\b",
    re.IGNORECASE,
)
MONEY_PATTERN = re.compile(
    r"(?P<dollar>\$)?\s*(?P<number>\d[\d,]*(?:\.\d+)?)\s*"
    r"(?P<scale>billion|million|thousand|[KMB])?(?![\w])",
    re.IGNORECASE,
)
SCALES = {"k": 1e3, "thousand": 1e3, "m": 1e6, "million": 1e6, "b": 1e9, "billion": 1e9}
CORE_HEADING = re.compile(r"^(synopsis(?: of program)?|program synopsis|program description|program objectives|description|objectives|introduction|summary|purpose)$")
BOILER_HEADING = re.compile(
    r"^(eligibility(?: information| rules)?|eligible applicants|additional information on eligibility|who may.*|"
    r".*submission.*|.*application.*|.*instructions.*|.*disclaimer.*|.*legal.*|.*privacy.*|"
    r".*review.*|.*administration.*|.*conditions.*|.*contacts.*|other information|"
    r"budgetary information|award information|funding information|funding details|due dates|.*deadline.*)$"
)


def clean_text(value: Any) -> str:
    """Normalize whitespace while retaining line boundaries and original casing."""
    if value is None:
        return ""
    text = str(value).replace("\r\n", "\n").replace("\r", "\n").replace("\xa0", " ")
    return "\n".join(line for line in (re.sub(r"[^\S\n]+", " ", line).strip() for line in text.split("\n")) if line)


def html_to_text(value: Any) -> str:
    """Decode HTML entities and remove markup from a metadata field."""
    if value is None:
        return ""
    soup = BeautifulSoup(str(value), "lxml")
    for node in soup.select("script, style, noscript"):
        node.decompose()
    return clean_text(soup.get_text("\n", strip=True))


def parse_date(value: Any) -> str | None:
    """Return YYYY-MM-DD or None; never invent a missing year, month or day.

    US slash dates are month-first. An ISO timestamp retains its stated calendar
    date, without timezone conversion. A fixed parser default avoids clock drift.
    """
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    # Grants.gov also publishes YYYY-MM-DD-HH-MM-SS and timezone-suffixed dates.
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2}", text):
        text = text[:10]
    if re.match(r"^\d{4}-\d{2}-\d{2}T", text):
        try:
            return date_parser.isoparse(text).date().isoformat()
        except (ValueError, OverflowError):
            return None
    matches = list(DATE_PATTERN.finditer(text))
    if len(matches) != 1:
        return None
    match = matches[0]
    # Known labels/time tails are okay; arbitrary prose and date ranges are not.
    prefix, suffix = text[:match.start()].strip(), text[match.end():].strip()
    if prefix and not re.fullmatch(r"(?:posted|open(?:ing)? date|close date|closing date|deadline|due date)\s*:", prefix, re.I):
        return None
    if suffix and not re.fullmatch(r"(?:\d{1,2}:\d{2}(?::\d{2})?\s*(?:AM|PM)?\s*(?:[A-Z]{2,4})?)", suffix, re.I):
        return None
    try:
        parsed = date_parser.parse(match.group(), default=datetime(2000, 1, 1), fuzzy=False, dayfirst=False)
        return parsed.date().isoformat()
    except (ValueError, OverflowError):
        return None


def extract_dates(text: str) -> list[str]:
    """Extract distinct complete dates; earliest explicit date sorts first."""
    return sorted({result for match in DATE_PATTERN.finditer(text) if (result := parse_date(match.group()))})


def parse_currency_range(value: Any) -> tuple[float | None, float | None]:
    """Parse exact values, ranges, upper/lower limits and K/M/B suffixes.

    A lone amount means an exact amount. 'Up to' means an unknown floor, not
    zero. Multiple unrelated amounts are ambiguous and yield (None, None).
    """
    if isinstance(value, bool) or value is None:
        return None, None
    if isinstance(value, (int, float)):
        amount = float(value)
        return (amount, amount) if math.isfinite(amount) and amount >= 0 else (None, None)
    if not isinstance(value, str):
        return None, None
    text = value.strip().replace("–", "-").replace("—", "-")
    if not text or re.match(r"^(?:-\s*\$?\s*\d|\$\s*-\s*\d)", text):
        return None, None
    candidates = list(MONEY_PATTERN.finditer(text))
    explicit = {index for index, m in enumerate(candidates) if m.group("dollar") or m.group("scale")}
    included = set(explicit)
    for index, candidate in enumerate(candidates):
        # A currency-marked endpoint can supply units to its adjacent endpoint.
        for other in [index - 1, index + 1]:
            if other in explicit:
                left, right = sorted([index, other])
                if text[candidates[left].end():candidates[right].start()].strip().lower() in {"-", "to"}:
                    included.add(index)
    hits = [m for index, m in enumerate(candidates) if index in included]
    if not hits and re.fullmatch(r"\d[\d,]*(?:\.\d+)?", text):
        return parse_currency_range(float(text.replace(",", "")))
    if not 1 <= len(hits) <= 2:
        return None, None
    # $1-2 million: the first endpoint has an implicit shared unit.
    if len(hits) == 2:
        left, right = hits
        separator = text[left.end():right.start()].strip()
        if separator not in {"-", "to", "TO", "and"}:
            return None, None
        nums = [float(m.group("number").replace(",", "")) for m in hits]
        scales = [SCALES.get((m.group("scale") or "").lower(), 1.0) for m in hits]
        if not left.group("scale") and right.group("scale") and nums[0] < 1000 and "," not in left.group("number"):
            scales[0] = scales[1]
        floor, ceiling = nums[0] * scales[0], nums[1] * scales[1]
        if floor > ceiling or not all(math.isfinite(v) for v in [floor, ceiling]):
            return None, None
        return floor, ceiling
    amount = float(hits[0].group("number").replace(",", "")) * SCALES.get((hits[0].group("scale") or "").lower(), 1.0)
    if not math.isfinite(amount):
        return None, None
    if re.search(r"\b(up to|maximum|ceiling|not exceed|no more than|at most)\b", text, re.I):
        return None, amount
    if re.search(r"\b(at least|minimum|floor|not less than)\b", text, re.I):
        return amount, None
    return amount, amount


def heading_zone(text: str) -> str | None:
    """Classify a short section heading, including numbered NSF headings."""
    key = re.sub(r"^(?:[IVX]+|\d+)[.)]\s*", "", clean_text(text), flags=re.I).strip(" :").lower()
    if CORE_HEADING.fullmatch(key):
        return "synopsis"
    if BOILER_HEADING.fullmatch(key):
        return "boilerplate"
    return None


def _join_unique(parts: list[str]) -> str:
    """Join distinct blocks without duplicating a structured field in raw text."""
    return "\n".join(dict.fromkeys(part for part in (clean_text(p) for p in parts) if part))


def split_sections(raw_text: str, *, title: str = "", synopsis: str = "", boilerplate: str = "") -> TextSections:
    """Split a document by structural headings and optional trusted field hints.

    Unlabelled raw content is conservatively boilerplate. Trusted API/explicit
    HTML description fields may be passed as synopsis. A boilerplate heading
    embedded inside a description switches zone: it cannot inherit core weight.
    """
    core: list[str] = []
    admin: list[str] = []
    normalized_title = clean_text(title)
    for text, initial, locked in [(synopsis, "synopsis", False), (raw_text, "boilerplate", False), (boilerplate, "boilerplate", True)]:
        zone = initial
        chunks: dict[str, list[str]] = {"synopsis": [], "boilerplate": []}
        for line in clean_text(text).splitlines():
            if line == normalized_title:
                continue
            detected = heading_zone(line)
            if len(line) <= 140 and detected and not locked:
                zone = detected
                continue
            # Also recognize compact 'Eligibility: research institutions' labels.
            if ":" in line:
                head, body = line.split(":", 1)
                detected = heading_zone(head)
                if detected and len(head) <= 100 and not locked:
                    zone = detected
                    if body.strip():
                        chunks[zone].append(body.strip())
                    continue
            chunks[zone].append(line)
        core.append("\n".join(chunks["synopsis"]))
        admin.append("\n".join(chunks["boilerplate"]))
    return TextSections(normalized_title, _join_unique(core), _join_unique(admin))


def normalize(raw: RawFOA) -> tuple[FOARecord, TextSections]:
    """Produce an untagged strict record plus canonical tagging zones."""
    sections = split_sections(raw.raw_text, title=raw.title, synopsis=raw.description,
                              boilerplate=_join_unique([raw.boilerplate, raw.eligibility]))
    floor, ceiling = parse_currency_range(raw.award_text)
    if raw.award_floor is not None and raw.award_floor != "":
        floor = parse_currency_range(raw.award_floor)[0]
    if raw.award_ceiling is not None and raw.award_ceiling != "":
        ceiling = parse_currency_range(raw.award_ceiling)[1]
    if floor is not None and ceiling is not None and floor > ceiling:
        raw.warnings.append("Contradictory award bounds were discarded.")
        floor, ceiling = None, None
    opened, closed = parse_date(raw.open_date), parse_date(raw.close_date)
    for name, before, after in [("open_date", raw.open_date, opened), ("close_date", raw.close_date, closed)]:
        if before and after is None:
            raw.warnings.append(f"Unparseable or incomplete {name} was retained as null.")
    if opened and closed and closed < opened:
        raw.warnings.append("Closing date precedes opening date; closing date was discarded.")
        closed = None
    foa_id = clean_text(raw.foa_id) or "URL-" + hashlib.sha256(raw.source_url.encode()).hexdigest()[:16]
    record = FOARecord(foa_id=foa_id, title=sections.title, agency=clean_text(raw.agency),
                       open_date=opened, close_date=closed, eligibility=clean_text(raw.eligibility) or None,
                       description=sections.synopsis, award_floor=floor, award_ceiling=ceiling,
                       source_url=raw.source_url, tags=[], tagging_status="ABSTAINED")
    return record, sections
