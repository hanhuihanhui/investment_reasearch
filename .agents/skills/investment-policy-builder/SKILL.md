---
name: investment-policy-builder
description: Build or update the user's value-investing policy for this repository. Use when creating investment_policy.md/yaml, changing position limits, cash reserve rules, ETF handling, or validating action plans against investing discipline.
---

# Investment Policy Builder

Use this skill to create or update the personal value-investing policy used by the weekly research pipeline.

## Inputs

- Existing policy, if present:
  - `private/policies/investment_policy.md`
  - `private/policies/investment_policy.yaml`
- Current domain model:
  - `docs/technical/value-investing-domain-model.md`
- User changes to cash reserve, max position, ETF scope, or trade discipline.

## Workflow

1. Read existing policy files if present.
2. Preserve user-owned rules unless the user explicitly changes them.
3. Update both human-readable Markdown and structured YAML.
4. Keep policy compatible with `ActionPlan` fields in the domain model.
5. Ensure action plans can be validated against:
   - max single position
   - high-attention position line
   - minimum cash reserve
   - single-week new buy cap
   - staged add requirement
   - ETF-specific evidence rules

## Output

- `private/policies/investment_policy.md`
- `private/policies/investment_policy.yaml`

## Guardrails

- Do not create automatic trading rules.
- Do not loosen risk gates silently.
- Do not overwrite historical policy versions used by prior reports without noting the version change.
- Keep real policy files in `private/`.

## Reference

For the structured format, read `references/policy-schema.md`.
