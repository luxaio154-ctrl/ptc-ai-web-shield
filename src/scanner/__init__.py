"""Public API for the PTC AI Web Shield scanner."""

from .headers import check_headers
from .html_parser import parse_html
from .ssl_check import check_ssl


def normalize_url(url: str) -> str:
    """Add https:// when the user enters only a domain."""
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


__all__ = [
    "check_headers",
    "check_ssl",
    "normalize_url",
    "parse_html",
    "run_scan",
]
