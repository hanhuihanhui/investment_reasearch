# Weekly Report Contract

`action_plans.yaml` must include:

- `comparison_template`
- `cash_plan`
- `candidate_actions`
- `blocked_conclusions`

Each candidate action uses the same fields:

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

`weekly_report.md` must include a decision rationale section where each asset has:

- current facts
- positive evidence
- counter evidence
- discipline constraints
- derived conclusion.
