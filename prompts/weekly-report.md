# Weekly Report Prompt Template

Use this when generating `private/weeks/<week_id>/weekly_report.md`.

Required inputs:

- `confirmed_snapshot.yaml`
- `investment_policy.yaml`
- `evidence_bundle.yaml`
- `quality_gate.yaml`
- `action_plans.yaml`
- `research_sources.md`

Required report sections:

1. 数据质量和风险门槛
2. 统一候选模板
3. 现金处理
4. 可作为计划级候选操作的结论
5. 决策依据与推导过程
6. ETF 结论
7. 被阻塞或剔除的结论
8. 下周复盘重点

Rules:

- State quality gate before operation conclusions.
- Every candidate action must reference an action ID from `action_plans.yaml`.
- Every decision rationale must include current facts, positive evidence, counter evidence, discipline constraints, and derived conclusion.
- Candidate actions are not automatic trade orders.
