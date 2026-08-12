#!/usr/bin/env python3
"""
llmbuys — Agent Readiness Skill
crawl.py — Website crawler

Crawls a production website and outputs structured JSON for the agent to reason over.

Usage:
    python crawl.py --url https://example.com --output .llmbuys/crawl.json

This script handles deterministic operations only:
- Fetching pages
- Parsing HTML
- Classifying page types
- Extracting structured data (JSON-LD, meta tags, headings)
- Checking robots.txt, sitemap.xml, llms.txt

The AI agent does all reasoning over this output.
"""

import argparse
import json
import re
import time
import urllib.parse
from dataclasses import dataclass, field, asdict
from typing import Optional
from urllib.robotparser import RobotFileParser

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("ERROR: Missing dependencies. Run: pip install -r requirements.txt")
    raise

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

MAX_PAGES = 50
CRAWL_DELAY = 0.5  # seconds between requests
REQUEST_TIMEOUT = 15
USER_AGENT = "llmbuys-agent-readiness/1.0 (https://github.com/kirtanchandak/llmbuys)"

# Page type keywords — used to classify pages
PAGE_TYPE_PATTERNS = {
    "pricing": ["/pricing", "/plans", "/buy", "/subscribe", "/cost"],
    "features": ["/features", "/capabilities", "/what-we-do", "/how-it-works"],
    "product": ["/product", "/platform", "/solution"],
    "docs": ["/docs", "/documentation", "/help", "/guide", "/getting-started", "/reference"],
    "faq": ["/faq", "/frequently-asked", "/questions"],
    "comparison": ["/compare", "/vs", "/alternative", "/versus"],
    "about": ["/about", "/company", "/team", "/story", "/mission"],
    "blog": ["/blog", "/news", "/articles", "/posts"],
    "changelog": ["/changelog", "/releases", "/whats-new"],
    "api": ["/api", "/developers", "/developer"],
}

# High-priority pages to fetch first
PRIORITY_PATHS = [
    "/",
    "/pricing",
    "/plans",
    "/product",
    "/features",
    "/docs",
    "/faq",
    "/about",
    "/compare",
    "/api",
]

# Files to always fetch
SPECIAL_FILES = [
    "/robots.txt",
    "/sitemap.xml",
    "/llms.txt",
    "/sitemap_index.xml",
]


# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------

@dataclass
class Page:
    url: str
    title: str
    meta_description: str
    content: str          # Cleaned text content
    raw_html: str = field(repr=False, default="")
    page_type: str = "unknown"
    links: list[str] = field(default_factory=list)
    structured_data: list[dict] = field(default_factory=list)
    headings: list[dict] = field(default_factory=list)
    status_code: int = 200
    error: Optional[str] = None

    def to_dict(self) -> dict:
        d = asdict(self)
        d.pop("raw_html", None)  # Don't include raw HTML in output
        return d


@dataclass
class CrawlResult:
    base_url: str
    pages: list[Page] = field(default_factory=list)
    robots_txt: Optional[str] = None
    sitemap_urls: list[str] = field(default_factory=list)
    llms_txt: Optional[str] = None
    total_pages_found: int = 0
    total_pages_crawled: int = 0
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "base_url": self.base_url,
            "pages": [p.to_dict() for p in self.pages],
            "robots_txt": self.robots_txt,
            "sitemap_urls": self.sitemap_urls,
            "llms_txt": self.llms_txt,
            "total_pages_found": self.total_pages_found,
            "total_pages_crawled": self.total_pages_crawled,
            "errors": self.errors,
        }


# ---------------------------------------------------------------------------
# Utilities
# ---------------------------------------------------------------------------

def normalize_url(url: str, base: str) -> Optional[str]:
    """Normalize and validate a URL relative to base."""
    try:
        parsed = urllib.parse.urljoin(base, url)
        result = urllib.parse.urlparse(parsed)
        base_parsed = urllib.parse.urlparse(base)
        # Only follow links on the same domain
        if result.netloc != base_parsed.netloc:
            return None
        # Remove fragments and normalize
        return urllib.parse.urlunparse(result._replace(fragment=""))
    except Exception:
        return None


def classify_page_type(url: str) -> str:
    """Classify a page by its URL path."""
    path = urllib.parse.urlparse(url).path.lower()
    for page_type, patterns in PAGE_TYPE_PATTERNS.items():
        for pattern in patterns:
            if pattern in path:
                return page_type
    if path in ("/", ""):
        return "homepage"
    return "content"


def clean_text(soup: BeautifulSoup) -> str:
    """Extract clean text from a BeautifulSoup object."""
    # Remove script, style, nav, footer elements
    for tag in soup(["script", "style", "nav", "footer", "header", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n", strip=True)
    # Collapse multiple blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)
    # Truncate to 10,000 chars per page to keep output manageable
    return text[:10000]


def extract_headings(soup: BeautifulSoup) -> list[dict]:
    """Extract heading hierarchy."""
    headings = []
    for tag in soup.find_all(["h1", "h2", "h3"]):
        text = tag.get_text(strip=True)
        if text:
            headings.append({"level": tag.name, "text": text})
    return headings[:30]  # Max 30 headings


def extract_json_ld(soup: BeautifulSoup) -> list[dict]:
    """Extract JSON-LD structured data."""
    results = []
    for script in soup.find_all("script", type="application/ld+json"):
        try:
            data = json.loads(script.string)
            results.append(data)
        except (json.JSONDecodeError, TypeError):
            pass
    return results


def extract_meta(soup: BeautifulSoup, base_url: str) -> tuple[str, str]:
    """Extract title and meta description."""
    title = ""
    description = ""

    title_tag = soup.find("title")
    if title_tag:
        title = title_tag.get_text(strip=True)

    # Try various meta description formats
    for selector in [
        {"name": "description"},
        {"property": "og:description"},
        {"name": "twitter:description"},
    ]:
        meta = soup.find("meta", attrs=selector)
        if meta and meta.get("content"):
            description = meta["content"].strip()
            break

    return title, description


def extract_links(soup: BeautifulSoup, base_url: str) -> list[str]:
    """Extract internal links from a page."""
    links = set()
    for a_tag in soup.find_all("a", href=True):
        href = a_tag["href"].strip()
        if not href or href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
            continue
        normalized = normalize_url(href, base_url)
        if normalized:
            links.add(normalized)
    return list(links)


# ---------------------------------------------------------------------------
# Robots.txt
# ---------------------------------------------------------------------------

def load_robots(base_url: str, session: requests.Session) -> tuple[Optional[str], RobotFileParser]:
    """Fetch and parse robots.txt."""
    robots_url = urllib.parse.urljoin(base_url, "/robots.txt")
    rp = RobotFileParser()
    rp.set_url(robots_url)
    robots_content = None
    try:
        resp = session.get(robots_url, timeout=REQUEST_TIMEOUT)
        if resp.status_code == 200:
            robots_content = resp.text
            rp.read()
    except Exception:
        pass
    return robots_content, rp


def can_fetch(rp: RobotFileParser, url: str) -> bool:
    """Check if we can fetch a URL according to robots.txt."""
    return rp.can_fetch(USER_AGENT, url)


# ---------------------------------------------------------------------------
# Sitemap
# ---------------------------------------------------------------------------

def fetch_sitemap(base_url: str, session: requests.Session) -> list[str]:
    """Fetch sitemap and extract URLs."""
    urls = []
    for path in ["/sitemap.xml", "/sitemap_index.xml"]:
        sitemap_url = urllib.parse.urljoin(base_url, path)
        try:
            resp = session.get(sitemap_url, timeout=REQUEST_TIMEOUT)
            if resp.status_code == 200 and "xml" in resp.headers.get("content-type", ""):
                soup = BeautifulSoup(resp.text, "xml")
                for loc in soup.find_all("loc"):
                    url = loc.get_text(strip=True)
                    if url:
                        urls.append(url)
                if urls:
                    break
        except Exception:
            pass
    return urls[:200]  # Cap at 200 sitemap URLs


# ---------------------------------------------------------------------------
# Page fetching
# ---------------------------------------------------------------------------

def fetch_page(url: str, session: requests.Session, rp: RobotFileParser) -> Page:
    """Fetch and parse a single page."""
    if not can_fetch(rp, url):
        return Page(
            url=url,
            title="",
            meta_description="",
            content="",
            page_type=classify_page_type(url),
            status_code=0,
            error="Blocked by robots.txt",
        )

    try:
        resp = session.get(url, timeout=REQUEST_TIMEOUT, allow_redirects=True)
        time.sleep(CRAWL_DELAY)

        if resp.status_code != 200:
            return Page(
                url=url,
                title="",
                meta_description="",
                content="",
                page_type=classify_page_type(url),
                status_code=resp.status_code,
                error=f"HTTP {resp.status_code}",
            )

        content_type = resp.headers.get("content-type", "")
        if "html" not in content_type:
            return Page(
                url=url,
                title="",
                meta_description="",
                content=resp.text[:2000] if "text" in content_type else "",
                page_type=classify_page_type(url),
                status_code=resp.status_code,
            )

        soup = BeautifulSoup(resp.text, "html.parser")
        title, description = extract_meta(soup, url)
        content = clean_text(soup)
        headings = extract_headings(soup)
        structured_data = extract_json_ld(soup)
        links = extract_links(soup, url)

        return Page(
            url=resp.url,  # Use final URL after redirects
            title=title,
            meta_description=description,
            content=content,
            raw_html=resp.text[:50000],
            page_type=classify_page_type(url),
            links=links,
            structured_data=structured_data,
            headings=headings,
            status_code=resp.status_code,
        )

    except requests.exceptions.Timeout:
        return Page(
            url=url,
            title="",
            meta_description="",
            content="",
            page_type=classify_page_type(url),
            status_code=0,
            error="Timeout",
        )
    except Exception as e:
        return Page(
            url=url,
            title="",
            meta_description="",
            content="",
            page_type=classify_page_type(url),
            status_code=0,
            error=str(e),
        )


# ---------------------------------------------------------------------------
# Main crawler
# ---------------------------------------------------------------------------

def crawl(base_url: str, max_pages: int = MAX_PAGES) -> CrawlResult:
    """
    Crawl a website and return structured data.

    Priority order:
    1. Special files (robots.txt, sitemap.xml, llms.txt)
    2. Priority paths (/pricing, /docs, /features, etc.)
    3. Links discovered from priority pages
    4. Remaining sitemap URLs up to limit
    """
    # Normalize base URL
    parsed = urllib.parse.urlparse(base_url)
    if not parsed.scheme:
        base_url = "https://" + base_url
    base_url = base_url.rstrip("/")

    print(f"🕷️  Crawling {base_url}")

    result = CrawlResult(base_url=base_url)

    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })

    # Step 1: Load robots.txt
    print("  → Fetching robots.txt")
    robots_content, rp = load_robots(base_url, session)
    result.robots_txt = robots_content

    # Step 2: Fetch llms.txt
    print("  → Fetching llms.txt")
    try:
        llms_resp = session.get(
            urllib.parse.urljoin(base_url, "/llms.txt"),
            timeout=REQUEST_TIMEOUT
        )
        if llms_resp.status_code == 200:
            result.llms_txt = llms_resp.text
            print("  ✅ llms.txt found")
        else:
            print("  ℹ️  No llms.txt")
    except Exception:
        pass

    # Step 3: Fetch sitemap
    print("  → Fetching sitemap")
    sitemap_urls = fetch_sitemap(base_url, session)
    result.sitemap_urls = sitemap_urls
    result.total_pages_found = len(sitemap_urls)
    if sitemap_urls:
        print(f"  ✅ Sitemap: {len(sitemap_urls)} URLs found")
    else:
        print("  ℹ️  No sitemap found")

    # Step 4: Build crawl queue — priority paths first
    visited = set()
    queue = []

    for path in PRIORITY_PATHS:
        url = urllib.parse.urljoin(base_url, path)
        if url not in visited:
            queue.append(url)
            visited.add(url)

    # Add sitemap URLs that match priority patterns
    for url in sitemap_urls:
        if url not in visited and len(queue) < max_pages * 2:
            path = urllib.parse.urlparse(url).path.lower()
            is_priority = any(
                pattern in path
                for patterns in PAGE_TYPE_PATTERNS.values()
                for pattern in patterns
            )
            if is_priority:
                queue.append(url)
                visited.add(url)

    # Step 5: Crawl queue
    print(f"  → Crawling pages (max {max_pages})")
    crawled_count = 0

    i = 0
    while i < len(queue) and crawled_count < max_pages:
        url = queue[i]
        i += 1

        page = fetch_page(url, session, rp)
        result.pages.append(page)
        crawled_count += 1

        if page.error:
            result.errors.append(f"{url}: {page.error}")
        else:
            print(f"  [{crawled_count}/{max_pages}] {page.page_type:12} {url}")

        # Add discovered links to queue (priority types only, to stay focused)
        if not page.error and crawled_count < max_pages:
            for link in page.links:
                if link not in visited:
                    link_type = classify_page_type(link)
                    if link_type not in ("unknown", "content", "blog"):
                        queue.append(link)
                        visited.add(link)

    result.total_pages_crawled = crawled_count
    print(f"\n✅ Crawl complete: {crawled_count} pages crawled")
    if result.errors:
        print(f"⚠️  {len(result.errors)} errors (see output JSON)")

    return result


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="llmbuys — Website crawler for Agent Readiness audits"
    )
    parser.add_argument("--url", required=True, help="Production URL to crawl")
    parser.add_argument(
        "--output",
        default=".llmbuys/crawl.json",
        help="Output JSON file path (default: .llmbuys/crawl.json)"
    )
    parser.add_argument(
        "--max-pages",
        type=int,
        default=MAX_PAGES,
        help=f"Maximum pages to crawl (default: {MAX_PAGES})"
    )

    args = parser.parse_args()

    result = crawl(args.url, max_pages=args.max_pages)

    # Write output
    import os
    os.makedirs(os.path.dirname(args.output) if os.path.dirname(args.output) else ".", exist_ok=True)

    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(result.to_dict(), f, indent=2, ensure_ascii=False)

    print(f"\n📄 Output written to {args.output}")
    print(f"   Pages: {result.total_pages_crawled}")
    print(f"   robots.txt: {'✅' if result.robots_txt else '❌'}")
    print(f"   sitemap.xml: {'✅' if result.sitemap_urls else '❌'}")
    print(f"   llms.txt: {'✅' if result.llms_txt else '❌'}")


if __name__ == "__main__":
    main()
