"""
Tests for extract.py

Run: python -m pytest tests/test_extract.py -v
"""

import json
import sys
import os
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "agent-readiness", "scripts"))

from extract import (
    extract_organization,
    extract_product_schema,
    extract_faq_schema,
    extract_software_app_schema,
    extract_prices_from_text,
    detect_free_plan,
    extract_features_heuristic,
    extract,
)


class TestExtractOrganization(unittest.TestCase):
    def test_extracts_organization(self):
        items = [
            {"@type": "Organization", "name": "Acme Corp", "description": "We build tools"}
        ]
        result = extract_organization(items)
        self.assertIsNotNone(result)
        self.assertEqual(result["name"], "Acme Corp")

    def test_returns_none_when_missing(self):
        items = [{"@type": "Product", "name": "Thing"}]
        result = extract_organization(items)
        self.assertIsNone(result)

    def test_handles_empty_list(self):
        result = extract_organization([])
        self.assertIsNone(result)

    def test_handles_local_business(self):
        items = [{"@type": "LocalBusiness", "name": "Shop"}]
        # LocalBusiness doesn't contain "Organization" — should return None
        result = extract_organization(items)
        self.assertIsNone(result)


class TestExtractProductSchema(unittest.TestCase):
    def test_extracts_product(self):
        items = [
            {
                "@type": "Product",
                "name": "Pro Plan",
                "description": "For teams",
                "offers": {"@type": "Offer", "price": "49", "priceCurrency": "USD"}
            }
        ]
        result = extract_product_schema(items)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "Pro Plan")

    def test_extracts_multiple_products(self):
        items = [
            {"@type": "Product", "name": "Basic"},
            {"@type": "Product", "name": "Pro"},
        ]
        result = extract_product_schema(items)
        self.assertEqual(len(result), 2)

    def test_returns_empty_when_none(self):
        items = [{"@type": "Organization", "name": "Corp"}]
        result = extract_product_schema(items)
        self.assertEqual(result, [])


class TestExtractFaqSchema(unittest.TestCase):
    def test_extracts_faq(self):
        items = [
            {
                "@type": "FAQPage",
                "mainEntity": [
                    {
                        "@type": "Question",
                        "name": "How much does it cost?",
                        "acceptedAnswer": {
                            "@type": "Answer",
                            "text": "Plans start at $29/month."
                        }
                    }
                ]
            }
        ]
        result = extract_faq_schema(items)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["question"], "How much does it cost?")
        self.assertEqual(result[0]["answer"], "Plans start at $29/month.")

    def test_handles_empty_faq(self):
        items = [{"@type": "FAQPage", "mainEntity": []}]
        result = extract_faq_schema(items)
        self.assertEqual(result, [])

    def test_returns_empty_when_no_faq(self):
        items = [{"@type": "Organization"}]
        result = extract_faq_schema(items)
        self.assertEqual(result, [])


class TestExtractPrices(unittest.TestCase):
    def test_extracts_dollar_price(self):
        text = "Pro Plan\n$29/month\nFor teams"
        prices = extract_prices_from_text(text, "https://example.com/pricing")
        self.assertTrue(any("29" in str(p["amounts"]) for p in prices))

    def test_extracts_free_mention(self):
        text = "Start for free\nNo credit card required"
        self.assertTrue(detect_free_plan(text))

    def test_no_free_plan(self):
        text = "Pro plan starts at $29/month"
        self.assertFalse(detect_free_plan(text))

    def test_detects_free_plan_keyword(self):
        text = "Free plan available for individuals"
        self.assertTrue(detect_free_plan(text))


class TestExtractFeatures(unittest.TestCase):
    def test_extracts_bullet_features(self):
        text = "Our features include:\n✓ Unlimited exports\n✓ 4K video support\n✓ Team collaboration"
        headings = []
        features = extract_features_heuristic(text, headings)
        self.assertIn("Unlimited exports", features)
        self.assertIn("4K video support", features)

    def test_extracts_dash_bullets(self):
        text = "What you get:\n- Fast rendering\n- Cloud storage\n- API access"
        features = extract_features_heuristic(text, [])
        self.assertIn("Fast rendering", features)

    def test_deduplicates_features(self):
        text = "✓ Fast rendering\n✓ Fast rendering\n✓ Cloud storage"
        features = extract_features_heuristic(text, [])
        self.assertEqual(features.count("Fast rendering"), 1)


class TestExtractFull(unittest.TestCase):
    def _make_crawl_data(self, pages=None):
        return {
            "base_url": "https://example.com",
            "pages": pages or [],
            "robots_txt": "User-agent: *\nAllow: /",
            "sitemap_urls": ["https://example.com/", "https://example.com/pricing"],
            "llms_txt": "# Example Corp\nWe build tools for marketing teams.",
        }

    def test_full_extract_with_org_schema(self):
        page = {
            "url": "https://example.com/",
            "page_type": "homepage",
            "title": "Example Corp — Build better",
            "meta_description": "Tools for teams",
            "content": "We help marketing teams move faster.",
            "status_code": 200,
            "error": None,
            "headings": [{"level": "h1", "text": "Build better"}],
            "structured_data": [
                {"@type": "Organization", "name": "Example Corp"}
            ],
            "links": [],
        }
        crawl_data = self._make_crawl_data(pages=[page])
        result = extract(crawl_data)

        self.assertEqual(result["base_url"], "https://example.com")
        self.assertIsNotNone(result["organization"])
        self.assertEqual(result["organization"]["name"], "Example Corp")
        self.assertTrue(result["llms_txt_present"])
        self.assertTrue(result["sitemap_present"])
        self.assertTrue(result["robots_txt_present"])

    def test_full_extract_detects_json_ld_types(self):
        page = {
            "url": "https://example.com/",
            "page_type": "homepage",
            "title": "Test",
            "meta_description": "",
            "content": "",
            "status_code": 200,
            "error": None,
            "headings": [],
            "structured_data": [
                {"@type": "Organization"},
                {"@type": "FAQPage", "mainEntity": []},
            ],
            "links": [],
        }
        crawl_data = self._make_crawl_data(pages=[page])
        result = extract(crawl_data)

        self.assertIn("Organization", result["json_ld_types_found"])
        self.assertIn("FAQPage", result["json_ld_types_found"])

    def test_pages_summary_built(self):
        pages = [
            {
                "url": "https://example.com/",
                "page_type": "homepage",
                "title": "Home",
                "meta_description": "desc",
                "content": "word " * 100,
                "status_code": 200,
                "error": None,
                "headings": [],
                "structured_data": [],
                "links": [],
            }
        ]
        crawl_data = self._make_crawl_data(pages=pages)
        result = extract(crawl_data)

        self.assertEqual(len(result["pages_summary"]), 1)
        self.assertEqual(result["pages_summary"][0]["type"], "homepage")
        self.assertGreater(result["pages_summary"][0]["word_count"], 0)


if __name__ == "__main__":
    unittest.main()
