# Weekly Review Prompt Template

Use this when generating `review_result.yaml` for a new week.

Inputs:

- previous `action_plans.yaml`
- previous `weekly_report.md`
- current `confirmed_snapshot.yaml`

For each prior action:

- Did trigger condition occur?
- Is there evidence the user executed it?
- Did cash or holdings change consistently?
- Should the action remain proposed, expire, become needs_review, or be invalidated?

Rules:

- Do not overwrite user-recorded status without confirmation.
- Cash differences are warnings, not proof of trade.
- Generate a review summary before current-week new decisions.
