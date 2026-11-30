"""Regressions for the Windows ConnectError that previously hid its real cause."""

import importlib
import socket
import ssl
from pathlib import Path

import httpx
import pytest

from src.diagnostics import describe_error
from src.ingestor import IngestionError, ingest

URL = "https://www.grants.gov/search-results-detail/355678"


@pytest.mark.parametrize("cause", [
    socket.gaierror(11001, "getaddrinfo failed"),
    ssl.SSLCertVerificationError(1, "CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate"),
])
def test_both_api_and_html_network_failures_retain_their_causes(cause: Exception) -> None:
    """A generic HTTPX wrapper must not hide DNS/TLS details or fallback failure."""
    def handle(request: httpx.Request) -> httpx.Response:
        if request.method == "POST":
            raise httpx.ConnectError("connection setup failed", request=request) from cause
        raise httpx.ReadTimeout("HTML fallback timed out", request=request)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        with pytest.raises(IngestionError) as caught:
            ingest(URL, client=client)
    message = str(caught.value)
    assert str(cause) in message
    assert "ConnectError" in message
    assert "HTML fallback timed out" in message
    assert "ReadTimeout" in message


def test_cli_reports_both_causes_and_does_not_export(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    """Reproduce the user's failing live path without depending on a real network."""
    cli = importlib.import_module("main")

    def handle(request: httpx.Request) -> httpx.Response:
        message = "getaddrinfo failed" if request.method == "POST" else "HTML connection refused"
        raise httpx.ConnectError(message, request=request)

    with httpx.Client(transport=httpx.MockTransport(handle)) as client:
        def fail_pipeline(*args: object, **kwargs: object) -> None:
            ingest(URL, client=client)
        monkeypatch.setattr(cli, "run_pipeline", fail_pipeline)
        assert cli.main(["--url", URL, "--out_dir", str(tmp_path)]) == 1
    stderr = capsys.readouterr().err
    assert "getaddrinfo failed" in stderr
    assert "HTML connection refused" in stderr
    assert list(tmp_path.iterdir()) == []


def test_diagnostics_redact_authenticated_proxy_urls() -> None:
    """Helpful connection output must not expose user/password proxy credentials."""
    detail = describe_error(httpx.ProxyError("Cannot connect to http://test-user:fake-password@proxy.example:8080"))
    assert "test-user" not in detail
    assert "fake-password" not in detail
    assert "http://[redacted]@proxy.example:8080" in detail


def test_diagnostics_terminate_on_cyclic_causes() -> None:
    """A malformed exception chain must not hang error reporting."""
    error = ValueError("example")
    error.__cause__ = error
    assert describe_error(error) == "ValueError: example"
