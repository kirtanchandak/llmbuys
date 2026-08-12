# Agent Readiness — Open Source Skill V1

## 1. Product

Build an open-source **Agent Readiness Skill** for coding agents such as Claude Code and Cursor.

The user installs the Skill in their website/codebase and asks:

> "Audit my website for AI agent readiness."

The Skill analyzes the company's production website and codebase, determines how well AI agents can understand, evaluate, compare, and recommend the business, and produces an actionable report.

The core loop is:

**Audit → Diagnose → Fix → Verify**

Do NOT build a SaaS dashboard in V1.

Do NOT build an npm package in V1.

The first goal is a high-quality, portable Skill distributed through GitHub.

---

# 2. Core user experience

The intended experience:

```text
Developer installs Skill
        ↓
Opens their website repository
        ↓
Claude Code / Cursor
        ↓
"Audit my website for agent readiness"
        ↓
Skill discovers website + production URL
        ↓
Crawls website
        ↓
Builds company ground truth
        ↓
Generates buyer-intent questions
        ↓
Tests AI understanding
        ↓
Compares AI answers against ground truth
        ↓
Produces Agent Readiness Report
        ↓
Provides exact fixes
```

A second command/workflow should allow:

```text
"Fix the agent readiness issues."
```

And a third:

```text
"Run the audit again."
```

The system should show whether the score improved.

---

# 3. V1 scope

Keep V1 deliberately small.

### MUST HAVE

1. Website discovery
2. Website crawling
3. Ground-truth extraction
4. Agent-readiness checks
5. Buyer-question generation
6. AI answer evaluation
7. Scoring
8. Human-readable Markdown report
9. Exact actionable fixes
10. Re-run / verification

### SHOULD HAVE

* Inspect source code
* Inspect sitemap.xml
* Inspect robots.txt
* Inspect llms.txt
* Inspect JSON-LD/schema
* Inspect documentation
* Inspect pricing
* Inspect FAQs
* Detect contradictory information
* Detect missing important information

### DO NOT BUILD YET

* SaaS dashboard
* Authentication
* Database
* Billing
* Background workers
* Continuous monitoring
* Browser automation
* 10+ LLM providers
* Automatic deployment
* Complex analytics
* MCP server
* npm CLI
* Enterprise functionality

---

# 4. Repository structure

Create a clean open-source repository:

```text
agent-readiness/
│
├── README.md
├── LICENSE
├── CONTRIBUTING.md
│
├── skills/
│   └── agent-readiness/
│       ├── SKILL.md
│       │
│       ├── references/
│       │   ├── scoring.md
│       │   ├── checks.md
│       │   ├── buyer-prompts.md
│       │   └── report-format.md
│       │
│       └── scripts/
│           ├── crawl.py
│           ├── extract.py
│           └── ...
│
├── examples/
│   └── invideo/
│       └── report.md
│
└── tests/
```

Keep the Skill itself portable.

The Skill should contain the reasoning/instructions.

Scripts should handle deterministic operations such as crawling, parsing and extraction.

---

# 5. Agent Readiness model

Do NOT reduce the product to "does this website have llms.txt?"

The central question is:

> **Can an AI agent correctly understand and recommend this business when helping a potential buyer?**

The audit should evaluate six areas.

## A. Discoverability

Can an AI agent discover the important information?

Check:

* sitemap.xml
* robots.txt
* llms.txt
* crawlability
* canonical URLs
* internal linking
* important pages
* documentation accessibility

Score: 0–100

---

## B. Business Understanding

Can an AI correctly understand:

* What the company does
* Product/service
* Target customer
* Main use cases
* Key capabilities
* Differentiators
* Integrations
* Limitations

Score: 0–100

---

## C. Factual Accuracy

Can an AI retrieve correct facts?

Check:

* pricing
* features
* integrations
* supported models
* product limits
* availability
* API information
* FAQs

Detect contradictory information across pages.

Score: 0–100

---

## D. Buyer Intent

Generate realistic questions a potential customer would ask an AI.

Examples:

```text
What does COMPANY do?

Who is COMPANY for?

What is the best alternative to COMPANY?

How much does COMPANY cost?

Is COMPANY good for [use case]?

Does COMPANY support [capability]?

COMPANY vs [competitor] — which should I choose?

Is COMPANY worth it for a small team?

What are the limitations of COMPANY?
```

The questions must be customized to the company.

Do NOT use only generic SEO questions.

Score based on how accurately the AI can answer these questions using available information.

---

## E. Competitive Positioning

Test questions such as:

```text
COMPANY vs COMPETITOR

What is the best alternative to COMPANY?

When should I choose COMPANY over COMPETITOR?

What makes COMPANY different?

Which product is better for [specific use case]?
```

Determine whether AI understands the company's actual positioning.

Score: 0–100

---

## F. Recommendation Readiness

This is the most important category.

Ask:

> "If a buyer has X requirement, would the AI have enough correct information to recommend this company?"

Measure:

* Relevant recommendation
* Correct use-case matching
* Correct differentiation
* Correct limitations
* Competitive positioning

Score: 0–100

---

# 6. Ground Truth

Before testing AI answers, build a structured representation of what the company actually says.

Example:

```json
{
  "company": "Example",
  "description": "...",
  "products": [],
  "target_customers": [],
  "use_cases": [],
  "features": [],
  "integrations": [],
  "pricing": [],
  "competitors": [],
  "limitations": [],
  "faq": [],
  "sources": []
}
```

Every extracted fact must retain its source URL.

The system should distinguish between:

### Explicit facts

Directly stated by the company.

### Derived facts

Reasonable conclusions from multiple sources.

### Unknown

The website does not provide enough information.

Do NOT hallucinate ground truth.

---

# 7. Website crawler

V1 crawler should collect:

* homepage
* sitemap
* robots.txt
* llms.txt if available
* pricing pages
* product pages
* feature pages
* documentation
* FAQ
* comparison pages
* about page

Prioritize important pages rather than blindly crawling thousands of URLs.

The crawler should output structured page data:

```json
{
  "url": "...",
  "title": "...",
  "content": "...",
  "type": "pricing",
  "links": [],
  "structured_data": []
}
```

Respect robots.txt and reasonable crawl limits.

---

# 8. AI testing

V1 should support a small number of models.

Prefer:

* OpenAI
* Anthropic
* Google

Make providers configurable.

Do not make the product dependent on a single model.

For each buyer question:

```text
Question
   ↓
AI answer
   ↓
Compare against ground truth
   ↓
Evaluate:
  - correctness
  - completeness
  - recommendation
  - hallucination
```

Store the answer and evidence used for evaluation.

---

# 9. Scoring

Create one overall score:

# Agent Readiness Score

Example:

```text
Agent Readiness       78/100

Discoverability       91
Understanding         87
Accuracy              76
Buyer Intent          68
Positioning           71
Recommendation        81
```

The scoring methodology must be deterministic and documented in:

```text
skills/agent-readiness/references/scoring.md
```

Avoid fake precision.

If evidence is insufficient, explicitly say:

> "Insufficient evidence"

instead of inventing a score.

---

# 10. Report

The final output should be Markdown.

Example:

```text
# Agent Readiness Report

Website: invideo.io

Overall: 78/100

## Executive Summary

Your website is highly discoverable by AI agents,
but AI systems may struggle with pricing complexity
and competitive positioning.

## Scores

Discoverability      91/100
Understanding        87/100
Accuracy             76/100
Buyer Intent         68/100
Positioning          71/100
Recommendation       81/100

## Critical Issues

### 🔴 Pricing ambiguity

Problem:
...

Evidence:
...

Impact:
...

Recommended fix:
...

### 🟠 Competitive positioning

...

## What AI Gets Wrong

Question:
"How much does Invideo cost?"

AI answer:
...

Ground truth:
...

Problem:
...

## What's Working

...

## Recommended Fixes

1. ...
2. ...
3. ...

## Sources

...
```

The report should be useful to a developer/product marketer without requiring them to understand the implementation.

---

# 11. Fix mode

The Skill should support:

> "Fix these issues."

But V1 must be conservative.

Before modifying files:

1. Explain the proposed changes.
2. Ask for confirmation if changes are potentially destructive.
3. Prefer creating new/updated documentation over changing application logic.
4. Never invent company facts.

Potential generated fixes:

* `llms.txt`
* FAQ content
* canonical pricing documentation
* comparison pages
* structured data
* documentation
* source-of-truth references
* metadata

Example:

```text
Found:

Pricing information differs between:

/pricing
/help/pricing
/faq

Proposed fix:

Create a canonical pricing source and update
references to point to it.

Files that would change:

- docs/pricing.md
- public/llms.txt

Proceed?
```

---

# 12. Verification

After fixes:

```text
"Run the agent readiness audit again."
```

The Skill should compare:

```text
Before: 64/100
After:  82/100

Improvement: +18
```

Show which issues were fixed and which remain.

---

# 13. Important design principle

Do NOT position this as:

> "SEO for LLMs."

Do NOT make `llms.txt` the central feature.

The positioning is:

> **Agent Readiness: Can AI agents correctly understand, evaluate and recommend your business?**

The website is the source of truth.

The Skill tests the AI's understanding of that source of truth.

---

# 14. First demo

Use:

```text
https://invideo.io
```

as the first public example.

Generate a complete report.

The README should show:

```text
$ audit https://invideo.io

Agent Readiness: 78/100

🔴 4 critical issues
🟠 7 improvements
🟢 18 strengths

See report → examples/invideo/report.md
```

Do not claim numbers until the audit actually produces them.

The Invideo example should demonstrate that the tool can find meaningful issues even on a relatively sophisticated, AI-readable website.

---

# 15. README positioning

The README should immediately explain:

> **AI agents are becoming the new buyers.**
>
> Agent Readiness audits your website by asking the questions your customers ask AI, checking whether AI gets the answers right, and telling you exactly what to fix.

Then:

```text
Website
   ↓
AI buyer questions
   ↓
Ground truth
   ↓
AI evaluation
   ↓
Agent Readiness Report
   ↓
Fixes
```

Keep the README focused on the problem and demo.

---

# 16. Development order

Build in this exact order.

### Phase 1 — Skill skeleton

Create:

* repository
* SKILL.md
* references
* README
* license

Make the Skill usable from Claude Code.

### Phase 2 — Website intelligence

Build:

* crawler
* sitemap parser
* robots parser
* llms.txt parser
* JSON-LD extraction
* page classification
* ground-truth extraction

### Phase 3 — Buyer testing

Build:

* company understanding
* buyer prompt generation
* AI provider abstraction
* answer evaluation

### Phase 4 — Report

Build:

* scoring
* findings
* evidence
* Markdown report

### Phase 5 — Fix mode

Build:

* proposed fixes
* generated documentation
* optional file modifications
* confirmation flow

### Phase 6 — Verification

Build:

* re-run
* before/after comparison
* score improvement

### Phase 7 — Public release

Add:

* Invideo example
* documentation
* contribution guide
* test websites
* GitHub release

---

# 17. Engineering principles

Keep the implementation:

* modular
* provider-agnostic
* deterministic where possible
* evidence-based
* transparent
* easy to extend

Every finding should answer:

```text
What is wrong?
Why does it matter?
What evidence proves it?
What should be changed?
```

Never generate recommendations based purely on an LLM's opinion.

Do not hallucinate company information.

Do not make changes without showing the user what will change.

---

# 18. V1 success criteria

V1 is successful if a developer can:

```text
1. Install the Skill.
2. Point it at their website.
3. Run an audit.
4. Receive a useful report in <5 minutes.
5. Understand exactly why their score is what it is.
6. Get concrete fixes.
7. Apply fixes.
8. Re-run the audit.
9. See measurable improvement.
```

The most important goal is **quality of the audit**, not number of features.

Build the smallest version that makes someone say:

> "Holy shit, I didn't realize ChatGPT was getting THAT wrong about our company."

That is the product.
