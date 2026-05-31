---
name: screenshot-ocr-confirmation
description: Convert brokerage app screenshots into trusted confirmed_snapshot input. Use when preparing OCR fixtures, skipping OCR with expected.yaml, validating holdings/watchlist/cash screenshots, or generating confirmed_snapshot.yaml.
---

# Screenshot OCR Confirmation

Use this skill to turn screenshots into trusted weekly input. The first version may skip OCR and use `private/ocr-fixture/expected.yaml` as the manual confirmation source.

## Inputs

- Screenshot directory:
  - `private/ocr-fixture/screenshots/`
- Manual expected input:
  - `private/ocr-fixture/expected.yaml`
- Domain model:
  - `docs/technical/value-investing-domain-model.md`

## Workflow

1. Confirm three screenshot types exist: holdings, watchlist, cash.
2. If OCR is skipped, explicitly state `expected.yaml` is treated as user-confirmed input.
3. Normalize market and currency values while preserving raw values.
4. Generate `private/weeks/<week_id>/confirmed_snapshot.yaml`.
5. Calculate:
   - market value total
   - cash percentage
   - position percentages
   - duplicate lots such as repeated ETF rows.

## Output

- `private/weeks/<week_id>/confirmed_snapshot.yaml`
- Update `private/weeks/<week_id>/week_run.yaml`

## Guardrails

- OCR draft is never trusted until user confirmation.
- Real screenshots and confirmed snapshots stay under `private/`.
- Do not infer missing holdings from public data.

## Reference

For expected input format, read `references/expected-yaml-format.md`.
