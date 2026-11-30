"""Explicit TLS trust configuration; certificate and hostname checks stay enabled."""

from __future__ import annotations

import ssl
from pathlib import Path
from typing import Literal

import httpx

TLSMode = Literal["system", "httpx"]


def verification_config(tls_trust: TLSMode = "system", ca_bundle: Path | None = None) -> ssl.SSLContext:
    """Select Python's system roots, HTTPX defaults, or an explicit PEM CA bundle.

    HTTPX's exported SSL-context factory resolves its own bundled roots and
    SSL_CERT_FILE/SSL_CERT_DIR. An explicit bundle takes precedence as the trust
    source, rather than silently falling back if it is invalid or missing.
    """
    if tls_trust not in {"system", "httpx"}:
        raise ValueError("tls_trust must be 'system' or 'httpx'")
    if ca_bundle is not None:
        try:
            return ssl.create_default_context(cafile=str(ca_bundle))
        except (OSError, ValueError) as error:
            raise ValueError(f"Cannot load CA bundle {ca_bundle}: {error}") from error
    # Resolve before constructing Client, so the explicit-HTTPS-proxy fallback
    # retains these roots even though it must set trust_env=False for routing.
    return httpx.create_ssl_context() if tls_trust == "httpx" else ssl.create_default_context()
