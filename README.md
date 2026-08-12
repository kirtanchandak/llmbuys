# llmbuys

**AI agents are becoming the new buyers.**

llmbuys audits your website by asking the questions your customers ask AI, checking whether AI gets the answers right, and telling you exactly what to fix.

```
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

---

## The problem

When a potential customer asks ChatGPT, Claude, or Gemini about your product, does the AI get it right?

Does it know your pricing? Your use cases? How you compare to competitors? Your limitations?

Most companies have no idea. llmbuys finds out — and tells you exactly what to fix.

---

## Install

```bash
npx skills add kirtanchandak/llmbuys
```

Works with Claude Code, Cursor, Codex, Copilot, Windsurf, and more.

---

## Usage

Once installed, open your website's repository in your AI agent and use the following commands:

### `/llmbuys audit [url]`
Run the full agent readiness audit. 
You can provide a specific URL, or just run `/llmbuys audit` and it will try to find your production URL automatically.

The skill will:

1. Discover your production URL
2. Crawl your website
3. Build a ground truth of what your company actually says
4. Generate buyer questions customized to your company
5. Test AI understanding against ground truth
6. Score 6 readiness categories
7. Produce an actionable Markdown report

---

## Example output

```
Agent Readiness Report — invideo.io

Overall: 78/100

Discoverability      91/100
Understanding        87/100
Accuracy             76/100
Buyer Intent         68/100
Positioning          71/100
Recommendation       81/100

🔴 4 critical issues
🟠 7 improvements
🟢 18 strengths

See → examples/invideo/report.md
```

---

### `/llmbuys fix`

After the audit, this command enters fix mode.
The skill proposes specific fixes — new `llms.txt`, canonical pricing docs, FAQ content, structured data — and asks for confirmation before changing anything.

---

### `/llmbuys verify`

Re-runs the audit to show a before/after comparison:

```
Before: 64/100
After:  82/100

Improvement: +18
```

---

## What gets audited

### A. Discoverability
Can an AI agent find the important information? Checks sitemap.xml, robots.txt, llms.txt, crawlability, canonical URLs, internal linking.

### B. Business Understanding
Can an AI correctly describe what the company does, who it's for, and what makes it different?

### C. Factual Accuracy
Does AI retrieve correct pricing, features, integrations, limits, and availability? Detects contradictions.

### D. Buyer Intent
Tests realistic questions buyers ask AI assistants. Customized to your company — not generic SEO questions.

### E. Competitive Positioning
Does AI understand how you compare to competitors? Can it answer "X vs Y" questions correctly?

### F. Recommendation Readiness
The most important category. If a buyer has a specific requirement, does AI have enough correct information to recommend you?

---

## Design principles

- **Evidence-based** — every finding cites the source
- **No hallucination** — unknown stays unknown
- **Conservative fixes** — always shows what will change before changing it
- **Agent-native** — runs entirely inside your AI agent, no external services needed

---

## Install badge

```markdown
[![llmbuys](https://skills.sh/b/kirtanchandak/llmbuys)](https://skills.sh/kirtanchandak/llmbuys)
```

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

## License

MIT — see [LICENSE](LICENSE).
