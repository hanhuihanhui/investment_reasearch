---
name: stock-evidence-builder
description: Build public-source evidence bundles for A-share, HK stock, and ETF research. Use when updating evidence_bundle.yaml, research_sources.md, quality_gate.yaml, or deciding whether a security has enough evidence for action plans.
---

# Stock Evidence Builder

Use this skill to build evidence for weekly value-investing research.

## Inputs

- `private/weeks/<week_id>/confirmed_snapshot.yaml`
- `private/policies/investment_policy.yaml`
- Existing `private/weeks/<week_id>/research_sources.md`, if present.
- User-selected research scope.

## Workflow

1. Identify in-scope securities:
   - holdings
   - watchlist names selected by the user
   - ETF if policy supports ETF.
2. Browse current public sources for financial, valuation, announcement, industry, and risk evidence.
3. Record source links in `research_sources.md`.
4. Update `evidence_bundle.yaml`.
5. Mark each security as:
   - researched and action-eligible
   - observe only
   - excluded by user
   - blocked for missing evidence.
6. Update `quality_gate.yaml`.

## Output

- `private/weeks/<week_id>/research_sources.md`
- `private/weeks/<week_id>/evidence_bundle.yaml`
- `private/weeks/<week_id>/quality_gate.yaml`

## Required Evidence

For stocks:
- market price
- valuation
- financials
- announcements/news
- industry/peers
- counter evidence
- exit conditions

For ETFs:
- tracking index
- fund scale/liquidity
- fee
- premium/discount
- drawdown/volatility
- portfolio overlap
- exit conditions

## Guardrails

- Browse for current public data before updating evidence.
- Cite source URLs in `research_sources.md`.
- Clearly distinguish evidence from recommendations.
- Do not generate trade candidates for excluded securities.

## Reference

For evidence fields, read `references/evidence-contract.md`.
