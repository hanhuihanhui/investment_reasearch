---
name: weekly-report-generator
description: Generate the weekly value-investing report and action_plans.yaml from confirmed snapshot, policy, evidence bundle, and quality gates. Use when producing weekly_report.md, action_plans.yaml, or updating plan-level candidate actions.
---

# Weekly Report Generator

Use this skill to generate the weekly report and plan-level candidate actions.

## Inputs

- `private/weeks/<week_id>/confirmed_snapshot.yaml`
- `private/policies/investment_policy.yaml`
- `private/weeks/<week_id>/evidence_bundle.yaml`
- `private/weeks/<week_id>/quality_gate.yaml`
- `private/weeks/<week_id>/research_sources.md`

## Workflow

1. Read the quality gate first.
2. Generate `action_plans.yaml` using the unified comparison template.
3. Generate `weekly_report.md`.
4. In the report, always include:
   - data quality and risk gates
   - cash handling
   - unified candidate template
   - plan-level candidate actions
   - decision rationale and derivation process
   - ETF conclusions, if any
   - blocked or excluded conclusions
   - next review focus.
5. Run repository verification scripts.

## Output

- `private/weeks/<week_id>/action_plans.yaml`
- `private/weeks/<week_id>/weekly_report.md`

## Guardrails

- Candidate actions are not automatic trade orders.
- Every candidate must include trigger, amount/shares, target position, staged plan, risk, exit, review date, evidence refs, and policy refs.
- Clearly mark blocked and excluded names.
- Do not spend all cash just because cash is available.

## Reference

For output requirements, read `references/report-contract.md`.
