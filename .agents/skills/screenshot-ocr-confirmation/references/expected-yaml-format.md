# Expected YAML Format

Manual OCR fixture input:

```yaml
screenshots:
  holdings:
    path: "private/ocr-fixture/screenshots/holdings.png"
    present: true
  watchlist:
    path: "private/ocr-fixture/screenshots/watchlist.png"
    present: true
  cash:
    path: "private/ocr-fixture/screenshots/cash.png"
    present: true
expected:
  holdings:
    - stock_code: "600900"
      stock_name: "长江电力"
      market: "上海A股"
      quantity: "2000"
      cost_price: "25.308"
      latest_price: "26.560"
      market_value: "53120.00"
      unrealized_pnl: "2503.96"
      currency: "人民币"
  watchlist:
    - stock_code: "600036"
      stock_name: "招商银行"
      latest_price: "37.02"
  cash:
    - currency: "人民币"
      available_cash: "212249.35"
      total_assets: "768528.15"
```

For OCR fixture tests, values should match screenshot-visible text. For confirmed snapshots, normalize markets to `CN_A` or `HK` and currency to `CNY`, `HKD`, or `USD`.
