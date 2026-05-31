# Review Contract

`review_result.yaml` should include:

```yaml
review_id: "REV-2026-W22-FROM-2026-W21"
previous_week_id: "2026-W21"
current_week_id: "2026-W22"
previous_action_plan_path: "private/weeks/2026-W21/action_plans.yaml"
current_confirmed_snapshot_path: "private/weeks/2026-W22/confirmed_snapshot.yaml"
items:
  - action_id: ""
    code: ""
    name: ""
    previous_action_type: ""
    trigger_status: "triggered|not_triggered|needs_user_check"
    execution_status: "executed_by_user|not_executed|unknown"
    evidence: ""
    suggested_next_status: ""
cash_review:
  previous_available_cash: ""
  current_available_cash: ""
  detected_change: ""
  status: "matched|changed|needs_user_check"
```
