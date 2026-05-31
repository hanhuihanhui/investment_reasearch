# Weekly Research Workflow

Use this workflow to generate a weekly value-investing report from screenshots or manual fixture input.

## Skills

Use these repository skills in order:

1. `screenshot-ocr-confirmation`
2. `investment-policy-builder`
3. `stock-evidence-builder`
4. `weekly-report-generator`

## Steps

1. Confirm or create `private/weeks/<week_id>/`.
2. Read `private/ocr-fixture/expected.yaml` as manual confirmation input if OCR is skipped.
3. Generate `confirmed_snapshot.yaml`.
4. Ensure policy exists under `private/policies/`.
5. Build or update `research_sources.md`.
6. Build or update `evidence_bundle.yaml`.
7. Update `quality_gate.yaml`.
8. Generate `action_plans.yaml` using the unified template.
9. Generate `weekly_report.md`.
10. Run:

```bash
python scripts/verify_skills_contract.py
python scripts/verify_weekly_dry_run.py
```

Stop only when verification passes.
