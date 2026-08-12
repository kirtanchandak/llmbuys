#!/usr/bin/env python3
"""
llmbuys — Agent Readiness Skill
extract.py — Structured data extractor

Takes the crawl output JSON and extracts deterministic structured data:
- JSON-LD schema objects (Organization, Product, FAQPage, etc.)
- Meta tags (title, description, og:*)
- Price mentions
- Feature lists detected by heuristics
- Canonical URLs
- Navigation structure

The AI agent then reads this alongside the crawl JSON to build
the full ground truth through reasoning.

Usage:
    python extract.py --crawl .llmbuys/crawl.json --output .llmbuys/ground_truth_raw.json
"""

import argparse
import json
import re
from typing import Any, Optional


# ---------------------------------------------------------------------------
# JSON-LD extraction
# ---------------------------------------------------------------------------

def extract_organization(json_ld_items: list[dict]) -> Optional[dict]:
    """Extract Organization schema if present."""
    for item in json_ld_items:
        if not isinstance(item, dict):
            continue
        type_ = item.get("@type", "")
        if isinstance(type_, str) and "Organization" in type_:
            return {
                "name": item.get("name"),
                "description": item.get("description"),
                "url": item.get("url"),
                "logo": item.get("logo"),
                "sameAs": item.get("sameAs", []),
                "foundingDate": item.get("foundingDate"),
                "numberOfEmployees": item.get("numberOfEmployees"),
            }
        if isinstance(type_, list) and any("Organization" in t for t in type_):
            return item
    return None


def extract_product_schema(json_ld_items: list[dict]) -> list[dict]:
    """Extract Product schema objects."""
    products = []
    for item in json_ld_items:
        if not isinstance(item, dict):
            continue
        type_ = item.get("@type", "")
        if isinstance(type_, str) and "Product" in type_:
            product = {
                "name": item.get("name"),
                "description": item.get("description"),
                "offers": item.get("offers"),
                "aggregateRating": item.get("aggregateRating"),
            }
            products.append(product)
        elif isinstance(type_, list) and any("Product" in t for t in type_):
            products.append(item)
    return products


def extract_faq_schema(json_ld_items: list[dict]) -> list[dict]:
    """Extract FAQPage schema items."""
    faqs = []
    for item in json_ld_items:
        if not isinstance(item, dict):
            continue
        if item.get("@type") == "FAQPage":
            main_entity = item.get("mainEntity", [])
            if isinstance(main_entity, list):
                for q in main_entity:
                    question = q.get("name", "")
                    answer_obj = q.get("acceptedAnswer", {})
                    answer = answer_obj.get("text", "") if isinstance(answer_obj, dict) else ""
                    if question:
                        faqs.append({"question": question, "answer": answer})
    return faqs


def extract_software_app_schema(json_ld_items: list[dict]) -> Optional[dict]:
    """Extract SoftwareApplication schema."""
    for item in json_ld_items:
        if not isinstance(item, dict):
            continue
        type_ = item.get("@type", "")
        if isinstance(type_, str) and "SoftwareApplication" in type_:
            return {
                "name": item.get("name"),
                "description": item.get("description"),
                "applicationCategory": item.get("applicationCategory"),
                "operatingSystem": item.get("operatingSystem"),
                "offers": item.get("offers"),
            }
    return None


def extract_breadcrumbs(json_ld_items: list[dict]) -> list[dict]:
    """Extract BreadcrumbList for site structure understanding."""
    breadcrumbs = []
    for item in json_ld_items:
        if not isinstance(item, dict):
            continue
        if item.get("@type") == "BreadcrumbList":
            items = item.get("itemListElement", [])
            for crumb in items:
                if isinstance(crumb, dict):
                    breadcrumbs.append({
                        "position": crumb.get("position"),
                        "name": crumb.get("name"),
                        "url": crumb.get("item"),
                    })
    return breadcrumbs


# ---------------------------------------------------------------------------
# Price extraction
# ---------------------------------------------------------------------------

# Matches: $29, $29.99, $29/mo, $29/month, USD 29, 29 USD
PRICE_PATTERN = re.compile(
    r"(?:USD?|£|€|₹)?\s*\$?\s*(\d+(?:[.,]\d{2})?)\s*(?:USD|EUR|GBP)?"
    r"(?:\s*/\s*(?:mo(?:nth)?|yr|year|user|seat|month|annual|annually))?",
    re.IGNORECASE,
)

FREE_PLAN_PATTERN = re.compile(
    r"\b(?:free\s+(?:plan|tier|forever|always)?|no\s+credit\s+card|start\s+for\s+free)\b",
    re.IGNORECASE,
)

def extract_prices_from_text(text: str, url: str) -> list[dict]:
    """Heuristically extract price mentions from page text."""
    prices = []
    lines = text.split("\n")
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            continue
        matches = PRICE_PATTERN.findall(line)
        if matches and len(line) < 200:  # Avoid matching prices in long paragraphs
            prices.append({
                "text": line,
                "amounts": matches,
                "source_url": url,
                "context_line": i,
            })
    return prices


def detect_free_plan(text: str) -> bool:
    """Check if the page mentions a free plan."""
    return bool(FREE_PLAN_PATTERN.search(text))


# ---------------------------------------------------------------------------
# Feature extraction
# ---------------------------------------------------------------------------

def extract_features_heuristic(text: str, headings: list[dict]) -> list[str]:
    """
    Heuristically extract feature mentions from page content.

    Looks for:
    - Bullet lists of short items
    - Items following feature-signaling headings
    - Short phrases with action verbs
    """
    features = []

    # From headings — feature sections often use h2/h3
    feature_heading_keywords = [
        "feature", "capability", "what you can", "what you get",
        "includes", "built-in", "powerful", "everything you need"
    ]
    in_feature_section = False

    for heading in headings:
        text_lower = heading["text"].lower()
        if any(kw in text_lower for kw in feature_heading_keywords):
            in_feature_section = True
            features.append(f"[Section] {heading['text']}")
        elif heading["level"] in ("h1", "h2"):
            in_feature_section = False

    # From bullet-like text patterns
    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if len(line) < 5 or len(line) > 100:
            continue
        # Lines that look like feature bullets (short, start with verb or noun)
        if line.startswith(("✓", "✔", "•", "·", "–", "-", "★", "→")):
            feature = line.lstrip("✓✔•·–-★→ ").strip()
            if feature:
                features.append(feature)

    return list(dict.fromkeys(features))[:50]  # Deduplicate, max 50


# ---------------------------------------------------------------------------
# Canonical URL extraction
# ---------------------------------------------------------------------------

def extract_canonical_from_page(page: dict) -> Optional[str]:
    """
    Extract canonical URL from page data.
    (The crawler already follows redirects; this looks at the declared canonical.)
    """
    # Check structured data for canonical hints
    for item in page.get("structured_data", []):
        if isinstance(item, dict):
            url = item.get("url") or item.get("@id")
            if url and url.startswith("http"):
                return url
    return None


# ---------------------------------------------------------------------------
# Main extraction
# ---------------------------------------------------------------------------

def extract(crawl_data: dict) -> dict:
    """
    Extract structured facts from crawl output.

    Returns a dict that the AI agent can use as a starting point
    for building the full ground truth.
    """
    base_url = crawl_data.get("base_url", "")
    pages = crawl_data.get("pages", [])

    result = {
        "base_url": base_url,
        "organization": None,
        "products": [],
        "software_app": None,
        "faq_schema": [],
        "prices_detected": [],
        "has_free_plan": False,
        "features_detected": [],
        "sitemap_present": bool(crawl_data.get("sitemap_urls")),
        "sitemap_url_count": len(crawl_data.get("sitemap_urls", [])),
        "robots_txt_present": bool(crawl_data.get("robots_txt")),
        "llms_txt_present": bool(crawl_data.get("llms_txt")),
        "llms_txt_content": crawl_data.get("llms_txt"),
        "robots_txt_content": crawl_data.get("robots_txt"),
        "pages_summary": [],
        "json_ld_types_found": [],
        "canonical_urls": {},
        "meta_descriptions": {},
    }

    all_json_ld: list[dict] = []

    for page in pages:
        url = page.get("url", "")
        page_type = page.get("page_type", "unknown")
        content = page.get("content", "")
        structured_data = page.get("structured_data", [])
        headings = page.get("headings", [])

        # Collect page summary
        result["pages_summary"].append({
            "url": url,
            "type": page_type,
            "title": page.get("title", ""),
            "meta_description": page.get("meta_description", ""),
            "status_code": page.get("status_code", 0),
            "has_error": bool(page.get("error")),
            "word_count": len(content.split()) if content else 0,
            "heading_count": len(headings),
            "has_json_ld": bool(structured_data),
        })

        # Collect canonical URL
        canonical = extract_canonical_from_page(page)
        if canonical:
            result["canonical_urls"][url] = canonical

        # Meta description
        meta_desc = page.get("meta_description", "")
        if meta_desc:
            result["meta_descriptions"][url] = meta_desc

        # Aggregate JSON-LD
        all_json_ld.extend(structured_data)
        for item in structured_data:
            if isinstance(item, dict):
                item_type = item.get("@type", "")
                if item_type and item_type not in result["json_ld_types_found"]:
                    if isinstance(item_type, str):
                        result["json_ld_types_found"].append(item_type)
                    elif isinstance(item_type, list):
                        result["json_ld_types_found"].extend(item_type)

        # Price extraction from pricing/plans pages
        if page_type in ("pricing", "homepage", "product"):
            prices = extract_prices_from_text(content, url)
            result["prices_detected"].extend(prices)
            if detect_free_plan(content):
                result["has_free_plan"] = True

        # Feature extraction from product/features pages
        if page_type in ("product", "features", "homepage"):
            features = extract_features_heuristic(content, headings)
            result["features_detected"].extend(features)

    # Deduplicate features
    result["features_detected"] = list(dict.fromkeys(result["features_detected"]))[:100]

    # Extract schema objects from all JSON-LD
    result["organization"] = extract_organization(all_json_ld)
    result["products"] = extract_product_schema(all_json_ld)
    result["software_app"] = extract_software_app_schema(all_json_ld)
    result["faq_schema"] = extract_faq_schema(all_json_ld)

    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="llmbuys — Structured data extractor for Agent Readiness audits"
    )
    parser.add_argument(
        "--crawl",
        required=True,
        help="Path to crawl.json output from crawl.py"
    )
    parser.add_argument(
        "--output",
        default=".llmbuys/ground_truth_raw.json",
        help="Output JSON file path (default: .llmbuys/ground_truth_raw.json)"
    )

    args = parser.parse_args()

    # Load crawl data
    print(f"📂 Loading crawl data from {args.crawl}")
    with open(args.crawl, "r", encoding="utf-8") as f:
        crawl_data = json.load(f)

    print(f"   Pages: {len(crawl_data.get('pages', []))}")
    print(f"   Base URL: {crawl_data.get('base_url', '')}")

    # Extract
    print("🔍 Extracting structured data...")
    extracted = extract(crawl_data)

    # Write output
    import os
    os.makedirs(os.path.dirname(args.output) if os.path.dirname(args.output) else ".", exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(extracted, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Extraction complete → {args.output}")
    print(f"   Organization schema: {'✅' if extracted['organization'] else '❌'}")
    print(f"   Products: {len(extracted['products'])}")
    print(f"   FAQ items: {len(extracted['faq_schema'])}")
    print(f"   Prices detected: {len(extracted['prices_detected'])}")
    print(f"   Features detected: {len(extracted['features_detected'])}")
    print(f"   llms.txt: {'✅' if extracted['llms_txt_present'] else '❌'}")
    print(f"   sitemap.xml: {'✅' if extracted['sitemap_present'] else '❌'}")
    print(f"\nJSON-LD types found: {', '.join(extracted['json_ld_types_found']) or 'none'}")


if __name__ == "__main__":
    main()
