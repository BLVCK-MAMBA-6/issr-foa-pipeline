"""Bounded error descriptions that retain network causes without proxy credentials."""

from __future__ import annotations

import re

_URL_CREDENTIALS = re.compile(r"\b(https?|socks5h?)://[^\s/@]+@", re.IGNORECASE)


def describe_error(error: BaseException) -> str:
    """Describe an exception and up to three underlying causes, without tracebacks.

    HTTPX can wrap socket or TLS failures. Keeping only the outer exception
    name loses the information needed to distinguish those failures. Do not
    print environment variables, HTTP bodies or authenticated proxy URLs.
    """
    details: list[str] = []
    seen_errors: set[int] = set()
    seen_messages: set[str] = set()
    current: BaseException | None = error
    while current is not None and len(seen_errors) < 4 and id(current) not in seen_errors:
        seen_errors.add(id(current))
        message = " ".join(str(current).split())
        message = _URL_CREDENTIALS.sub(r"\1://[redacted]@", message)
        if message not in seen_messages:
            seen_messages.add(message)
            details.append(f"{type(current).__name__}: {message[:1200]}" if message else type(current).__name__)
        current = current.__cause__ or (None if current.__suppress_context__ else current.__context__)
    return " <- ".join(details)
