"""Offline network-contract tests using httpx.MockTransport, never live services."""

import json
from pathlib import Path

import httpx
import pytest

from src.ingestor import FETCH_ENDPOINT, SEARCH_ENDPOINT, IngestionError, ingest, opportunity_reference
from src.normalizer import normalize

FIXTURES = Path(__file__).parent / "fixtures"
GRANTS_URL = "https://www.grants.gov/search-results-detail/355678"
NSF_URL = "https://www.nsf.gov/funding/opportunities/synthetic/nsf26-999/solicitation"


def payload() -> dict:
    """Load a synthetic response matching the documented public service shape."""
    return json.loads((FIXTURES / "grants_api.json").read_text())


@pytest.mark.parametrize(("url", "reference"), [
    (GRANTS_URL, "355678"),
    ("https://www.grants.gov/web/grants/view-opportunity.html?oppId=355678", "355678"),
    ("https://www.grants.gov/search?opportunityId=355678", "355678"),
    ("https://www.grants.gov/search?oppNum=HHS-2026-001", "HHS-2026-001"),
])
def test_reference_formats(url: str, reference: str) -> None:
    """Both numeric IDs and human-readable opportunity numbers are supported."""
    assert opportunity_reference(url) == reference


def test_numeric_reference_posts_integer_and_no_authorization() -> None:
    """The CLI must use fetchOpportunity with the exact unauthenticated JSON body."""
    requests: list[httpx.Request] = []

    def handle(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        assert request.method == "POST"
        assert str(request.url) == FETCH_ENDPOINT
        assert json.loads(request.content) == {"opportunityId": 355678}
        assert "authorization" not in request.headers
        return httpx.Response(200, json=payload())

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        raw = ingest(GRANTS_URL, client=client)
    record, _ = normalize(raw)
    assert len(requests) == 1
    assert record.foa_id == "SYNTHETIC-ISSR-2026-001"
    assert record.open_date == "2026-01-15"
    assert record.close_date == "2026-03-31"
    assert record.award_ceiling == 1500000


def test_opportunity_number_is_resolved_by_exact_match() -> None:
    """A fuzzy first hit is ignored in favor of the requested opportunity number."""
    calls: list[str] = []

    def handle(request: httpx.Request) -> httpx.Response:
        calls.append(str(request.url))
        if str(request.url) == SEARCH_ENDPOINT:
            assert json.loads(request.content) == {"oppNum": "SYNTHETIC-ISSR-2026-001"}
            return httpx.Response(200, json={"errorcode": 0, "data": {"oppHits": [
                {"id": "42", "number": "WRONG"},
                {"id": "355678", "number": "SYNTHETIC-ISSR-2026-001"},
            ]}})
        return httpx.Response(200, json=payload())

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        raw = ingest("https://www.grants.gov/search?oppNum=SYNTHETIC-ISSR-2026-001", client=client)
    assert raw.source_kind == "grants_api"
    assert calls == [SEARCH_ENDPOINT, FETCH_ENDPOINT]


def test_structured_agency_is_preferred_to_contact_like_synopsis_field() -> None:
    """A real Grants.gov record exposed a person's name in synopsis.agencyName."""
    from src.ingestor import parse_grants_payload

    data = payload()
    data["data"]["agencyDetails"] = {"agencyName": "NASA Johnson Space Center"}
    data["data"]["synopsis"]["agencyName"] = "Example Person, Senior Scientist"
    assert parse_grants_payload(data, GRANTS_URL).agency == "NASA Johnson Space Center"


def test_ambiguous_opportunity_number_is_not_silently_resolved() -> None:
    """Two exact-number hits cannot be resolved just by taking the first record."""
    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            assert str(request.url) == SEARCH_ENDPOINT
            return httpx.Response(200, json={"errorcode": 0, "data": {"oppHits": [
                {"id": "1", "number": "SAME"}, {"id": "2", "number": "SAME"}]}})
        return httpx.Response(200, text="<h1>Grants.gov</h1>")

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(IngestionError, match="No usable HTML"):
            ingest("https://www.grants.gov/search?oppNum=SAME", client=client)


@pytest.mark.parametrize("failure", ["http", "envelope", "invalid_json", "wrong_id"])
def test_api_failures_fall_back_to_structured_html(failure: str) -> None:
    """Transport, envelope, JSON and ID errors all permit a bounded HTML fallback."""
    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            if failure == "http":
                return httpx.Response(503)
            if failure == "envelope":
                return httpx.Response(200, json={"errorcode": 1, "msg": "unavailable"})
            if failure == "invalid_json":
                return httpx.Response(200, text="not json")
            data = payload()
            data["data"]["id"] = 1
            return httpx.Response(200, json=data)
        return httpx.Response(200, text=(FIXTURES / "grants_fallback.html").read_text())

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        raw = ingest(GRANTS_URL, client=client)
    record, _ = normalize(raw)
    assert record.title == "Climate Change and Rural Communities"
    assert record.award_floor == 100000
    assert raw.warnings[0].startswith("Grants.gov API failed")


def test_api_failure_plus_javascript_shell_is_an_error() -> None:
    """A generic app shell must not be exported as if it were a valid opportunity."""
    def handle(request: httpx.Request) -> httpx.Response:
        return httpx.Response(503) if request.method == "POST" else httpx.Response(200, text="<h1>Grants.gov</h1><div id='app'></div>")
    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(IngestionError, match="No usable HTML"):
            ingest(GRANTS_URL, client=client)


def test_nsf_sections_do_not_treat_total_budget_as_per_award() -> None:
    """Program-wide $60–100M is excluded; individual-track bounds are retained."""
    raw = ingest(NSF_URL, input_file=FIXTURES / "nsf_solicitation.html")
    record, sections = normalize(raw)
    assert record.foa_id == "NSF 26-999"
    assert record.open_date == "2026-01-15"
    assert record.close_date == "2026-11-04"
    # The planning track has no stated minimum: another track's lower bound
    # cannot establish a global floor for the entire program.
    assert record.award_floor is None
    assert record.award_ceiling == 1500000
    assert "Directorate for Social" in record.agency
    assert "causal inference" in sections.synopsis
    assert "cybersecurity" not in sections.synopsis
    assert "cybersecurity" in sections.boilerplate
    assert "site navigation" not in str(sections)


def test_nsf_multiple_maxima_do_not_invent_a_floor() -> None:
    """A $200K track maximum is not the lower bound of a $5M flagship award."""
    from src.ingestor import parse_html

    html = "<main><h1>NSF 26-999: General research</h1><h2>Synopsis</h2><p>Studies migration.</p><h2>Award Information</h2><p>The program anticipates awards of up to $2,000,000, flagship awards of up $5M and planning grants up to $200,000.</p><p>Anticipated Funding Amount: $60,000,000 to $100,000,000</p></main>"
    record, _ = normalize(parse_html(html, NSF_URL, "nsf.gov"))
    assert record.award_floor is None
    assert record.award_ceiling == 5000000


def test_nsf_single_explicit_range_keeps_both_bounds() -> None:
    """A single unambiguous per-award range retains its lower and upper bounds."""
    from src.ingestor import parse_html

    html = "<main><h1>NSF 26-999: Research</h1><h2>Synopsis</h2><p>Studies migration.</p><h2>Award Information</h2><p>Award amounts are $100K - $250K per award.</p></main>"
    record, _ = normalize(parse_html(html, NSF_URL, "nsf.gov"))
    assert (record.award_floor, record.award_ceiling) == (100000, 250000)


def test_nsf_program_follows_one_link_to_html_solicitation() -> None:
    """The original user URL remains the source; the audit records the resolved URL."""
    seen: list[str] = []
    landing = "https://www.nsf.gov/funding/opportunities/synthetic"

    def handle(request: httpx.Request) -> httpx.Response:
        seen.append(str(request.url))
        if str(request.url) == landing:
            return httpx.Response(200, text=f'<a href="{NSF_URL}">Read solicitation</a>')
        return httpx.Response(200, text=(FIXTURES / "nsf_solicitation.html").read_text())

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        raw = ingest(landing, client=client)
    assert seen == [landing, NSF_URL]
    assert raw.source_url == landing
    assert raw.resolved_url == NSF_URL


@pytest.mark.parametrize("url", ["http://www.nsf.gov/", "https://nsf.gov.example.com/", "https://example.com/", "https://user:pass@nsf.gov/", "https://nsf.gov:444/"])
def test_unsupported_urls_are_rejected_before_network(url: str) -> None:
    """Host matching must use domain boundaries rather than substring tests."""
    def handle(request: httpx.Request) -> httpx.Response:
        pytest.fail("Invalid URL reached the network")
    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(IngestionError):
            ingest(url, client=client)


def test_empty_nsf_response_is_not_success() -> None:
    """An HTTP 202 empty body must not produce an invented FOA."""
    with httpx.Client(transport=httpx.MockTransport(lambda request: httpx.Response(202, text=""))) as client:
        with pytest.raises(IngestionError, match="empty"):
            ingest(NSF_URL, client=client)
