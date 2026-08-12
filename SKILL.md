---
name: llmbuys
description: >
  Audit your website for AI agent readiness. Tests whether AI agents can
  correctly understand, evaluate, and recommend your business to potential buyers.
version: 1.0.0
tags:
  - marketing
  - agent-workflows
  - seo
  - ai-readiness
agents:
  - claude-code
  - cursor
  - codex
  - github-copilot
  - windsurf
  - gemini
  - cline
---

# llmbuys — Agent Readiness Skill

AI agents are becoming the new buyers. When a customer asks ChatGPT or Claude about your product, does the AI get it right?

This skill audits your website by asking the questions your customers ask AI, checking whether AI gets the answers right, and telling you exactly what to fix.

## How to use this skill

Read the full instructions in `skills/agent-readiness/SKILL.md`.

### Quick start

When a user asks any of the following, run the full audit workflow:

- "Audit my website for agent readiness"
- "Check my website's AI readiness"
- "Run an agent readiness audit"
- "How well does AI understand my website?"

### Fix mode

When a user asks:

- "Fix the agent readiness issues"
- "Fix the issues from the audit"

Run the fix workflow from `skills/agent-readiness/SKILL.md`.

### Verification

When a user asks:

- "Run the audit again"
- "Re-run the agent readiness audit"
- "Did my score improve?"

Run the verification workflow from `skills/agent-readiness/SKILL.md`.

## Installation

```bash
npx skills add kirtanchandak/llmbuys
```

## Full documentation

See [skills/agent-readiness/SKILL.md](skills/agent-readiness/SKILL.md) for complete instructions.
