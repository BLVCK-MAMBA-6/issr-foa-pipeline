"""Public Grants.gov REST ingestion and explicit, conservative HTML extraction."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urljoin, urlsplit

import httpx
from bs4 import BeautifulSoup, Tag

from src.diagnostics import describe_error
from src.normalizer import clean_text, extract_dates, heading_zone, html_to_text, parse_currency_range
from src.schema import RawFOA
from src.tls import TLSMode, verification_config

FETCH_ENDPOINT = "https://api.grants.gov/v1/api/fetchOpportunity"
SEARCH_ENDPOINT = "https://api.grants.gov/v1/api/search2"
USER_AGENT = "Mozilla/5.0 (compatible; ISSR-FOA-Pipeline/1.0; public funding metadata)"
BLOCKS = {"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "dt", "dd", "tr", "blockquote"}
NSF_ID = re.compile(r"\bNSF\s*[- ]?(\d{2})[- ]?(\d{3})\b", re.I)


class IngestionError(ValueError):
    """A remote response cannot be converted into a trustworthy FOA document."""


def validate_url(url: str) -> str:
    """Return the supported source family; reject unrelated URLs before fetching."""
    parsed = urlsplit(url)
    if parsed.scheme != "https" or parsed.username or parsed.password or parsed.port not in {None, 443}:
        raise IngestionError("Use an HTTPS Grants.gov or NSF URL without credentials or a custom port.")
    host = (parsed.hostname or "").lower()
    for family in ["grants.gov", "nsf.gov"]:
        if host == family or host.endswith("." + family):
            return family
    raise IngestionError("Only Grants.gov and NSF source URLs are supported.")


def opportunity_reference(url: str) -> str:
    """Extract a numeric ID or nonnumeric opportunity number from common URLs."""
    parsed = urlsplit(url)
    query = {key.lower(): values for key, values in parse_qs(parsed.query).items()}
    for key in ["oppid", "opportunityid", "oppnum", "opportunitynumber"]:
        if query.get(key):
            return query[key][0].strip()
    match = re.search(r"/search-results-detail/([^/?#]+)", parsed.path, re.I)
    return unquote(match.group(1)).strip() if match else ""


def _mapping(value: Any) -> dict[str, Any]:
    """Treat absent/incorrect optional mapping values as empty mappings."""
    return value if isinstance(value, dict) else {}


def _first(*values: Any) -> Any:
    """Choose the first populated value without dropping numeric zero."""
    return next((value for value in values if value is not None and value != ""), None)


def _api_data(payload: Any) -> dict[str, Any]:
    """Validate the service envelope; HTTP 200 may still be an API error."""
    if not isinstance(payload, dict) or payload.get("errorcode", 0) not in {0, "0"}:
        raise IngestionError("Grants.gov returned an API error envelope.")
    data = payload.get("data")
    if not isinstance(data, dict) or not data:
        raise IngestionError("Grants.gov returned no opportunity data.")
    return data


def parse_grants_payload(payload: Any, source_url: str, *, expected_id: int | None = None) -> RawFOA:
    """Map documented fetchOpportunity fields, including HTML-rich synopsis text."""
    data = _api_data(payload)
    identifier = _first(data.get("id"), data.get("opportunityId"))
    if expected_id is not None and str(identifier) != str(expected_id):
        raise IngestionError("Grants.gov returned a different opportunity ID.")
    synopsis = _mapping(data.get("synopsis")) or _mapping(data.get("forecast"))
    agency = _mapping(synopsis.get("agencyDetails")) or _mapping(data.get("agencyDetails"))
    title = html_to_text(_first(data.get("opportunityTitle"), data.get("title")))
    description = html_to_text(_first(synopsis.get("synopsisDesc"), synopsis.get("description"), data.get("description")))
    if not title or not description:
        raise IngestionError("Grants.gov payload is missing a title or program description.")
    eligible_types = synopsis.get("applicantTypes", [])
    type_text = "\n".join(html_to_text(item.get("description")) for item in eligible_types if isinstance(item, dict)) if isinstance(eligible_types, list) else ""
    eligibility = "\n".join(filter(None, [type_text, html_to_text(_first(synopsis.get("applicantEligibilityDesc"), synopsis.get("additionalInformationOnEligibility"), synopsis.get("eligibility")))]))
    # Some real records put a person's name in synopsis.agencyName. Prefer the
    # structured agency directory over that free-text contact-like field.
    agency_name = html_to_text(_first(agency.get("agencyName"), _mapping(data.get("agencyDetails")).get("agencyName"),
                                    data.get("agencyName"), data.get("owningAgencyCode"), synopsis.get("agencyName")))
    if not agency_name:
        raise IngestionError("Grants.gov payload is missing an agency.")
    # Keep public data, never the service's optional token envelope, in the digest.
    snapshot = json.dumps({"errorcode": 0, "data": data}, sort_keys=True, ensure_ascii=False).encode()
    return RawFOA(
        source_url=source_url, foa_id=str(_first(data.get("opportunityNumber"), identifier) or ""),
        title=title, agency=agency_name,
        open_date=_first(synopsis.get("postingDateStr"), synopsis.get("postingDate"), data.get("openDate")),
        close_date=_first(synopsis.get("responseDateStr"), synopsis.get("responseDate"), synopsis.get("closeDate"), data.get("closeDate"), data.get("originalDueDate")),
        eligibility=eligibility, description=description,
        award_floor=_first(synopsis.get("awardFloor"), data.get("awardFloor")),
        award_ceiling=_first(synopsis.get("awardCeiling"), data.get("awardCeiling")),
        boilerplate=html_to_text(synopsis.get("responseDateDesc")),
        source_kind="grants_api", resolved_url=FETCH_ENDPOINT, raw_content=snapshot,
    )


def _resolve_reference(client: httpx.Client, reference: str) -> int:
    """Resolve an opportunity number by exact match, never by the first fuzzy hit."""
    if reference.isdecimal():
        return int(reference)
    response = client.post(SEARCH_ENDPOINT, json={"oppNum": reference})
    response.raise_for_status()
    data = _api_data(response.json())
    hits = data.get("oppHits", [])
    ids = {int(str(item["id"])) for item in hits if isinstance(item, dict)
           and str(item.get("number", "")).casefold() == reference.casefold()
           and str(item.get("id", "")).isdecimal()} if isinstance(hits, list) else set()
    if len(ids) != 1:
        raise IngestionError("Opportunity number did not resolve to one exact Grants.gov ID.")
    return ids.pop()


def _document(html: str) -> tuple[BeautifulSoup, Tag]:
    """Find the main document and remove navigation and executable markup."""
    if not html.strip() or html.lstrip().startswith("%PDF"):
        raise IngestionError("Expected nonempty HTML, not an empty response or PDF.")
    soup = BeautifulSoup(html, "lxml")
    for node in soup.select("script, style, noscript, nav, header, footer, aside, form"):
        node.decompose()
    root = soup.select_one("main, article, #main-content, #content") or soup.body or soup
    return soup, root


def _blocks(root: Tag) -> list[tuple[str, int | None]]:
    """Produce nonduplicated semantic text blocks with HTML heading levels."""
    blocks: list[tuple[str, int | None]] = []
    for node in root.find_all(list(BLOCKS)):
        if any(parent is not root and parent.name in BLOCKS for parent in node.parents):
            continue
        text = clean_text(node.get_text(" ", strip=True))
        if text:
            level = int(node.name[1]) if re.fullmatch(r"h[1-6]", node.name) else None
            blocks.append((text, level))
    return blocks


def _key(text: str) -> str:
    """Normalize label punctuation, not the content it identifies."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def _label_value(root: Tag, names: list[str]) -> str:
    """Read explicit definition lists, table labels, then short textual labels."""
    keys = {_key(name) for name in names}
    for node in root.select("dt"):
        if _key(node.get_text(" ", strip=True)) in keys:
            sibling = node.find_next_sibling("dd")
            if sibling:
                return clean_text(sibling.get_text(" ", strip=True))
    for row in root.select("tr"):
        cells = row.find_all(["th", "td"], recursive=False)
        if len(cells) >= 2 and _key(cells[0].get_text(" ", strip=True)) in keys:
            return clean_text(" ".join(cell.get_text(" ", strip=True) for cell in cells[1:]))
    stream = _blocks(root)
    for index, (text, _) in enumerate(stream):
        head, separator, tail = text.partition(":")
        if _key(head) in keys:
            if separator and tail.strip():
                return clean_text(tail)
            if index + 1 < len(stream):
                return stream[index + 1][0]
    return ""


def _named_sections(root: Tag, pattern: str) -> list[str]:
    """Extract content under matching headings/standalone labels, not whole pages."""
    stream = _blocks(root)
    result: list[str] = []
    for index, (text, level) in enumerate(stream):
        heading = re.sub(r"^(?:[IVX]+|\d+)[.)]\s*", "", text, flags=re.I).strip(" :")
        if not re.fullmatch(pattern, heading, re.I):
            continue
        parts: list[str] = []
        for following, next_level in stream[index + 1:]:
            if next_level is not None and (level is None or next_level <= level):
                break
            if level is None and len(following) <= 120 and following.endswith(":"):
                break
            parts.append(following)
        if parts:
            result.append("\n".join(parts))
    return list(dict.fromkeys(result))


def _meta(soup: BeautifulSoup, name: str) -> str:
    """Read a named/property HTML metadata value."""
    node = soup.select_one(f'meta[name="{name}"], meta[property="{name}"]')
    return clean_text(node.get("content", "")) if node else ""


def _award_bounds(texts: list[str]) -> tuple[float | None, float | None]:
    """Infer individual award bounds, excluding total program budgets/counts.

    Multiple tracks are aggregated only as an envelope of explicit bounds.
    A small track ceiling is never misrepresented as an award floor.
    """
    floors: list[float] = []
    ceilings: list[float] = []
    unknown_floor = False
    unknown_ceiling = False
    budget_line = False
    for line in "\n".join(texts).splitlines():
        if re.search(r"anticipated funding amount|total (?:program )?funding|program budget|estimated number of awards", line, re.I):
            budget_line = True
            continue
        if budget_line:
            budget_line = False
            if re.fullmatch(r"[\s$\d,.KMBkmb\-–to]+", line):
                continue
        # Ignore totals even if embedded alongside a legitimate award sentence.
        clauses = re.split(r";|(?<=\.)\s+(?=[A-Z])|\n", line)
        for clause in clauses:
            if re.search(r"total|program budget|anticipated funding amount", clause, re.I):
                continue
            if not re.search(r"per award|award (?:size|amount|floor|ceiling)|up to|maximum|minimum|not exceed|at least", clause, re.I):
                continue
            floor, ceiling = parse_currency_range(clause)
            if floor is None and ceiling is None:
                # Multiple award tracks may be listed in a single paragraph.
                limits = re.finditer(
                    r"(?P<kind>up to|up|maximum(?: of)?|at most|not to exceed|minimum(?: of)?|at least)\s*"
                    r"(?P<amount>\$\s*\d[\d,]*(?:\.\d+)?\s*(?:billion|million|thousand|[KMB])?(?!\w))",
                    clause, re.I,
                )
                for limit in limits:
                    low, high = parse_currency_range(limit.group("kind") + " " + limit.group("amount"))
                    if limit.group("kind").lower() == "up":
                        low = None
                    if low is not None:
                        floors.append(low)
                    if high is not None:
                        ceilings.append(high)
                    unknown_floor |= low is None and high is not None
                    unknown_ceiling |= high is None and low is not None
            if floor is not None:
                floors.append(floor)
            if ceiling is not None:
                ceilings.append(ceiling)
            unknown_floor |= floor is None and ceiling is not None
            unknown_ceiling |= ceiling is None and floor is not None
    return (min(floors) if floors and not unknown_floor else None,
            max(ceilings) if ceilings and not unknown_ceiling else None)


def parse_html(html: str, source_url: str, family: str) -> RawFOA:
    """Parse NSF solicitations/program pages or a server-rendered Grants.gov fallback."""
    soup, root = _document(html)
    text = clean_text(root.get_text("\n", strip=True))
    h1 = root.select_one("h1")
    title = clean_text(h1.get_text(" ", strip=True)) if h1 else _meta(soup, "og:title")
    if family == "grants.gov":
        title = _label_value(root, ["Opportunity Title", "Funding Opportunity Title"]) or title
    core = _named_sections(root, r"synopsis(?: of program)?|program synopsis|program description|program objectives|description|objectives|introduction")
    for selector in [".field--name-field-synopsis", ".field--name-field-description", ".funding-opportunity__synopsis", '[itemprop="description"]']:
        node = root.select_one(selector)
        if node:
            core.append(clean_text(node.get_text("\n", strip=True)))
    if not core:
        fallback = _label_value(root, ["Description", "Program Description", "Synopsis of Program"])
        if fallback or _meta(soup, "description"):
            core.append(fallback or _meta(soup, "description"))
    eligibility = "\n".join(_named_sections(root, r"eligibility(?: information)?|eligible applicants|who may submit proposals"))
    if not eligibility:
        eligibility = _label_value(root, ["Eligibility", "Eligible Applicants", "Additional Information on Eligibility"])
    admin = _named_sections(root, r".*(?:submission|application|instructions|disclaimer|legal|privacy|review|administration|conditions|contacts).*|other information")
    reference = opportunity_reference(source_url)
    foa_id = _label_value(root, ["Funding Opportunity Number", "Opportunity Number", "Solicitation Number"])
    agency = _label_value(root, ["Agency", "Agency Name", "Directorate"])
    if family == "nsf.gov":
        found = NSF_ID.search(text) or NSF_ID.search(source_url)
        foa_id = f"NSF {found.group(1)}-{found.group(2)}" if found else foa_id
        title = NSF_ID.sub("", title, count=1).lstrip(" :-")
        directorates = list(dict.fromkeys(re.findall(r"^Directorate for [^\n]+", text[:10000], re.M)))
        agency = "; ".join(["National Science Foundation", *directorates])
    elif not foa_id:
        foa_id = reference
    open_raw = _label_value(root, ["Posted", "Posted Date", "Posting Date", "Open Date", "Opening Date"])
    close_raw = _label_value(root, ["Closing Date for Applications", "Close Date", "Closing Date", "Application Deadline", "Due Date"])
    if not close_raw:
        stream = _blocks(root)
        # NSF often writes a long 'Full Proposal Deadline(s) (due by ...)' label.
        for index, (line, _) in enumerate(stream):
            if re.match(r"^(?:full proposal (?:deadline|target)|submission window date|due dates)", line, re.I):
                candidates = extract_dates("\n".join(item[0] for item in stream[index:index + 5]))
                if candidates:
                    close_raw = candidates[0]
                    break
    if not close_raw:
        node = root.select_one(".field--name-field-due-dates, .funding-opportunity__due-dates")
        dates = extract_dates(node.get_text(" ", strip=True)) if node else []
        close_raw = dates[0] if dates else ""
    explicit_close_dates = extract_dates(close_raw)
    if explicit_close_dates:
        close_raw = explicit_close_dates[0]
    award_texts = _named_sections(root, r"award information|funding information|funding details")
    floor, ceiling = _award_bounds(award_texts)
    floor_label = _label_value(root, ["Award Floor", "Minimum Award Amount"])
    ceiling_label = _label_value(root, ["Award Ceiling", "Maximum Award Amount"])
    description = "\n".join(dict.fromkeys(filter(None, core)))
    if family == "grants.gov" and _key(title) in {"grants gov", "search grants", "search results", "opportunity details"}:
        raise IngestionError("Grants.gov HTML is a generic search/application shell.")
    if not title or not description or not agency:
        raise IngestionError("HTML lacks a usable title, agency or labelled description (possibly a JS shell or blocked page).")
    warnings = ["HTML extraction is heuristic; missing or ambiguous metadata remains null."]
    if family == "nsf.gov" and close_raw:
        warnings.append("close_date is the earliest explicit date in the first applicable due-date block; recurring rules are not expanded.")
    return RawFOA(source_url=source_url, foa_id=foa_id, title=title, agency=agency,
                  open_date=open_raw, close_date=close_raw, eligibility=eligibility,
                  description=description, boilerplate="\n".join(admin),
                  award_floor=floor_label if floor_label else floor,
                  award_ceiling=ceiling_label if ceiling_label else ceiling,
                  warnings=warnings, source_kind="html", resolved_url=source_url,
                  raw_content=html.encode("utf-8"))


def _get_html(client: httpx.Client, url: str) -> httpx.Response:
    """Fetch HTML with bounded redirects/timeouts, rejecting empty/blocked responses."""
    response = client.get(url)
    response.raise_for_status()
    validate_url(str(response.url))
    if not response.text.strip() or "application/pdf" in response.headers.get("content-type", ""):
        raise IngestionError("Source returned empty/non-HTML content. Try a saved HTML snapshot.")
    return response


def _nsf_solicitation_link(html: str, base_url: str) -> str | None:
    """Follow at most one explicitly linked NSF HTML solicitation from a program page."""
    soup = BeautifulSoup(html, "lxml")
    for anchor in soup.select('a[href]'):
        target = urljoin(base_url, str(anchor.get("href", "")))
        if re.search(r"/nsf\d{2}-?\d{3}/solicitation(?:[?#]|$)", target, re.I):
            if validate_url(target) == "nsf.gov":
                return target
    return None


def _new_client(timeout: float, *, tls_trust: TLSMode = "system", ca_bundle: Path | None = None) -> httpx.Client:
    """Honor standard proxies without requiring an unused SOCKS dependency.

    httpx eagerly imports SOCKS support for ALL_PROXY even when HTTPS_PROXY
    overrides it. When an explicit HTTP(S) HTTPS_PROXY exists, use that proxy
    directly. A genuinely required SOCKS proxy produces an actionable error.
    """
    options = {"timeout": timeout, "follow_redirects": True, "max_redirects": 5,
               "headers": {"User-Agent": USER_AGENT, "Accept": "text/html, application/json"},
               "verify": verification_config(tls_trust, ca_bundle)}
    try:
        return httpx.Client(**options)
    except ImportError as error:
        proxy = os.environ.get("https_proxy") or os.environ.get("HTTPS_PROXY")
        if proxy and urlsplit(proxy).scheme in {"http", "https"}:
            return httpx.Client(**options, proxy=proxy, trust_env=False)
        raise IngestionError("A SOCKS proxy is configured, but SOCKS extras are outside this project's dependencies. Use an HTTP(S) proxy or unset ALL_PROXY.") from error


def ingest(url: str, *, client: httpx.Client | None = None, input_file: Path | None = None,
           timeout: float = 25.0, tls_trust: TLSMode = "system", ca_bundle: Path | None = None) -> RawFOA:
    """Ingest one supported URL, or replay a local API JSON/HTML snapshot offline.

    An injected httpx.Client enables MockTransport tests without network access.
    No API keys, browser automation, authentication or ML dependencies are needed.
    """
    family = validate_url(url)
    if input_file is not None:
        content = input_file.read_text(encoding="utf-8")
        if family == "grants.gov" and input_file.suffix.lower() == ".json":
            reference = opportunity_reference(url)
            return parse_grants_payload(json.loads(content), url, expected_id=int(reference) if reference.isdecimal() else None)
        return parse_html(content, url, family)
    if client is None:
        with _new_client(timeout, tls_trust=tls_trust, ca_bundle=ca_bundle) as owned:
            return ingest(url, client=owned)
    if family == "grants.gov":
        reference = opportunity_reference(url)
        api_error = "No opportunity identifier was present in the URL."
        if reference:
            try:
                identifier = _resolve_reference(client, reference)
                response = client.post(FETCH_ENDPOINT, json={"opportunityId": identifier})
                response.raise_for_status()
                return parse_grants_payload(response.json(), url, expected_id=identifier)
            except (httpx.HTTPError, ValueError, TypeError, KeyError) as error:
                api_error = f"Grants.gov API failed ({describe_error(error)}); HTML fallback was attempted."
        try:
            response = _get_html(client, url)
            raw = parse_html(response.text, url, family)
            raw.resolved_url = str(response.url)
            raw.warnings.insert(0, api_error)
            return raw
        except (httpx.HTTPError, ValueError) as error:
            raise IngestionError(api_error + f" No usable HTML fallback was available ({describe_error(error)}).") from error
    response = _get_html(client, url)
    target = _nsf_solicitation_link(response.text, str(response.url))
    followup_warning = ""
    if target and target != str(response.url):
        try:
            response = _get_html(client, target)
        except (httpx.HTTPError, ValueError) as error:
            followup_warning = f"Linked solicitation was unavailable ({describe_error(error)}); parsed the original NSF page."
    raw = parse_html(response.text, url, family)
    raw.resolved_url = str(response.url)
    if followup_warning:
        raw.warnings.insert(0, followup_warning)
    return raw
