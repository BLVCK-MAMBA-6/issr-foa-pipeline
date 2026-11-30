"""Verified TLS configuration and CLI plumbing; no public network access."""

import importlib
import json
import ssl
from pathlib import Path

import httpx
import pytest

from main import main
from src.tls import verification_config

ROOT = Path(__file__).resolve().parents[1]
URL = "https://www.grants.gov/search-results-detail/355678"


@pytest.fixture
def ca_bundle(tmp_path: Path) -> Path:
    """Copy one already trusted public CA to a temporary PEM bundle, without keys."""
    roots = ssl.create_default_context().get_ca_certs(binary_form=True)
    if not roots:
        pytest.skip("No system CA certificates available in this environment")
    path = tmp_path / "trusted-ca.pem"
    path.write_text(ssl.DER_cert_to_PEM_cert(roots[0]), encoding="ascii")
    return path


@pytest.mark.parametrize("mode", ["system", "httpx"])
def test_both_trust_modes_require_valid_chain_and_hostname(mode: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Selecting a different root source must never turn off verification."""
    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    monkeypatch.delenv("SSL_CERT_DIR", raising=False)
    context = verification_config(mode)
    assert context.verify_mode == ssl.CERT_REQUIRED
    assert context.check_hostname is True
    assert context.cert_store_stats()["x509_ca"] > 0


def test_httpx_mode_honors_explicit_environment_bundle(ca_bundle: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The selected roots survive Client's SOCKS-to-HTTPS proxy routing fallback."""
    monkeypatch.setenv("SSL_CERT_FILE", str(ca_bundle))
    context = verification_config("httpx")
    assert context.cert_store_stats()["x509_ca"] == 1
    assert context.verify_mode == ssl.CERT_REQUIRED


def test_explicit_bundle_takes_precedence_over_environment(ca_bundle: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """An explicit CA path is authoritative even when the environment is stale."""
    monkeypatch.setenv("SSL_CERT_FILE", "missing-environment-ca.pem")
    context = verification_config("system", ca_bundle)
    assert context.cert_store_stats()["x509_ca"] == 1
    assert context.check_hostname is True
    assert context.verify_mode == ssl.CERT_REQUIRED


@pytest.mark.parametrize("kind", ["missing", "malformed"])
def test_invalid_bundle_fails_before_fetch_or_export(kind: str, tmp_path: Path,
                                                     capsys: pytest.CaptureFixture[str]) -> None:
    """A bad explicit trust source must not silently fall back to other roots."""
    path = tmp_path / "ca.pem"
    if kind == "malformed":
        path.write_text("not a PEM certificate", encoding="utf-8")
    output = tmp_path / "out"
    assert main(["--url", URL, "--out_dir", str(output), "--ca_bundle", str(path)]) == 1
    assert "Cannot load CA bundle" in capsys.readouterr().err
    assert not output.exists()


@pytest.mark.parametrize("mode", ["system", "httpx", "explicit"])
def test_cli_threads_trust_configuration_to_real_client(mode: str, ca_bundle: Path, tmp_path: Path,
                                                        monkeypatch: pytest.MonkeyPatch) -> None:
    """Exercise CLI -> pipeline -> ingestion -> HTTPX construction and export."""
    ingestor = importlib.import_module("src.ingestor")
    original_client = httpx.Client
    contexts: list[ssl.SSLContext] = []
    fixture = json.loads((ROOT / "tests/fixtures/grants_api.json").read_text())

    def factory(**kwargs: object) -> httpx.Client:
        contexts.append(kwargs["verify"])
        # Make HTTPX construction independent of the machine's proxy setup.
        kwargs["trust_env"] = False
        kwargs["transport"] = httpx.MockTransport(lambda request: httpx.Response(200, json=fixture))
        return original_client(**kwargs)

    monkeypatch.delenv("SSL_CERT_FILE", raising=False)
    monkeypatch.delenv("SSL_CERT_DIR", raising=False)
    monkeypatch.setattr(ingestor.httpx, "Client", factory)
    flags = ["--ca_bundle", str(ca_bundle)] if mode == "explicit" else ["--tls_trust", mode]
    assert main(["--url", URL, "--out_dir", str(tmp_path / "out"), *flags]) == 0
    assert len(contexts) == 1
    assert contexts[0].verify_mode == ssl.CERT_REQUIRED
    assert contexts[0].check_hostname is True
    if mode == "explicit":
        assert contexts[0].cert_store_stats()["x509_ca"] == 1
    record = json.loads((tmp_path / "out/foa.json").read_text())
    assert record["tagging_status"] == "TAGGED"
    assert len(record["tags"]) == 9


def test_conflicting_trust_flags_are_rejected(tmp_path: Path) -> None:
    """Do not make the caller guess which of two explicit policies won."""
    with pytest.raises(SystemExit) as caught:
        main(["--url", URL, "--out_dir", str(tmp_path), "--tls_trust", "httpx", "--ca_bundle", "ca.pem"])
    assert caught.value.code == 2


def test_offline_replay_does_not_require_ca_file(tmp_path: Path) -> None:
    """Offline replay performs no TLS work, even when a CA flag is provided."""
    assert main(["--url", URL, "--out_dir", str(tmp_path / "out"),
                 "--input_file", str(ROOT / "tests/fixtures/grants_api.json"),
                 "--ca_bundle", str(tmp_path / "missing.pem")]) == 0


def test_proxy_fallback_preserves_selected_ca_roots(ca_bundle: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Disabling environment proxy discovery must not discard selected CA roots."""
    ingestor = importlib.import_module("src.ingestor")
    original_client = httpx.Client
    attempts: list[dict] = []
    monkeypatch.setenv("SSL_CERT_FILE", str(ca_bundle))
    monkeypatch.delenv("https_proxy", raising=False)
    monkeypatch.setenv("HTTPS_PROXY", "http://proxy.example:8080")

    def factory(**kwargs: object) -> httpx.Client:
        attempts.append(kwargs)
        if len(attempts) == 1:
            raise ImportError("SOCKS extra is unavailable")
        return original_client(**kwargs)

    monkeypatch.setattr(ingestor.httpx, "Client", factory)
    with ingestor._new_client(25, tls_trust="httpx"):
        pass
    assert attempts[1]["trust_env"] is False
    assert attempts[1]["verify"] is attempts[0]["verify"]
    assert attempts[1]["verify"].cert_store_stats()["x509_ca"] == 1
    assert attempts[1]["verify"].verify_mode == ssl.CERT_REQUIRED
