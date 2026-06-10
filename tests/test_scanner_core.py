import unittest
from unittest.mock import patch

import importlib.util
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import scanner


class ScannerCoreTest(unittest.TestCase):
    def test_normalize_url_adds_https(self):
        self.assertEqual(
            scanner.normalize_url("example.com"),
            "https://example.com",
        )

    def test_normalize_url_repairs_scheme_without_slashes(self):
        self.assertEqual(
            scanner.normalize_url("https:www.psu.ac.th"),
            "https://www.psu.ac.th",
        )

    @patch("scanner.parse_html")
    @patch("scanner.check_ssl")
    @patch("scanner.check_headers")
    def test_run_scan_combines_all_modules(self, mock_headers, mock_ssl, mock_html):
        mock_headers.return_value = {"score": 50}
        mock_ssl.return_value = {"valid": True}
        mock_html.return_value = {"total_links": 3}

        result = scanner.run_scan("example.com")

        self.assertEqual(result["url"], "https://example.com")
        self.assertEqual(result["headers"], {"score": 50})
        self.assertEqual(result["ssl"], {"valid": True})
        self.assertEqual(result["html"], {"total_links": 3})
        mock_headers.assert_called_once_with("https://example.com")
        mock_ssl.assert_called_once_with("https://example.com")
        mock_html.assert_called_once_with("https://example.com")

    def test_run_scan_rejects_empty_url(self):
        result = scanner.run_scan(" ")

        self.assertEqual(result["error"], "URL is required")
        self.assertEqual(result["headers"], {})
        self.assertEqual(result["ssl"], {})
        self.assertEqual(result["html"], {})

    def test_phase2_entrypoint_matches_scanner_contract(self):
        spec = importlib.util.spec_from_file_location(
            "ptc_phase2_scanner_entry",
            SRC_DIR / "scanner.py",
        )
        entrypoint = importlib.util.module_from_spec(spec)
        self.assertIsNotNone(spec.loader)
        spec.loader.exec_module(entrypoint)

        with (
            patch.object(entrypoint, "check_headers", return_value={"score": 100}) as mock_headers,
            patch.object(entrypoint, "check_ssl", return_value={"valid": True}) as mock_ssl,
            patch.object(entrypoint, "parse_html", return_value={"total_links": 1}) as mock_html,
        ):
            result = entrypoint.run_scan("example.com")

        self.assertEqual(result["url"], "https://example.com")
        self.assertEqual(result["headers"], {"score": 100})
        self.assertEqual(result["ssl"], {"valid": True})
        self.assertEqual(result["html"], {"total_links": 1})
        mock_headers.assert_called_once_with("https://example.com")
        mock_ssl.assert_called_once_with("https://example.com")
        mock_html.assert_called_once_with("https://example.com")


if __name__ == "__main__":
    unittest.main()
