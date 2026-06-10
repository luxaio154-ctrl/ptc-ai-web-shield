"""Phase 2 scanner entrypoint.

Run this file from the ``src`` directory with ``python scanner.py`` to test the
scanner core exactly as described in the Phase 2 guide.
"""

import json
import sys

from scanner.headers import check_headers
from scanner.html_parser import parse_html
from scanner.ssl_check import check_ssl


def normalize_url(url: str) -> str:
    """Add a scheme when the user enters only a domain."""
    normalized = url.strip()
    if not normalized:
        return ""
    if normalized.startswith(("http://", "https://")):
        return normalized
    if normalized.startswith("http:"):
        return "http://" + normalized.removeprefix("http:").lstrip("/")
    if normalized.startswith("https:"):
        return "https://" + normalized.removeprefix("https:").lstrip("/")
    return "https://" + normalized


def run_scan(url: str) -> dict:
    """Run all scanner modules and return one combined result dict."""
    normalized_url = normalize_url(url)
    if not normalized_url:
        return {
            "url": normalized_url,
            "headers": {},
            "ssl": {},
            "html": {},
            "error": "URL is required",
        }

    headers_data = check_headers(normalized_url)
    ssl_data = check_ssl(normalized_url)
    html_data = parse_html(normalized_url)

    return {
        "url": normalized_url,
        "headers": headers_data,
        "ssl": ssl_data,
        "html": html_data,
    }


def _enable_utf8_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")


if __name__ == "__main__":
    _enable_utf8_stdout()
    test_url = sys.argv[1] if len(sys.argv) > 1 else "https://www.google.com"
    print(f"กำลังสแกน: {test_url}")
    result = run_scan(test_url)
    print(json.dumps(result, indent=2, ensure_ascii=False))
