"""
Tests for crawl.py

Run: python -m pytest tests/test_crawl.py -v
"""

import json
import sys
import os
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "agent-readiness", "scripts"))

from crawl import (
    normalize_url,
    classify_page_type,
    clean_text,
    extract_headings,
    extract_json_ld,
    extract_meta,
)
from bs4 import BeautifulSoup


class TestNormalizeUrl(unittest.TestCase):
    def test_absolute_url_same_domain(self):
        result = normalize_url("https://example.com/pricing", "https://example.com")
        self.assertEqual(result, "https://example.com/pricing")

    def test_relative_url(self):
        result = normalize_url("/pricing", "https://example.com")
        self.assertEqual(result, "https://example.com/pricing")

    def test_external_url_excluded(self):
        result = normalize_url("https://other.com/page", "https://example.com")
        self.assertIsNone(result)

    def test_fragment_stripped(self):
        result = normalize_url("https://example.com/pricing#plans", "https://example.com")
        self.assertEqual(result, "https://example.com/pricing")

    def test_mailto_excluded(self):
        result = normalize_url("mailto:hello@example.com", "https://example.com")
        # normalize_url returns None for external or malformed URLs
        # mailto results in netloc="" which won't match base domain
        self.assertIsNone(result)


class TestClassifyPageType(unittest.TestCase):
    def test_pricing_page(self):
        self.assertEqual(classify_page_type("https://example.com/pricing"), "pricing")

    def test_plans_page(self):
        self.assertEqual(classify_page_type("https://example.com/plans"), "pricing")

    def test_docs_page(self):
        self.assertEqual(classify_page_type("https://example.com/docs/getting-started"), "docs")

    def test_faq_page(self):
        self.assertEqual(classify_page_type("https://example.com/faq"), "faq")

    def test_about_page(self):
        self.assertEqual(classify_page_type("https://example.com/about"), "about")

    def test_comparison_page(self):
        self.assertEqual(classify_page_type("https://example.com/compare/competitor"), "comparison")

    def test_homepage(self):
        self.assertEqual(classify_page_type("https://example.com/"), "homepage")

    def test_unknown_page(self):
        self.assertEqual(classify_page_type("https://example.com/some-random-page"), "content")

    def test_features_page(self):
        self.assertEqual(classify_page_type("https://example.com/features"), "features")

    def test_api_page(self):
        self.assertEqual(classify_page_type("https://example.com/api"), "api")


class TestCleanText(unittest.TestCase):
    def test_removes_script_tags(self):
        html = "<html><body><script>alert('x')</script><p>Hello world</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        text = clean_text(soup)
        self.assertNotIn("alert", text)
        self.assertIn("Hello world", text)

    def test_removes_nav_tags(self):
        html = "<html><body><nav>Navigation</nav><main>Content</main></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        text = clean_text(soup)
        self.assertNotIn("Navigation", text)
        self.assertIn("Content", text)

    def test_truncates_long_content(self):
        long_content = "word " * 5000
        html = f"<html><body><p>{long_content}</p></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        text = clean_text(soup)
        self.assertLessEqual(len(text), 10100)  # 10000 char limit + small buffer


class TestExtractHeadings(unittest.TestCase):
    def test_extracts_h1_h2_h3(self):
        html = """
        <html><body>
            <h1>Main Title</h1>
            <h2>Section One</h2>
            <h3>Subsection</h3>
            <h4>Not included</h4>
        </body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        headings = extract_headings(soup)
        self.assertEqual(len(headings), 3)
        self.assertEqual(headings[0], {"level": "h1", "text": "Main Title"})
        self.assertEqual(headings[1], {"level": "h2", "text": "Section One"})
        self.assertEqual(headings[2], {"level": "h3", "text": "Subsection"})

    def test_skips_empty_headings(self):
        html = "<html><body><h1>  </h1><h2>Real Heading</h2></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        headings = extract_headings(soup)
        self.assertEqual(len(headings), 1)
        self.assertEqual(headings[0]["text"], "Real Heading")


class TestExtractJsonLd(unittest.TestCase):
    def test_extracts_valid_json_ld(self):
        html = """
        <html><head>
            <script type="application/ld+json">
                {"@type": "Organization", "name": "Example Corp"}
            </script>
        </head><body></body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        items = extract_json_ld(soup)
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["@type"], "Organization")
        self.assertEqual(items[0]["name"], "Example Corp")

    def test_handles_invalid_json(self):
        html = """
        <html><head>
            <script type="application/ld+json">not valid json {{{</script>
        </head><body></body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        items = extract_json_ld(soup)
        self.assertEqual(items, [])

    def test_extracts_multiple_json_ld(self):
        html = """
        <html><head>
            <script type="application/ld+json">{"@type": "Organization"}</script>
            <script type="application/ld+json">{"@type": "FAQPage"}</script>
        </head><body></body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        items = extract_json_ld(soup)
        self.assertEqual(len(items), 2)


class TestExtractMeta(unittest.TestCase):
    def test_extracts_title(self):
        html = "<html><head><title>My Product — The Best Tool</title></head><body></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        title, desc = extract_meta(soup, "https://example.com")
        self.assertEqual(title, "My Product — The Best Tool")

    def test_extracts_meta_description(self):
        html = """
        <html><head>
            <meta name="description" content="The best tool for marketing teams.">
        </head><body></body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        title, desc = extract_meta(soup, "https://example.com")
        self.assertEqual(desc, "The best tool for marketing teams.")

    def test_falls_back_to_og_description(self):
        html = """
        <html><head>
            <meta property="og:description" content="OG Description">
        </head><body></body></html>
        """
        soup = BeautifulSoup(html, "html.parser")
        title, desc = extract_meta(soup, "https://example.com")
        self.assertEqual(desc, "OG Description")

    def test_empty_when_no_meta(self):
        html = "<html><head></head><body></body></html>"
        soup = BeautifulSoup(html, "html.parser")
        title, desc = extract_meta(soup, "https://example.com")
        self.assertEqual(title, "")
        self.assertEqual(desc, "")


if __name__ == "__main__":
    unittest.main()
