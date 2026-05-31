# Weekly Review Workflow

Use this workflow when opening a new Codex session for the next week.

## Skills

Use these repository skills in order:

1. `screenshot-ocr-confirmation`
2. `action-review`
3. `stock-evidence-builder`
4. `weekly-report-generator`

## Required Previous Week Inputs

- `private/weeks/2026-W21/confirmed_snapshot.yaml`
- `private/weeks/2026-W21/evidence_bundle.yaml`
- `private/weeks/2026-W21/quality_gate.yaml`
- `private/weeks/2026-W21/action_plans.yaml`
- `private/weeks/2026-W21/weekly_report.md`
- `private/policies/investment_policy.yaml`

## Required Current Week Inputs

- `private/ocr-fixture/screenshots/holdings.png`
- `private/ocr-fixture/screenshots/watchlist.png`
- `private/ocr-fixture/screenshots/cash.png`
- `private/ocr-fixture/expected.yaml`

## Steps

1. Treat current `expected.yaml` as manual confirmation input unless OCR is explicitly requested.
2. Generate `private/weeks/2026-W22/confirmed_snapshot.yaml`.
3. Compare current snapshot with prior `action_plans.yaml`.
4. Generate `private/weeks/2026-W22/review_result.yaml`.
5. Check which prior triggers fired, which did not, and which need user confirmation.
6. Update current week evidence and sources.
7. Generate current week `quality_gate.yaml`.
8. Generate current week `action_plans.yaml`.
9. Generate current week `weekly_report.md`.
10. Run verification scripts and stop only when they pass.

## Copy-Paste Codex Prompt

```text
你在 /home/hanhui/PersonalProjects/investment_reasearch 仓库中工作。

请按 workflows/weekly-review.md 执行 2026-W22 投资研究复盘流程。

先读取上一周产物：
- private/weeks/2026-W21/confirmed_snapshot.yaml
- private/weeks/2026-W21/evidence_bundle.yaml
- private/weeks/2026-W21/quality_gate.yaml
- private/weeks/2026-W21/action_plans.yaml
- private/weeks/2026-W21/weekly_report.md
- private/policies/investment_policy.yaml

再读取本周新输入：
- private/ocr-fixture/screenshots/holdings.png
- private/ocr-fixture/screenshots/watchlist.png
- private/ocr-fixture/screenshots/cash.png
- private/ocr-fixture/expected.yaml

本周仍然跳过 OCR，把 expected.yaml 作为人工确认输入。

请完成：
1. 生成 private/weeks/2026-W22/confirmed_snapshot.yaml
2. 生成 private/weeks/2026-W22/review_result.yaml
3. 检查上周候选动作是否触发、是否执行、是否需要复盘
4. 更新本周 research_sources.md、evidence_bundle.yaml、quality_gate.yaml、action_plans.yaml、weekly_report.md
5. weekly_report.md 必须包含数据质量、现金处理、统一候选模板、计划级候选、决策依据与推导过程、ETF 结论、被阻塞或剔除结论、下周复盘重点
6. 所有计划级候选必须使用 action_plans.yaml 的统一模板字段
7. 美团-W 03690 继续剔除，除非我明确要求重新纳入
8. 最后运行 python scripts/verify_skills_contract.py 和 python scripts/verify_weekly_dry_run.py；只有验证通过才停止

注意：不要自动交易，不要把 private/ 下真实数据移出私有目录；如需公开数据，请先查公开来源并把链接写入 research_sources.md。
```
