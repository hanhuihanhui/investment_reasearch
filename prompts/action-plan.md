# Action Plan Prompt Template

Use this when generating `private/weeks/<week_id>/action_plans.yaml`.

Every plan-level candidate must use:

```yaml
action_id: ""
asset_scope: "holding|watchlist|portfolio"
asset_type: "stock|ETF|cash"
code: ""
name: ""
current_position_pct: ""
action_type: ""
decision: ""
trigger_condition: ""
amount_or_shares: ""
cash_budget: ""
target_position_pct: ""
staged_plan: ""
risk_condition: ""
exit_condition: ""
review_date: ""
evidence_refs: []
policy_refs: []
status: "proposed"
plan_level_candidate: true
trade_order: false
```

Include:

- `comparison_template`
- `cash_plan`
- `candidate_actions`
- `blocked_conclusions`

Do not omit cash planning.
