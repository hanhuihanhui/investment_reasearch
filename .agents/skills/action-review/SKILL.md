---
name: action-review
description: Review last week's value-investing action plans against the new week's confirmed snapshot. Use when generating review_result.yaml, checking whether candidate actions triggered, executed, expired, or need review.
---

# Action Review

Use this skill for the second-week review workflow.

## Inputs

- Previous week:
  - `private/weeks/<previous_week>/action_plans.yaml`
  - `private/weeks/<previous_week>/weekly_report.md`
- Current week:
  - `private/weeks/<current_week>/confirmed_snapshot.yaml`
  - updated screenshots or `expected.yaml`

## Workflow

1. Read previous candidate actions and blocked/excluded conclusions.
2. Compare current holdings, prices, cash, and watchlist against previous triggers.
3. Generate `private/weeks/<current_week>/review_result.yaml`.
4. Mark each action as:
   - triggered
   - not_triggered
   - executed_by_user
   - expired
   - invalidated
   - needs_user_check.
5. Do not overwrite user-recorded status without explicit user confirmation.
6. Feed review findings into the current week's evidence, quality gate, report, and action plans.

## Output

- `private/weeks/<current_week>/review_result.yaml`
- Updates to current week report and action plans.

## Guardrails

- Review detection is not proof of execution.
- Cash changes are warnings unless the user confirms trades.
- Preserve historical prior-week reports.

## Reference

For review output shape, read `references/review-contract.md`.
