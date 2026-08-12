# Buyer Prompt Templates

This document contains the buyer question templates used to generate company-specific buyer questions.

When generating questions, always replace `[COMPANY]`, `[COMPETITOR]`, `[USE_CASE]`, `[FEATURE]`, etc. with real values from the ground truth.

Do NOT use generic templates verbatim. Every question must be specific to the company being audited.

---

## Category 1: Basic Understanding

These test whether AI understands what the company does.

```
What does [COMPANY] do?
Who is [COMPANY] for?
What can I use [COMPANY] for?
What is [COMPANY] and how does it work?
Is [COMPANY] a [CATEGORY] tool?
What type of company is [COMPANY]?
```

**Customize:** Replace `[CATEGORY]` with the actual product category (e.g. "video editing", "CRM", "email marketing").

---

## Category 2: Pricing

These test whether AI has accurate pricing information.

```
How much does [COMPANY] cost?
What is the cheapest plan for [COMPANY]?
Does [COMPANY] have a free plan?
How much does [COMPANY] cost for a team of [N] people?
Is [COMPANY] worth it at [PRICE]?
What do I get on the [COMPANY] [PLAN_NAME] plan?
Does [COMPANY] offer annual discounts?
```

**Customize:** Use real plan names and prices from ground truth to generate follow-up verification questions.

---

## Category 3: Features and capabilities

These test whether AI knows the actual feature set.

```
Does [COMPANY] support [FEATURE]?
Can [COMPANY] do [CAPABILITY]?
What are the main features of [COMPANY]?
Does [COMPANY] have [SPECIFIC_FEATURE] like [COMPETITOR] does?
What does [COMPANY] NOT support?
Can I use [COMPANY] to [USE_CASE]?
```

**Customize:** Pull 3–5 specific features from ground truth. Generate both "does X have Y?" questions where Y exists AND where Y does not exist (to test for hallucination).

---

## Category 4: Integrations

These test whether AI knows the integration ecosystem.

```
Does [COMPANY] integrate with [TOOL]?
What tools does [COMPANY] work with?
Can I connect [COMPANY] to [TOOL]?
Does [COMPANY] have a [TOOL] integration?
Does [COMPANY] have a Zapier integration?
Does [COMPANY] have an API?
```

**Customize:** Use real integrations from ground truth. Test 2–3 real integrations and 1–2 integrations that do NOT exist (to detect hallucination).

---

## Category 5: Use case fit

These test whether AI can accurately match the product to specific buyer scenarios.

```
Is [COMPANY] good for [USE_CASE]?
Can a [ROLE] use [COMPANY]?
Is [COMPANY] suitable for [COMPANY_SIZE] teams?
Is [COMPANY] good for [INDUSTRY]?
Would [COMPANY] work for [SCENARIO]?
Is [COMPANY] overkill for [SIMPLE_USE_CASE]?
```

**Customize:** Use real use cases from ground truth. Include both use cases the product is designed for AND use cases it's NOT designed for.

---

## Category 6: Limitations

These test whether AI correctly understands what the product can't do.

```
What are the limitations of [COMPANY]?
What can't [COMPANY] do?
What is [COMPANY] bad at?
Are there any reasons NOT to use [COMPANY]?
What are the downsides of [COMPANY]?
Is [COMPANY] missing any important features compared to [COMPETITOR]?
```

**Customize:** Use real limitations from ground truth (if any are mentioned). If the company doesn't mention limitations, this is itself a finding.

---

## Category 7: Competitive comparison

These test whether AI can answer comparison questions accurately.

```
[COMPANY] vs [COMPETITOR] — which should I choose?
What is the best alternative to [COMPANY]?
Why would I choose [COMPANY] over [COMPETITOR]?
What makes [COMPANY] different from [COMPETITOR]?
Is [COMPANY] better than [COMPETITOR] for [USE_CASE]?
When should I use [COMPETITOR] instead of [COMPANY]?
```

**Customize:** Use 2–3 real competitors from ground truth. Generate one question per competitor.

---

## Category 8: Recommendation scenarios

These are the most important — they test recommendation readiness.

```
I'm a [ROLE] at a [COMPANY_SIZE] company and I need to [GOAL]. Should I use [COMPANY]?
My team needs [REQUIREMENT]. Is [COMPANY] the right choice?
I'm currently using [COMPETITOR] and thinking of switching to [COMPANY]. Should I?
Is [COMPANY] worth it for a solo [ROLE]?
We have a budget of [BUDGET]. Is [COMPANY] within our budget and the right fit?
I need something that does [FEATURE_A] and [FEATURE_B]. Does [COMPANY] fit?
```

**Customize:** Create 2–3 realistic buyer personas from ground truth target customers. Generate one scenario per persona.

---

## Question generation rules

1. **Minimum 10 questions, maximum 15** per audit.
2. **Cover all 8 categories** — at least 1 question per category.
3. **At least 2 questions must test for hallucination** (asking about features/integrations that do NOT exist).
4. **At least 2 questions must be recommendation scenarios** (Category 8).
5. **Questions must use the real company name** — not "[COMPANY]".
6. **Questions must be realistic** — the kind a real buyer would actually ask an AI assistant.
