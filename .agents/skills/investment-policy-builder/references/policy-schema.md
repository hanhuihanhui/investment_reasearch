# Policy Schema Reference

Required structured file:

```yaml
policy_id: "POLICY-balanced-value-v0.1"
version: "0.1"
style: "balanced_value"
scope:
  supported_markets: ["CN_A", "HK"]
  supported_asset_types: ["stock", "ETF"]
  unsupported_asset_types: ["FUND", "US_STOCK", "OTHER"]
position_rules:
  max_single_position_pct: "0.20"
  high_attention_position_pct: "0.18"
  min_cash_reserve_pct: "0.15"
  max_new_buy_per_week_pct: "0.05"
  require_staged_add: true
evidence_rules:
  required_for_trade_actions:
    - market_price
    - valuation
    - financials
    - announcements_news
    - industry_peers
    - counter_evidence
    - exit_conditions
  etf_required_for_trade_actions:
    - tracking_index
    - fund_scale_liquidity
    - fee
    - premium_discount
    - drawdown_volatility
    - portfolio_overlap
    - exit_conditions
```

Policy must support `weekly-report-generator` and `stock-evidence-builder` without additional interpretation.
