---
name: agent-readiness
description: >
  Audit your website for AI agent readiness. Tests whether AI agents can
  correctly understand, evaluate, and recommend your business to potential buyers.
version: 1.0.0
---

# Agent Readiness Skill

## What this skill does

This skill audits a company's production website to determine how well AI agents can understand, evaluate, compare, and recommend the business when helping a potential buyer.

The central question is:

> **Can an AI agent correctly understand and recommend this business when helping a potential buyer?**

The audit evaluates six areas: Discoverability, Business Understanding, Factual Accuracy, Buyer Intent, Competitive Positioning, and Recommendation Readiness.

---

## Core loop

```
/llmbuys audit → /llmbuys fix → /llmbuys verify
```

---

## Commands and Triggers

The user will interact with this skill using pseudo-commands. When you see these commands, DO NOT engage in conversational pleasantries. Immediately acknowledge the command and begin the workflow.

- **`/llmbuys audit [url]`** → Trigger **WORKFLOW 1: Full Audit**. Use the provided URL if available.
- **`/llmbuys fix`** → Trigger **WORKFLOW 2: Fix Mode**.
- **`/llmbuys verify`** → Trigger **WORKFLOW 3: Verification**.

You should also activate these workflows if the user asks in natural language (e.g., "audit my website", "fix the issues").

---

## WORKFLOW 1: Full Audit

Follow these steps exactly. Do not skip steps.

### Step 1 — Discover the website

Look for the production URL in this order:

1. Check if the user has provided a URL explicitly
2. Look in the current repository for: `package.json` (homepage field), `.env`, `.env.production`, `vercel.json`, `netlify.toml`, `next.config.js`, `README.md`
3. Ask the user: "What is the production URL of your website?"

Record the URL. This is your target.

### Step 2 — Crawl the website

Run the crawler script:

```bash
cd skills/agent-readiness/scripts
pip install -r requirements.txt -q
python crawl.py --url <PRODUCTION_URL> --output ../../../.llmbuys/crawl.json
```

The crawler will:
- Fetch homepage, sitemap.xml, robots.txt, llms.txt (if available)
- Discover and fetch up to 50 important pages (pricing, product, features, docs, FAQ, comparison, about)
- Output structured JSON with page content, type classification, and links

If the crawl fails, tell the user what failed and ask them to check if the URL is accessible.

### Step 3 — Extract ground truth

Run the extraction script:

```bash
python extract.py --crawl ../../../.llmbuys/crawl.json --output ../../../.llmbuys/ground_truth.json
```

This extracts structured data (JSON-LD, meta tags, headings, prices, feature lists) from the crawled pages.

Then YOU (the AI agent) read `.llmbuys/crawl.json` and `.llmbuys/ground_truth.json` and build a complete ground truth by reasoning over the content:

```json
{
  "company": "<name>",
  "description": "<what the company does>",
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

**Rules for ground truth:**
- Tag every fact as `explicit` (directly stated), `derived` (reasonable conclusion from multiple sources), or `unknown` (website doesn't say)
- Every fact must include the source URL
- Do NOT invent facts. If the website doesn't say it, mark it `unknown`
- Do NOT hallucinate pricing, features, or limitations

### Step 4 — Run discoverability checks

Read `.llmbuys/crawl.json` and evaluate:

**Check each of the following. Score each as: Pass (full points) / Partial (half points) / Fail (0 points)**

See `references/checks.md` for the full check list and scoring rubric.

Record findings with: what was checked, what was found, evidence (URL + quote), score.

### Step 5 — Generate buyer questions

Using the ground truth, generate 10–15 buyer questions customized to this specific company.

Use `references/buyer-prompts.md` as your template library.

**Rules:**
- Questions must be specific to this company — use the actual company name, actual competitors, actual use cases
- Mix question types: pricing, use case fit, comparison, limitations, recommendation
- Do NOT use generic questions like "What does this company do?" — make them specific

Example for a video editing tool:
- "How much does [Company] cost for a team of 5?"
- "Is [Company] better than CapCut for short-form social content?"
- "Can [Company] export in 4K?"
- "Does [Company] work without an internet connection?"

### Step 6 — Evaluate AI answers

For each buyer question, answer it yourself AS IF you were a buyer's AI assistant who has NOT seen the crawled content — simulate what an AI would say based on general knowledge.

Then compare your simulated AI answer against the ground truth.

For each question, evaluate:
- **Correctness** (0–10): Is the answer factually accurate?
- **Completeness** (0–10): Does it cover the key points?
- **Recommendation quality** (0–10): Would it help a buyer make a good decision?
- **Hallucination** (boolean): Did the answer invent facts not in the ground truth?

Record the question, simulated AI answer, ground truth, and evaluation scores.

### Step 7 — Score the six categories

See `references/scoring.md` for the exact scoring methodology.

Compute scores for:
- Discoverability (0–100)
- Business Understanding (0–100)
- Factual Accuracy (0–100)
- Buyer Intent (0–100)
- Competitive Positioning (0–100)
- Recommendation Readiness (0–100)

Overall score = weighted average (see `references/scoring.md` for weights).

If evidence is insufficient for a category, mark it "Insufficient evidence" — do NOT invent a score.

### Step 8 — Generate the report

Generate the full Markdown report following the template in `references/report-format.md`.

Save it to:
```
.llmbuys/report.md
```

Also save a snapshot with timestamp:
```
.llmbuys/reports/report-<YYYY-MM-DD>.md
```

Tell the user:
> "Agent Readiness Report generated → .llmbuys/report.md"
> "Overall score: X/100"
> "🔴 N critical issues | 🟠 N improvements | 🟢 N strengths"

---

## WORKFLOW 2: Fix Mode

When the user types `/llmbuys fix` or asks to fix issues, follow this process.

### Step 1 — Read the latest report

Read `.llmbuys/report.md`. If it doesn't exist, run Workflow 1 first.

### Step 2 — Identify fixable issues

For each 🔴 Critical and 🟠 Improvement issue, determine what can be fixed:

| Issue type | Possible fix |
|---|---|
| No llms.txt | Generate `llms.txt` from ground truth |
| Missing FAQ | Draft FAQ content |
| Pricing ambiguity | Generate canonical pricing doc |
| No comparison pages | Draft comparison page content |
| Missing structured data | Generate JSON-LD snippets |
| Contradictory information | Flag the conflicts, propose canonical source |
| Weak meta descriptions | Suggest improved meta descriptions |
| Missing documentation | Propose documentation structure |

### Step 3 — Propose changes

For each fix, show:

```
Found: [problem description]

Evidence: [source URL + quote]

Proposed fix: [exactly what will be created/changed]

Files that would change:
- [file path]

Proceed? (yes/no)
```

**Rules:**
- Never invent company facts in the fixes
- Only write facts that are in the ground truth
- For `unknown` facts, note them as gaps without filling them in
- Always ask for confirmation before creating or modifying files

### Step 4 — Apply confirmed fixes

For each confirmed fix:
- Create or update the file
- Note the change in `.llmbuys/fixes.md`

---

## WORKFLOW 3: Verification

When the user types `/llmbuys verify` or asks to re-run the audit:

### Step 1 — Check for previous report

Read `.llmbuys/report.md` for the previous score.

### Step 2 — Run the full audit again

Follow Workflow 1 completely.

### Step 3 — Compare scores

Show before/after comparison:

```
Agent Readiness — Before vs After

                  Before    After    Change
Overall           64/100    82/100   +18 ✅

Discoverability   71/100    91/100   +20 ✅
Understanding     80/100    85/100   +5  ✅
Accuracy          60/100    78/100   +18 ✅
Buyer Intent      55/100    72/100   +17 ✅
Positioning       62/100    80/100   +18 ✅
Recommendation    58/100    86/100   +28 ✅

Issues resolved: [list]
Issues remaining: [list]
```

---

## Important rules

1. **Never hallucinate company facts.** If the website doesn't say it, mark it unknown.
2. **Never modify files without showing the user what will change.**
3. **Never invent scores.** If evidence is insufficient, say so.
4. **Always cite sources.** Every finding must link to the page where the evidence was found.
5. **Be conservative with fixes.** Prefer creating new documentation over modifying application logic.
6. **Respect robots.txt.** The crawler is configured to do this, but flag any crawl restrictions in the report.

---

## Reference files

- `references/scoring.md` — Detailed scoring methodology
- `references/checks.md` — Full list of checks per category
- `references/buyer-prompts.md` — Buyer question templates
- `references/report-format.md` — Report Markdown template

## Scripts

- `scripts/crawl.py` — Website crawler (deterministic)
- `scripts/extract.py` — Structured data extractor (deterministic)
- `scripts/requirements.txt` — Python dependencies
