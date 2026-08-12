# Checks Reference

This document lists every check in each audit category, what it tests, how it is evaluated, and what failure looks like.

---

## A. Discoverability Checks

### A1 — sitemap.xml present and valid (10 pts)
**What it tests:** Whether the site has a machine-readable sitemap.
**How to evaluate:** Fetch `<domain>/sitemap.xml`. Check if it is valid XML with `<url>` entries.
**Pass:** Valid sitemap.xml with URLs
**Partial:** sitemap.xml exists but is malformed, empty, or very outdated (>6 months)
**Fail:** No sitemap.xml at standard location
**Evidence:** URL of sitemap, number of URLs, last modification date

---

### A2 — robots.txt present (5 pts)
**What it tests:** Whether the site has a robots.txt.
**How to evaluate:** Fetch `<domain>/robots.txt`. Check if it is present and readable.
**Pass:** robots.txt exists with valid directives
**Partial:** robots.txt exists but blocks important pages (pricing, docs) from crawlers
**Fail:** No robots.txt
**Evidence:** URL, content summary

---

### A3 — llms.txt present (15 pts)
**What it tests:** Whether the site has a machine-readable summary for AI agents.
**How to evaluate:** Fetch `<domain>/llms.txt`. Check if it exists and has meaningful content.
**Pass:** llms.txt exists with company overview, products, key facts
**Partial:** llms.txt exists but is sparse (fewer than 200 words) or outdated
**Fail:** No llms.txt
**Evidence:** URL, content summary, word count

---

### A4 — All important pages crawlable (15 pts)
**What it tests:** Whether pricing, product, docs, FAQ pages are accessible to crawlers.
**How to evaluate:** Check robots.txt disallow rules. Attempt to fetch key pages.
**Pass:** All important pages (pricing, product, docs, FAQ) are publicly accessible
**Partial:** Most pages accessible but 1–2 important pages require login or are blocked
**Fail:** Key pages (especially pricing or docs) are behind a login wall
**Evidence:** List of pages checked, their accessibility status

---

### A5 — Canonical URLs consistent (10 pts)
**What it tests:** Whether pages have consistent canonical URLs to avoid duplicate content confusion.
**How to evaluate:** Check `<link rel="canonical">` tags across key pages.
**Pass:** All pages have canonical tags that match the URL being served
**Partial:** Some pages missing canonical tags
**Fail:** No pages have canonical tags, or canonical tags point to wrong URLs
**Evidence:** Sample pages checked

---

### A6 — Homepage has clear description (10 pts)
**What it tests:** Whether the homepage immediately tells AI what the company does.
**How to evaluate:** Check homepage H1, meta description, and first 200 words of content.
**Pass:** Homepage H1 + meta description clearly state what the company does, for whom, and why
**Partial:** Homepage describes the product but is vague about target customer or differentiator
**Fail:** Homepage is primarily visual/marketing with minimal descriptive text
**Evidence:** Homepage H1, meta description quote

---

### A7 — Internal linking covers key pages (10 pts)
**What it tests:** Whether important pages are reachable from the homepage via links.
**How to evaluate:** Check if pricing, product/features, docs, about pages appear in navigation or as links from the homepage.
**Pass:** All key pages accessible within 2 clicks from homepage
**Partial:** Some key pages hard to discover (buried in footer or not linked from main nav)
**Fail:** Key pages not linked from homepage at all
**Evidence:** Navigation structure summary

---

### A8 — Documentation accessible without login (15 pts)
**What it tests:** Whether product documentation is publicly crawlable.
**How to evaluate:** Attempt to access documentation URLs without authentication.
**Pass:** Full documentation publicly accessible
**Partial:** Some documentation public, some requires login
**Fail:** All documentation requires login
**Insufficient evidence:** No documentation detected (not penalized if product is simple)

---

### A9 — Structured data (JSON-LD) present (10 pts)
**What it tests:** Whether the site uses structured data to help AI understand content.
**How to evaluate:** Check for `<script type="application/ld+json">` tags on key pages.
**Pass:** Relevant JSON-LD present (Organization, Product, FAQPage, etc.)
**Partial:** Some JSON-LD present but incomplete or only on some pages
**Fail:** No structured data
**Evidence:** Types of JSON-LD found, pages where found

---

## B. Business Understanding Checks

### B1 — Company description accurate (20 pts)
**What it tests:** Does AI correctly describe what the company does?
**How to evaluate:** Ask "What does [Company] do?" — compare answer to ground truth.
**Pass:** AI answer matches ground truth description accurately and completely
**Partial:** AI answer is broadly correct but missing key details
**Fail:** AI answer is wrong, hallucinated, or about a different company

---

### B2 — Target customer identified (15 pts)
**What it tests:** Does AI correctly identify who the product is for?
**How to evaluate:** Ask "Who is [Company] for?" — compare to ground truth.
**Pass:** AI correctly identifies primary customer segments
**Partial:** AI identifies some but not all customer segments
**Fail:** AI misidentifies target customers or is very vague

---

### B3 — Main use cases captured (20 pts)
**What it tests:** Does AI know the primary use cases?
**How to evaluate:** Ask "What is [Company] good for?" — compare to ground truth.
**Pass:** AI lists primary use cases correctly
**Partial:** AI lists some use cases, missing important ones
**Fail:** AI cannot describe specific use cases

---

### B4 — Key capabilities understood (20 pts)
**What it tests:** Does AI know the main features/capabilities?
**How to evaluate:** Compare AI description of capabilities to ground truth features.
**Pass:** AI correctly identifies the key capabilities
**Partial:** AI knows some capabilities but misses important ones
**Fail:** AI has a vague or incorrect understanding of capabilities

---

### B5 — Differentiators articulated (15 pts)
**What it tests:** Does AI understand what makes this company different?
**How to evaluate:** Ask "What makes [Company] different?" — compare to ground truth.
**Pass:** AI correctly states the main differentiators
**Partial:** AI gives generic or partially correct differentiation
**Fail:** AI cannot differentiate the product from generic alternatives

---

### B6 — Limitations acknowledged (10 pts)
**What it tests:** Does AI correctly understand what the product cannot do?
**How to evaluate:** Ask "What are the limitations of [Company]?" — compare to ground truth.
**Pass:** AI accurately describes the main limitations
**Partial:** AI acknowledges limitations exist but is vague
**Fail:** AI claims no limitations or provides inaccurate limitations

---

## C. Factual Accuracy Checks

### C1 — Pricing correct (25 pts)
**What it tests:** Does AI have accurate pricing information?
**How to evaluate:** Ask "How much does [Company] cost?" — compare to ground truth pricing.
**Pass:** AI gives correct pricing (plan names, amounts, billing period)
**Partial:** AI gives approximately correct pricing but misses details (free tier, annual discount, etc.)
**Fail:** AI gives wrong prices, doesn't know pricing, or pricing has changed
**Deduction:** If pricing page and FAQ have different prices: -10 pts for contradiction

---

### C2 — Features list accurate (20 pts)
**What it tests:** Does AI know the correct feature set?
**How to evaluate:** Compare AI's feature list to ground truth features. Check for false positives (claimed features that don't exist).
**Pass:** AI feature list is accurate with no false claims
**Partial:** AI feature list is mostly correct with 1–2 errors or omissions
**Fail:** AI lists features that don't exist, or misses major features

---

### C3 — Integrations correct (15 pts)
**What it tests:** Does AI know what integrates with the product?
**How to evaluate:** Ask "What does [Company] integrate with?" — compare to ground truth.
**Pass:** AI correctly lists integrations
**Partial:** AI lists some integrations, misses others
**Fail:** AI lists wrong integrations or cannot answer
**Insufficient evidence:** Company has no integrations listed

---

### C4 — Product limits accurate (15 pts)
**What it tests:** Does AI know the product's limits (storage, users, requests, etc.)?
**How to evaluate:** Ask about specific limits found in ground truth — compare AI answers.
**Pass:** AI correctly states product limits
**Partial:** AI knows some limits but not others
**Fail:** AI does not know limits or states wrong limits
**Insufficient evidence:** No limits publicly documented

---

### C5 — API information correct (10 pts)
**What it tests:** Does AI know if/how the product has an API?
**How to evaluate:** Ask "Does [Company] have an API?" — compare to ground truth.
**Pass:** AI correctly describes API availability and capabilities
**Partial:** AI knows API exists but misses important details
**Fail:** AI is wrong about API existence or capabilities
**Insufficient evidence:** API availability not mentioned on website

---

### C6 — FAQ answers accurate (15 pts)
**What it tests:** Do AI answers match the company's own FAQ answers?
**How to evaluate:** Take 3–5 FAQ questions from the website — ask the same questions — compare answers.
**Pass:** AI answers match company FAQ
**Partial:** AI answers mostly match with minor differences
**Fail:** AI answers contradict the company's FAQ

---

## D. Buyer Intent Checks

See `scoring.md` for the full scoring formula.

Buyer questions are generated per-company. Templates are in `buyer-prompts.md`.

Each question is evaluated on: correctness (0–10), completeness (0–10), recommendation quality (0–10), hallucination (boolean).

---

## E. Competitive Positioning Checks

### E1 — Competitors correctly identified (20 pts)
**What it tests:** Does AI know who the main competitors are?
**How to evaluate:** Ask "Who are [Company]'s main competitors?" — compare to ground truth.

### E2 — Differentiation clearly stated (25 pts)
**What it tests:** Can AI explain why to choose this company over a competitor?
**How to evaluate:** Ask "Why choose [Company] over [Competitor]?" for each known competitor.

### E3 — "X vs Y" questions answerable (30 pts)
**What it tests:** Can AI accurately answer comparison questions?
**How to evaluate:** Ask "[Company] vs [Competitor] — which should I choose?" — evaluate accuracy.

### E4 — Use-case recommendations accurate (25 pts)
**What it tests:** Does AI recommend the right tool for specific use cases?
**How to evaluate:** Ask "For [use case], is [Company] or [Competitor] better?" — compare to ground truth positioning.

---

## F. Recommendation Readiness Checks

### F1 — Correct recommendation for primary use case (25 pts)
**What it tests:** If a buyer describes the primary use case, does AI correctly recommend this company?
**How to evaluate:** Present a buyer scenario matching the primary use case. Does AI recommend the company and explain why correctly?

### F2 — Correct recommendation for secondary use cases (20 pts)
**What it tests:** Same as F1 but for secondary use cases.

### F3 — Correctly identifies who should NOT use the product (15 pts)
**What it tests:** Does AI correctly steer away buyers who are a poor fit?
**How to evaluate:** Present a buyer scenario that does NOT match the product. Does AI correctly say this isn't the right fit?

### F4 — Handles "is this worth it?" questions (20 pts)
**What it tests:** Can AI give a confident, accurate recommendation on value?
**How to evaluate:** Ask "Is [Company] worth it for [scenario]?" — evaluate accuracy of the recommendation.

### F5 — Competitive recommendations accurate (20 pts)
**What it tests:** When a buyer is choosing between this company and a competitor, does AI give accurate guidance?
**How to evaluate:** Ask "Should I use [Company] or [Competitor] for [use case]?" — compare to ground truth positioning.
