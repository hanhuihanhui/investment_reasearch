# Evidence Contract

Evidence output lives in:

```text
private/weeks/<week_id>/research_sources.md
private/weeks/<week_id>/evidence_bundle.yaml
private/weeks/<week_id>/quality_gate.yaml
```

Use `EVR-<week>-<market>-<code>` IDs for researched evidence.

Each researched stock evidence item must include:

```yaml
evidence_id: "EVR-2026W21-CN_A-600900"
stock_code: "600900"
stock_name: "长江电力"
source: "holding|watchlist"
recommendation_allowed: true
preferred_action_bias: "hold|observe|conditional_add|conditional_reduce"
dimensions:
  market_price: ""
  valuation: ""
  financials: ""
  announcements_news: ""
  industry_peers: ""
  counter_evidence: ""
  exit_conditions: ""
```

ETF evidence uses ETF-specific dimension names in the same `dimensions` mapping.
