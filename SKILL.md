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

The user will interact with this skill using pseudo-commands. When you see these commands, immediately execute the corresponding workflow without engaging in normal conversational pleasantries.

### `/llmbuys audit [url]`
Run the full audit workflow. If a URL is provided, use it as the target.

### `/llmbuys fix`
Run the fix workflow to resolve issues found in the audit.

### `/llmbuys verify`
Run the verification workflow to compare before/after scores.

## Installation

```bash
npx skills add kirtanchandak/llmbuys
```

## Full documentation

See [skills/agent-readiness/SKILL.md](skills/agent-readiness/SKILL.md) for complete instructions.
