# Report Format

This document defines the exact Markdown template for the Agent Readiness Report.

Use this template every time you generate a report. Do not omit sections.

---

## Template

```markdown
# Agent Readiness Report

**Website:** [URL]
**Audit date:** [YYYY-MM-DD]
**Skill version:** llmbuys v1.0.0

---

## Overall Score

**[SCORE]/100** — [SEVERITY_LABEL]

```
Discoverability       [SCORE]/100   [BAR]
Understanding         [SCORE]/100   [BAR]
Accuracy              [SCORE]/100   [BAR]
Buyer Intent          [SCORE]/100   [BAR]
Positioning           [SCORE]/100   [BAR]
Recommendation        [SCORE]/100   [BAR]
```

[SCORE_BAR format: ████████░░ (filled blocks out of 10, proportional to score)]

---

## Executive Summary

[2–4 sentence summary of the overall picture. What is the website good at? What is the biggest problem?
Be specific. Do not use generic language. Reference actual findings.]

Example: "invideo.io is highly discoverable by AI agents — it has a sitemap, robots.txt, and structured data
on key pages. However, AI systems consistently struggle with pricing complexity and competitive positioning.
The pricing page lists three plans but the FAQ references different amounts, causing AI to give inconsistent
pricing answers. Competitive positioning is weak because the website does not clearly explain when to choose
InVideo over CapCut or Adobe Premiere."

---

## Issues

### 🔴 Critical Issues

[For each critical issue (score < 40 in any check or confirmed hallucination):]

#### 🔴 [Issue title]

**Category:** [A/B/C/D/E/F — Category name]

**Problem:**
[Clear description of what is wrong]

**Evidence:**
> "[exact quote from the website or AI answer]"
> Source: [URL]

**Impact:**
[Why this matters for AI agents and potential buyers]

**Recommended fix:**
[Specific, actionable fix. What file to create/change. What to write.]

---

### 🟠 Improvements

[For each improvement opportunity (score 40–69):]

#### 🟠 [Issue title]

**Category:** [A/B/C/D/E/F — Category name]

**Problem:**
[Description of the gap]

**Evidence:**
[Quote or finding with source URL]

**Recommended fix:**
[Specific fix]

---

## What AI Gets Wrong

[List the most important buyer questions where AI gave wrong answers. Include the full question, AI answer, ground truth, and diagnosis.]

### Question [N]: "[BUYER QUESTION]"

**AI answered:**
> "[AI answer — quote exactly what was said]"

**Ground truth:**
> "[What the company actually says, with source URL]"

**Problem:**
[Why the AI answer is wrong and what causes it]

**Fix:**
[What to add/change on the website to fix this]

---

## What AI Gets Right

[List the areas where AI has accurate understanding. Be specific — cite evidence.]

- ✅ [Finding 1] — [brief explanation with source]
- ✅ [Finding 2] — [brief explanation with source]
- ✅ [Finding 3] — [brief explanation with source]

---

## Detailed Scores

### A. Discoverability — [SCORE]/100

| Check | Result | Points | Evidence |
|---|---|---|---|
| sitemap.xml | Pass/Partial/Fail | X/10 | [URL or note] |
| robots.txt | Pass/Partial/Fail | X/5 | [URL or note] |
| llms.txt | Pass/Partial/Fail | X/15 | [URL or note] |
| Crawlability | Pass/Partial/Fail | X/15 | [note] |
| Canonical URLs | Pass/Partial/Fail | X/10 | [note] |
| Homepage description | Pass/Partial/Fail | X/10 | [quote] |
| Internal linking | Pass/Partial/Fail | X/10 | [note] |
| Docs accessible | Pass/Partial/Fail | X/15 | [URL or note] |
| Structured data | Pass/Partial/Fail | X/10 | [types found] |

### B. Business Understanding — [SCORE]/100

| Dimension | Result | Points | Notes |
|---|---|---|---|
| Company description | Pass/Partial/Fail | X/20 | [note] |
| Target customer | Pass/Partial/Fail | X/15 | [note] |
| Use cases | Pass/Partial/Fail | X/20 | [note] |
| Capabilities | Pass/Partial/Fail | X/20 | [note] |
| Differentiators | Pass/Partial/Fail | X/15 | [note] |
| Limitations | Pass/Partial/Fail | X/10 | [note] |

### C. Factual Accuracy — [SCORE]/100

| Check | Result | Points | Notes |
|---|---|---|---|
| Pricing | Pass/Partial/Fail | X/25 | [note] |
| Features | Pass/Partial/Fail | X/20 | [note] |
| Integrations | Pass/Partial/Fail | X/15 | [note] |
| Product limits | Pass/Partial/Fail | X/15 | [note] |
| API information | Pass/Partial/Fail | X/10 | [note] |
| FAQ accuracy | Pass/Partial/Fail | X/15 | [note] |

### D. Buyer Intent — [SCORE]/100

| Question | Correctness | Completeness | Recommendation | Hallucination |
|---|---|---|---|---|
| [Q1 short title] | X/10 | X/10 | X/10 | Yes/No |
| [Q2 short title] | X/10 | X/10 | X/10 | Yes/No |
| ... | | | | |

Average score: [X/10]
Hallucination penalty: -[X] pts
**Final Buyer Intent score: [X]/100**

### E. Competitive Positioning — [SCORE]/100

| Check | Result | Points | Notes |
|---|---|---|---|
| Competitors identified | Pass/Partial/Fail | X/20 | [note] |
| Differentiation | Pass/Partial/Fail | X/25 | [note] |
| X vs Y questions | Pass/Partial/Fail | X/30 | [note] |
| Use-case recommendations | Pass/Partial/Fail | X/25 | [note] |

### F. Recommendation Readiness — [SCORE]/100

| Check | Result | Points | Notes |
|---|---|---|---|
| Primary use case | Pass/Partial/Fail | X/25 | [note] |
| Secondary use cases | Pass/Partial/Fail | X/20 | [note] |
| Identifies poor fit | Pass/Partial/Fail | X/15 | [note] |
| Worth it questions | Pass/Partial/Fail | X/20 | [note] |
| Competitive recommendations | Pass/Partial/Fail | X/20 | [note] |

---

## Recommended Fixes (Priority Order)

1. **[Fix 1 title]** — [one-line description] — [estimated impact: +X pts to Category Y]
2. **[Fix 2 title]** — [one-line description] — [estimated impact: +X pts to Category Y]
3. **[Fix 3 title]** — [one-line description] — [estimated impact: +X pts to Category Y]
...

To apply these fixes, ask: "Fix the agent readiness issues."

---

## Ground Truth Summary

[Brief structured summary of the ground truth that was built. This lets the user verify accuracy.]

**Company:** [name]
**Description:** [one sentence]
**Products:** [list]
**Target customers:** [list]
**Pricing:** [summary]
**Key competitors:** [list]
**Known limitations:** [list or "none explicitly stated"]

---

## Methodology

This report was generated by the llmbuys Agent Readiness Skill.

- Pages crawled: [N]
- Buyer questions tested: [N]
- Hallucinations detected: [N]
- Skill version: llmbuys v1.0.0
- Full methodology: [link to scoring.md and checks.md]

---

## Sources

[List all URLs that were crawled and used as evidence, with their page type classification]

| URL | Type | Used for |
|---|---|---|
| [URL] | homepage | Ground truth, discoverability |
| [URL] | pricing | Pricing accuracy |
| [URL] | faq | FAQ accuracy |
| ... | | |
```

---

## Formatting rules

1. **Severity bars:** Use Unicode block characters: `█` for filled, `░` for empty. 10 blocks total. Example: score 70 = `███████░░░`
2. **Quotes:** Always use `>` blockquote for evidence quotes. Always include the source URL.
3. **Score tables:** Use markdown tables for all detailed score breakdowns.
4. **Issue ordering:** Critical issues first (sorted by impact), then improvements (sorted by ease of fix).
5. **Length:** The report should be comprehensive but not padded. Do not repeat the same finding in multiple sections.
6. **Tone:** Direct and professional. Not salesy. Not apologetic. State what is wrong and what to fix.
