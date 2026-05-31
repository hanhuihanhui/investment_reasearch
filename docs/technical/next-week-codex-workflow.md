# Next Week Codex Workflow

下周打开新 Codex session 前，先替换本周输入：

```text
private/ocr-fixture/screenshots/holdings.png
private/ocr-fixture/screenshots/watchlist.png
private/ocr-fixture/screenshots/cash.png
private/ocr-fixture/expected.yaml
```

然后复制 `workflows/weekly-review.md` 里的 **Copy-Paste Codex Prompt** 给 Codex。

Codex 应使用仓库内 Skills：

- `screenshot-ocr-confirmation`
- `action-review`
- `stock-evidence-builder`
- `weekly-report-generator`

成功标准：

```bash
python scripts/verify_skills_contract.py
python scripts/verify_weekly_dry_run.py
```

两个验证都通过后，才算本周流程完成。
