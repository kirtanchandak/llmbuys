# Scoring Methodology

This document defines how Agent Readiness scores are computed.

Scores must be deterministic. The same evidence should produce the same score.

---

## Overall Score

The overall Agent Readiness Score is a weighted average of the six category scores.

| Category | Weight |
|---|---|
| Discoverability | 15% |
| Business Understanding | 20% |
| Factual Accuracy | 20% |
| Buyer Intent | 20% |
| Competitive Positioning | 10% |
| Recommendation Readiness | 15% |

**Formula:**
```
Overall = (Discoverability × 0.15) + (Understanding × 0.20) + (Accuracy × 0.20)
        + (Buyer Intent × 0.20) + (Positioning × 0.10) + (Recommendation × 0.15)
```

Round to the nearest integer.

---

## Category Scoring

Each category is scored 0–100. Each category contains a set of checks. Each check has a maximum point value.

### Scoring tiers per check

| Result | Points awarded |
|---|---|
| Pass | Full points |
| Partial | 50% of points |
| Fail | 0 points |
| Insufficient evidence | Do not score — exclude from denominator |

Category score = (points earned / points possible) × 100

If more than 50% of checks have insufficient evidence, mark the entire category as "Insufficient evidence" rather than computing a score.

---

## A. Discoverability (max 100)

| Check | Points |
|---|---|
| sitemap.xml present and valid | 10 |
| robots.txt present | 5 |
| llms.txt present | 15 |
| All important pages crawlable | 15 |
| Canonical URLs consistent | 10 |
| Homepage has clear description | 10 |
| Internal linking covers key pages | 10 |
| Documentation accessible without login | 15 |
| Structured data (JSON-LD) present | 10 |

---

## B. Business Understanding (max 100)

Evaluated by testing AI comprehension against ground truth. Score is derived from buyer question evaluation.

| Dimension | Points |
|---|---|
| Company description accurate | 20 |
| Target customer identified correctly | 15 |
| Main use cases captured | 20 |
| Key capabilities understood | 20 |
| Differentiators articulated | 15 |
| Limitations acknowledged | 10 |

Score each dimension:
- Pass (AI answer matches ground truth): full points
- Partial (AI answer partially correct or incomplete): half points
- Fail (AI answer wrong or missing): 0 points

---

## C. Factual Accuracy (max 100)

| Dimension | Points |
|---|---|
| Pricing correct | 25 |
| Features list accurate | 20 |
| Integrations correct | 15 |
| Product limits accurate | 15 |
| API information correct | 10 |
| FAQ answers accurate | 15 |

Additionally: deduct 10 points if contradictory information is detected across pages (e.g., different prices on pricing page vs FAQ). Cap deduction at 20 points total.

---

## D. Buyer Intent (max 100)

Score is the average correctness score across all buyer questions.

For each buyer question:
- Correctness (0–10) × 5 = up to 50 points contribution
- Completeness (0–10) × 3 = up to 30 points contribution
- Recommendation quality (0–10) × 2 = up to 20 points contribution

Per-question score = (Correctness×5 + Completeness×3 + Recommendation×2) / 10

Buyer Intent score = average per-question score across all questions.

Deduct 15 points for each confirmed hallucination, capped at 30 points total.

---

## E. Competitive Positioning (max 100)

| Dimension | Points |
|---|---|
| Competitors correctly identified | 20 |
| Differentiation clearly stated | 25 |
| "X vs Y" questions answerable | 30 |
| Use-case-specific recommendations accurate | 25 |

---

## F. Recommendation Readiness (max 100)

This is the most important category. It tests whether an AI has enough correct information to recommend the company to a buyer with a specific requirement.

| Dimension | Points |
|---|---|
| AI recommends correctly for primary use case | 25 |
| AI recommends correctly for secondary use cases | 20 |
| AI correctly identifies who should NOT use the product | 15 |
| AI correctly handles "is this worth it?" questions | 20 |
| AI competitive recommendations are accurate | 20 |

---

## Severity levels

| Score | Severity |
|---|---|
| 0–40 | 🔴 Critical — significant issues that would cause AI to misrepresent the company |
| 41–69 | 🟠 Improvement — AI partially understands but has meaningful gaps or errors |
| 70–89 | 🟡 Good — AI mostly understands with minor gaps |
| 90–100 | 🟢 Excellent — AI accurately understands and can recommend correctly |

---

## Rules

1. Never invent a score when evidence is insufficient. Write "Insufficient evidence" instead.
2. Do not round category scores until computing the final overall score.
3. Always document the evidence used for each score.
4. If a company is in stealth or has minimal public information, most categories will be "Insufficient evidence" — this is a valid and important finding.
