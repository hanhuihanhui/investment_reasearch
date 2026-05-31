# Domain Model: Value Investing Research Pipeline

日期：2026-05-24

状态：Domain Model v1，供实现和评审使用

对应文档：

- PRD：[../prd/PRD-value-investing-research-pipeline.md](../prd/PRD-value-investing-research-pipeline.md)
- 技术方案：[value-investing-research-pipeline-tech-design.md](value-investing-research-pipeline-tech-design.md)
- Why-first 技术方案：[value-investing-research-pipeline-tech-design-why.md](value-investing-research-pipeline-tech-design-why.md)

## 1. Purpose

本文件固化第一版的领域模型、schema 边界、状态机、不变量和文件落点。它的目标是让后续实现可以直接按 Pydantic model、CLI 输入输出和 golden files 推进，而不是在代码阶段重新发明字段。

第一版领域模型服务一个核心闭环：

1. 输入三类截图。
2. OCR 生成草稿。
3. 用户人工确认。
4. 拉取和整理研究证据。
5. 运行质量门禁。
6. Codex 生成周报和候选操作。
7. 用户标记操作状态。
8. 下一周用新截图做复盘校验。

## 2. Modeling Principles

### 2.1 Trust Levels

领域模型必须区分数据可信度：

| Trust Level | Meaning | Can Drive Report | Can Drive Action |
| --- | --- | --- | --- |
| `raw` | 原始截图、OCR 原始输出、第三方原始响应 | No | No |
| `draft` | 程序初步解析结果，未人工确认 | No | No |
| `confirmed` | 用户人工确认后的持仓、自选和现金 | Yes | Yes |
| `derived` | 基于 confirmed 和数据源计算出的证据、门禁、复盘差异 | Yes | Conditional |
| `user_recorded` | 用户手工标记的操作状态和备注 | Yes | Yes |

核心原则：`raw` 和 `draft` 不能直接进入正式周报或候选操作。只有 `confirmed`、受 schema 校验的 `derived`、以及 `user_recorded` 可以进入正式输出。

### 2.2 Decimal Money and Quantity

价格、金额、盈亏和仓位比例在实现中应使用 `Decimal` 或保存为字符串后转 `Decimal`，不要用二进制浮点作为持久化格式。YAML/JSON 文件中建议保存为字符串，避免精度和序列化差异。

示例：

```yaml
cost_price: "1600.00"
latest_price: "1700.00"
market_value: "170000.00"
target_position_pct: "0.10"
```

### 2.3 Stable IDs

跨周复盘依赖稳定 ID。ID 不应由数据库自增生成，而应由可重复字段构造。

推荐格式：

| Entity | ID Format |
| --- | --- |
| ScreenshotInput | `SCR-<week_id>-<type>-<index>` |
| OcrDraft | `OCR-<week_id>-<screenshot_type>-<engine>` |
| StockEvidence | `EV-<week_id>-<market>-<stock_code>` |
| ActionPlan | `ACT-<week_id>-<market>-<stock_code>-<sequence>` |
| ReviewResult | `REV-<new_week_id>-FROM-<previous_week_id>` |

ID 中的 `week_id` 使用 ISO week 格式，例如 `2026-W22`。

## 3. Bounded Contexts

| Context | Owns | Produces | Must Not Do |
| --- | --- | --- | --- |
| Input Capture | 截图文件、截图类型、文件 hash | `ScreenshotInput` | 不解释投资含义 |
| OCR | OCR 引擎输出、文本框、置信度 | `OcrDraft` | 不生成可信持仓 |
| Confirmation | 人工确认后的持仓、自选、现金 | `ConfirmedSnapshot` | 不自动覆盖用户确认 |
| Investment Policy | 投资纪律文本和结构化规则 | `InvestmentPolicy` | 不根据行情临时改规则 |
| Market Data | 外部数据源响应和标准化引用 | `MarketDataSnapshot`、`SourceRef` | 不生成买卖建议 |
| Evidence | 逐股证据维度和缺失项 | `EvidenceBundle`、`StockEvidence` | 不绕过缺失维度 |
| Quality Gate | 数据、证据、policy 的阻塞判断 | `QualityGateResult` | 不写自然语言周报 |
| Reporting | Prompt context、周报、操作草案 | `WeeklyReport`、`ActionPlan` | 不接交易接口 |
| Review | 用户状态、跨周持仓现金校验 | `ReviewResult` | 不自动修改用户记录 |

## 4. Entity Overview

```mermaid
erDiagram
    WeekRun ||--o{ ScreenshotInput : has
    ScreenshotInput ||--o| OcrDraft : produces
    WeekRun ||--o| ConfirmedSnapshot : confirms
    ConfirmedSnapshot ||--o{ Holding : contains
    ConfirmedSnapshot ||--o{ WatchItem : contains
    ConfirmedSnapshot ||--o| CashSnapshot : contains
    WeekRun ||--o| EvidenceBundle : builds
    EvidenceBundle ||--o{ StockEvidence : contains
    StockEvidence ||--o{ EvidenceDimension : has
    WeekRun ||--o| QualityGateResult : validates
    WeekRun ||--o{ ActionPlan : proposes
    ReviewResult ||--o{ ActionReviewItem : checks
```

## 5. Common Types and Enums

### 5.1 Primitive Aliases

| Alias | Runtime Type | Persisted Type | Notes |
| --- | --- | --- | --- |
| `WeekId` | string | string | Regex `^\\d{4}-W\\d{2}$` |
| `StockCode` | string | string | Preserve leading zeroes |
| `DecimalString` | Decimal | string | Money, price, pct |
| `IsoDate` | date | string | `YYYY-MM-DD` |
| `IsoDateTime` | datetime | string | ISO-8601 |
| `FilePath` | Path | string | Relative to repo root unless absolute |
| `Sha256` | string | string | Lowercase hex |

### 5.2 Enums

```yaml
ScreenshotType:
  - holdings
  - watchlist
  - cash

Market:
  - CN_A
  - HK
  - OTHER

WeekRunStatus:
  - initialized
  - screenshots_ready
  - ocr_draft_ready
  - confirmed
  - data_fetched
  - evidence_ready
  - blocked
  - prompt_context_ready
  - reported
  - reviewed

OcrEngine:
  - paddleocr
  - tesseract
  - manual

TrustLevel:
  - raw
  - draft
  - confirmed
  - derived
  - user_recorded

EvidenceDimensionName:
  - market_price
  - valuation
  - financials
  - announcements_news
  - industry_peers
  - counter_evidence
  - exit_conditions

EvidenceDimensionStatus:
  - present
  - missing
  - partial
  - manual

GateStatus:
  - pass
  - warn
  - block

ActionType:
  - hold
  - add
  - reduce
  - sell
  - clear
  - observe
  - start_position
  - staged_position

ActionStatus:
  - proposed
  - accepted
  - rejected
  - executed
  - expired
  - needs_review
  - invalidated

ReviewItemStatus:
  - matched
  - changed
  - missing_in_new_snapshot
  - unexpected_new_holding
  - cash_mismatch
  - needs_user_check
```

## 6. Core Schemas

Schema examples are YAML-shaped, but implementation should use Pydantic models with strict validation.

### 6.1 WeekRun

`WeekRun` is the top-level manifest for a weekly workflow.

```yaml
WeekRun:
  week_id: WeekId
  status: WeekRunStatus
  created_at: IsoDateTime
  updated_at: IsoDateTime
  screenshots:
    - ScreenshotInput
  ocr_drafts:
    - OcrDraft
  confirmed_snapshot_path: FilePath|null
  investment_policy_path: FilePath|null
  market_data_snapshot_path: FilePath|null
  evidence_bundle_path: FilePath|null
  quality_gate_path: FilePath|null
  prompt_context_path: FilePath|null
  weekly_report_path: FilePath|null
  action_plans_path: FilePath|null
  warnings:
    - ValidationMessage
```

Required invariants:

- `week_id` is unique per weekly run directory.
- `status` cannot advance to `confirmed` without `confirmed_snapshot_path`.
- `status` cannot advance to `prompt_context_ready` unless quality gate is not `block`.
- `weekly_report_path` and `action_plans_path` are sensitive by default.

### 6.2 ScreenshotInput

```yaml
ScreenshotInput:
  screenshot_id: string
  week_id: WeekId
  type: ScreenshotType
  path: FilePath
  sha256: Sha256
  captured_at: IsoDateTime|null
  imported_at: IsoDateTime
  source_app: string
  notes: string
```

Required fields:

- `screenshot_id`
- `week_id`
- `type`
- `path`
- `sha256`
- `imported_at`

Rules:

- A formal weekly report requires at least one screenshot for each type: `holdings`, `watchlist`, `cash`.
- `sha256` is used to detect accidental screenshot replacement.
- `path` should point under `private/screenshots/<week_id>/` for real data.

### 6.3 OcrDraft

```yaml
OcrDraft:
  ocr_draft_id: string
  week_id: WeekId
  screenshot_id: string
  screenshot_type: ScreenshotType
  engine: OcrEngine
  engine_version: string
  created_at: IsoDateTime
  trust_level: draft
  layout_profile: string
  rows:
    - OcrRow
  warnings:
    - ValidationMessage
```

```yaml
OcrRow:
  row_id: string
  raw_text: string
  y_center: int|null
  fields:
    stock_code: OcrField|null
    stock_name: OcrField|null
    market: OcrField|null
    quantity: OcrField|null
    cost_price: OcrField|null
    latest_price: OcrField|null
    market_value: OcrField|null
    unrealized_pnl: OcrField|null
    unrealized_pnl_pct: OcrField|null
    available_cash: OcrField|null
```

```yaml
OcrField:
  value: string
  confidence: DecimalString
  bbox:
    - int
    - int
    - int
    - int
  normalized_value: string|null
  warnings:
    - string
```

Rules:

- `OcrDraft.trust_level` is always `draft`.
- No downstream model may treat `OcrField.normalized_value` as confirmed.
- Any required field below confidence threshold should produce a warning for confirmation.

### 6.4 ConfirmedSnapshot

`ConfirmedSnapshot` is the first trusted investment input.

```yaml
ConfirmedSnapshot:
  snapshot_id: string
  week_id: WeekId
  trust_level: confirmed
  confirmed_by: string
  confirmed_at: IsoDateTime
  source_ocr_draft_ids:
    - string
  holdings:
    - Holding
  watchlist:
    - WatchItem
  cash:
    - CashSnapshot
  user_notes: string
  warnings:
    - ValidationMessage
```

Rules:

- `trust_level` is always `confirmed`.
- `confirmed_by` is required. First version can use `"user"`.
- `confirmed_at` is required.
- `holdings`, `watchlist`, and `cash` may be empty arrays only if the user explicitly confirms there is no data for that category. Missing screenshot still blocks formal report.

### 6.5 Holding

```yaml
Holding:
  stock_code: StockCode
  stock_name: string
  market: Market
  quantity: DecimalString
  cost_price: DecimalString
  latest_price: DecimalString
  market_value: DecimalString
  unrealized_pnl: DecimalString|null
  unrealized_pnl_pct: DecimalString|null
  position_pct: DecimalString|null
  currency: string
  source: confirmed
  notes: string
```

Rules:

- `stock_code`, `stock_name`, `market`, `quantity`, `cost_price`, and `latest_price` are required.
- `quantity` must be greater than or equal to zero.
- `cost_price` and `latest_price` must be greater than zero for normal holdings.
- `market_value` should equal `quantity * latest_price` within tolerance if both are present.
- `market` is `OTHER` for unsupported assets. `OTHER` can be recorded but cannot receive an action recommendation in v1.

### 6.6 WatchItem

```yaml
WatchItem:
  stock_code: StockCode
  stock_name: string
  market: Market
  latest_price: DecimalString|null
  currency: string|null
  watch_reason: string
  user_note: string
```

Rules:

- A watch item can be missing `latest_price` at confirmation time, but market data fetch should try to fill it.
- `OTHER` assets can be recorded but cannot receive v1 research recommendations.

### 6.7 CashSnapshot

```yaml
CashSnapshot:
  currency: string
  available_cash: DecimalString
  withdrawable_cash: DecimalString|null
  total_assets: DecimalString|null
  captured_at: IsoDateTime|null
  notes: string
```

Rules:

- At least one `CashSnapshot` with `available_cash` is required for a formal weekly report.
- `available_cash` must be greater than or equal to zero.
- If multiple currencies are present, downstream policy checks must compare only after explicit conversion or mark cross-currency sizing as `needs_review`.

## 7. Policy Schema

The policy has two files:

- Human readable: `private/policies/investment_policy.md`
- Structured: `private/policies/investment_policy.yaml`

```yaml
InvestmentPolicy:
  policy_id: string
  version: string
  style: "balanced_value"
  created_at: IsoDateTime
  updated_at: IsoDateTime
  max_single_position_pct: DecimalString|null
  min_cash_reserve_pct: DecimalString|null
  add_position_rules:
    max_add_per_week_pct: DecimalString|null
    require_staged_add: bool
    min_margin_of_safety: DecimalString|null
  reduce_or_sell_rules:
    loss_review_threshold_pct: DecimalString|null
    thesis_break_conditions:
      - string
    valuation_exit_conditions:
      - string
  unsupported_assets:
    - "ETF"
    - "FUND"
    - "US_STOCK"
  notes: string
```

Rules:

- Formal report is blocked if structured policy is missing.
- Any action plan that violates policy must be blocked or marked `invalidated`.
- Policy changes should create a new version, not silently overwrite prior rules used by older reports.

## 8. Market Data and Source References

### 8.1 SourceRef

```yaml
SourceRef:
  source_ref_id: string
  provider: string
  provider_endpoint: string
  fetched_at: IsoDateTime
  url: string|null
  raw_cache_path: FilePath|null
  license_note: string
  warnings:
    - ValidationMessage
```

Rules:

- Every derived market or financial data point should reference at least one `SourceRef`.
- `raw_cache_path` under `private/cache/` is sensitive by default if it contains user-specific query batches.

### 8.2 MarketDataSnapshot

```yaml
MarketDataSnapshot:
  week_id: WeekId
  created_at: IsoDateTime
  provider_priority:
    - "akshare"
    - "tushare"
    - "manual"
  securities:
    - SecurityMarketData
  source_refs:
    - SourceRef
  warnings:
    - ValidationMessage
```

```yaml
SecurityMarketData:
  stock_code: StockCode
  stock_name: string
  market: Market
  quote:
    latest_price: DecimalString|null
    close_price: DecimalString|null
    price_change_pct_1w: DecimalString|null
    price_change_pct_1m: DecimalString|null
  valuation:
    pe_ttm: DecimalString|null
    pb: DecimalString|null
    dividend_yield: DecimalString|null
  financials:
    revenue_growth: DecimalString|null
    net_profit_growth: DecimalString|null
    roe: DecimalString|null
    debt_to_asset: DecimalString|null
  industry:
    industry_name: string|null
    peer_codes:
      - StockCode
  source_ref_ids:
    - string
```

Rules:

- Missing values are allowed in market data, but missing required evidence dimensions later may block action recommendations.
- Provider-specific raw field names should not leak beyond data source adapters.

## 9. Evidence Model

### 9.1 EvidenceBundle

```yaml
EvidenceBundle:
  week_id: WeekId
  created_at: IsoDateTime
  stock_evidence:
    - StockEvidence
  source_refs:
    - SourceRef
  warnings:
    - ValidationMessage
```

Rules:

- `EvidenceBundle` covers all holdings and supported watchlist items.
- Unsupported assets can have factual notes but should not get full action recommendations.

### 9.2 StockEvidence

```yaml
StockEvidence:
  evidence_id: string
  week_id: WeekId
  stock_code: StockCode
  stock_name: string
  market: Market
  source: "holding|watchlist|both"
  dimensions:
    market_price: EvidenceDimension
    valuation: EvidenceDimension
    financials: EvidenceDimension
    announcements_news: EvidenceDimension
    industry_peers: EvidenceDimension
    counter_evidence: EvidenceDimension
    exit_conditions: EvidenceDimension
  completeness:
    required_dimensions_present: bool
    missing_dimensions:
      - EvidenceDimensionName
    partial_dimensions:
      - EvidenceDimensionName
  recommendation_allowed: bool
  recommendation_block_reason: string|null
```

### 9.3 EvidenceDimension

```yaml
EvidenceDimension:
  name: EvidenceDimensionName
  status: EvidenceDimensionStatus
  summary: string
  data:
    key: "value"
  source_ref_ids:
    - string
  generated_at: IsoDateTime
  warnings:
    - ValidationMessage
```

Rules:

- `counter_evidence` and `exit_conditions` are required dimensions, not optional commentary.
- `recommendation_allowed` is false if any required dimension is `missing`.
- `partial` dimensions may allow `observe`, but should block `add`, `reduce`, `sell`, `clear`, `start_position`, and `staged_position` unless policy explicitly allows manual override.

## 10. Quality Gate Model

### 10.1 QualityGateResult

```yaml
QualityGateResult:
  week_id: WeekId
  created_at: IsoDateTime
  overall_status: GateStatus
  data_gate: GateCheck
  evidence_gate: GateCheck
  policy_gate: GateCheck
  report_allowed: bool
  action_recommendations_allowed: bool
  blocking_reasons:
    - string
  warnings:
    - ValidationMessage
```

```yaml
GateCheck:
  status: GateStatus
  checks:
    - GateCheckItem
```

```yaml
GateCheckItem:
  check_id: string
  status: GateStatus
  message: string
  related_entity_ids:
    - string
  remediation: string
```

Rules:

- If any gate check is `block`, `overall_status` is `block`.
- `report_allowed` can be true when `overall_status` is `warn`.
- `action_recommendations_allowed` is false if evidence or policy gate blocks.
- The weekly report must render blocking reasons before any operation summary.

## 11. Reporting and Action Model

### 11.1 PromptContextBundle

```yaml
PromptContextBundle:
  week_id: WeekId
  created_at: IsoDateTime
  confirmed_snapshot_path: FilePath
  investment_policy_path: FilePath
  evidence_bundle_path: FilePath
  quality_gate_path: FilePath
  report_instructions_path: FilePath
  included_entity_ids:
    - string
  warnings:
    - ValidationMessage
```

Rules:

- Prompt context is sensitive if it references real holdings, cash, reports, or actions.
- Prompt context should not include raw OCR output unless needed for debugging.

### 11.2 WeeklyReport

```yaml
WeeklyReport:
  report_id: string
  week_id: WeekId
  created_at: IsoDateTime
  markdown_path: FilePath
  quality_gate_status: GateStatus
  action_plan_ids:
    - string
  evidence_ids:
    - string
  user_review_status: "draft|accepted|revised|archived"
```

Rules:

- The canonical report body is Markdown.
- The metadata file should track source evidence and action IDs.
- A report generated from blocked data must not include actionable recommendations.

### 11.3 ActionPlan

```yaml
ActionPlan:
  action_id: string
  week_id: WeekId
  stock_code: StockCode
  stock_name: string
  market: Market
  action_type: ActionType
  trigger_condition: string
  amount_or_shares: string
  target_position_pct: DecimalString|null
  staged_plan: string
  risk_condition: string
  exit_condition: string
  review_date: IsoDate
  evidence_refs:
    - string
  policy_refs:
    - string
  status: ActionStatus
  created_at: IsoDateTime
  updated_at: IsoDateTime
  user_note: string
```

Rules:

- `action_id` is stable once created.
- `trigger_condition`, `risk_condition`, `exit_condition`, `review_date`, and at least one `evidence_ref` are required.
- `add`, `reduce`, `sell`, `clear`, `start_position`, and `staged_position` require `amount_or_shares`.
- `hold` and `observe` can use `amount_or_shares: "0"` or `"none"`.
- `status` changes are user-recorded unless marked invalid by a later quality or review process.

## 12. Review Model

### 12.1 ReviewResult

```yaml
ReviewResult:
  review_id: string
  previous_week_id: WeekId
  current_week_id: WeekId
  created_at: IsoDateTime
  previous_action_plan_path: FilePath
  current_confirmed_snapshot_path: FilePath
  items:
    - ActionReviewItem
  cash_review:
    - CashReviewItem
  summary:
    matched_count: int
    changed_count: int
    needs_user_check_count: int
  warnings:
    - ValidationMessage
```

### 12.2 ActionReviewItem

```yaml
ActionReviewItem:
  action_id: string
  stock_code: StockCode
  market: Market
  previous_status: ActionStatus
  current_detected_status: ReviewItemStatus
  previous_quantity: DecimalString|null
  current_quantity: DecimalString|null
  previous_cost_price: DecimalString|null
  current_cost_price: DecimalString|null
  detected_change_summary: string
  suggested_user_action: string
  user_confirmed_status: ActionStatus|null
```

### 12.3 CashReviewItem

```yaml
CashReviewItem:
  currency: string
  previous_available_cash: DecimalString|null
  current_available_cash: DecimalString|null
  detected_change: DecimalString|null
  status: ReviewItemStatus
  notes: string
```

Rules:

- Review can suggest that an action appears executed, expired, or invalidated, but it must not overwrite `ActionPlan.status` without user confirmation.
- If a stock disappears from holdings, review should mark `needs_user_check` unless the prior action explicitly planned a sell or clear.
- Cash mismatch is a warning, not proof of execution.

## 13. State Machines

### 13.1 WeekRun Status Flow

```mermaid
stateDiagram-v2
    [*] --> initialized
    initialized --> screenshots_ready
    screenshots_ready --> ocr_draft_ready
    ocr_draft_ready --> confirmed
    confirmed --> data_fetched
    data_fetched --> evidence_ready
    evidence_ready --> blocked
    evidence_ready --> prompt_context_ready
    blocked --> confirmed
    blocked --> data_fetched
    blocked --> evidence_ready
    prompt_context_ready --> reported
    reported --> reviewed
```

Allowed corrections:

- A blocked run can move backward to `confirmed`, `data_fetched`, or `evidence_ready` after remediation.
- A reported run should not be silently regenerated. If regenerated, update report metadata and preserve prior report if it influenced user decisions.

### 13.2 ActionPlan Status Flow

```mermaid
stateDiagram-v2
    [*] --> proposed
    proposed --> accepted
    proposed --> rejected
    proposed --> expired
    proposed --> invalidated
    accepted --> executed
    accepted --> expired
    accepted --> invalidated
    executed --> needs_review
    expired --> needs_review
    invalidated --> needs_review
    needs_review --> accepted
    needs_review --> rejected
    needs_review --> executed
```

Rules:

- User action is the primary source for `accepted`, `rejected`, and `executed`.
- System validation may suggest `expired`, `needs_review`, or `invalidated`.
- The system should record suggested status separately when user confirmation is missing.

## 14. File Layout

### 14.1 Private Real Data

```text
private/
├── screenshots/
│   └── 2026-W22/
│       ├── holdings.png
│       ├── watchlist.png
│       └── cash.png
├── weeks/
│   └── 2026-W22/
│       ├── week_run.yaml
│       ├── ocr_draft/
│       │   ├── holdings.yaml
│       │   ├── watchlist.yaml
│       │   └── cash.yaml
│       ├── confirmed_snapshot.yaml
│       ├── market_data_snapshot.yaml
│       ├── evidence_bundle.yaml
│       ├── quality_gate.yaml
│       ├── prompt_context.yaml
│       ├── weekly_report.md
│       └── action_plans.yaml
├── policies/
│   ├── investment_policy.md
│   └── investment_policy.yaml
├── reviews/
│   └── 2026-W23-from-2026-W22/
│       └── review_result.yaml
└── cache/
```

### 14.2 Public Examples

```text
examples/
├── sample-screenshots/
├── sample-confirmed/
│   └── confirmed_snapshot.yaml
├── sample-evidence/
│   └── evidence_bundle.yaml
├── sample-quality-gate/
│   └── quality_gate.yaml
├── sample-reports/
│   └── weekly_report.md
└── sample-actions/
    └── action_plans.yaml
```

Rules:

- `private/` is ignored by Git.
- `examples/` must be synthetic or fully anonymized.
- Public examples should use fake account sizes and non-sensitive notes.

## 15. Cross-Context Interfaces

| Producer | Consumer | Artifact | Contract |
| --- | --- | --- | --- |
| Input Capture | OCR | `ScreenshotInput` | Path, type, hash |
| OCR | Confirmation | `OcrDraft` | Draft fields with confidence and warnings |
| Confirmation | Market Data | `ConfirmedSnapshot` | Trusted securities and cash |
| Market Data | Evidence | `MarketDataSnapshot` | Normalized data with source refs |
| Evidence | Quality Gate | `EvidenceBundle` | Required dimensions and completeness |
| Policy | Quality Gate | `InvestmentPolicy` | Structured rules |
| Quality Gate | Reporting | `QualityGateResult` | Pass/warn/block and remediation |
| Reporting | Review | `ActionPlan` | Stable action IDs and statuses |
| Confirmation | Review | `ConfirmedSnapshot` | Current holdings and cash |

## 16. Consistency and Conflict Rules

### 16.1 OCR vs User Confirmation

User confirmation wins. OCR differences become warnings or audit context only.

### 16.2 Data Source vs Screenshot Latest Price

Both values can coexist:

- Screenshot latest price reflects what user saw in the brokerage app.
- Market data latest price reflects fetch time and source provider.

If the difference exceeds a configured threshold, quality gate should warn, not auto-replace the confirmed value.

### 16.3 User Action Status vs Review Detection

User action status wins. Review detection can create `suggested_user_action` or `needs_user_check`, but cannot overwrite the user's recorded status.

### 16.4 Policy Version vs Historical Report

Historical reports should keep the policy version used at generation time. A new policy should not retroactively invalidate old reports unless review explicitly flags it.

## 17. Required Invariants

1. A formal weekly report requires screenshots for holdings, watchlist, and cash.
2. OCR output is never trusted until user confirmation creates `ConfirmedSnapshot`.
3. A supported stock cannot receive a buy/sell/add/reduce recommendation without complete required evidence dimensions.
4. Every action plan must have at least one evidence reference and one review date.
5. Every action plan must include trigger, risk, and exit conditions.
6. Unsupported assets can be recorded but cannot receive v1 operation recommendations.
7. `private/` data is sensitive and must not be committed.
8. Raw provider fields must not leak beyond data source adapters.
9. Cross-currency sizing requires explicit conversion or `needs_review`.
10. Review can suggest status changes but cannot overwrite user-recorded action status.

## 18. Validation Messages

```yaml
ValidationMessage:
  severity: "info|warning|error|blocker"
  code: string
  message: string
  related_entity_ids:
    - string
  remediation: string
```

Suggested codes:

| Code | Severity | Meaning |
| --- | --- | --- |
| `MISSING_SCREENSHOT` | blocker | Required screenshot type is absent |
| `OCR_LOW_CONFIDENCE` | warning | OCR field needs careful confirmation |
| `UNCONFIRMED_DATA` | blocker | Draft data attempted to enter trusted flow |
| `INVALID_MARKET` | blocker | Market cannot be resolved |
| `MISSING_CASH` | blocker | Available cash absent |
| `EVIDENCE_DIMENSION_MISSING` | blocker | Required stock evidence dimension absent |
| `POLICY_MISSING` | blocker | Structured investment policy absent |
| `POLICY_VIOLATION` | blocker | Suggested action violates policy |
| `CROSS_CURRENCY_NEEDS_REVIEW` | warning | Position sizing needs manual FX handling |
| `REVIEW_STATUS_CONFLICT` | warning | Detected state differs from user status |

## 19. Implementation Mapping

Recommended Python package layout:

```text
src/invest_research/schemas/
├── common.py
├── week_run.py
├── screenshots.py
├── ocr.py
├── confirmation.py
├── policy.py
├── market_data.py
├── evidence.py
├── quality_gate.py
├── reporting.py
└── review.py
```

Implementation notes:

- Use `pydantic.BaseModel` with strict validation.
- Use enums for all closed sets.
- Use `Decimal` for money, price, quantity, and ratios.
- Provide `load_yaml_model()` and `dump_yaml_model()` helpers so file serialization is consistent.
- Keep provider adapters outside `schemas/`.
- Keep model validation free of network calls.

## 20. Golden Files to Create First

Before implementing OCR or data fetchers, create synthetic golden files:

1. `examples/sample-confirmed/confirmed_snapshot.yaml`
2. `examples/sample-evidence/evidence_bundle.yaml`
3. `examples/sample-quality-gate/quality_gate.yaml`
4. `examples/sample-actions/action_plans.yaml`
5. `examples/sample-review/review_result.yaml`

These files make schema changes visible and provide stable fixtures for tests and Prompt Template design.

## 21. Open Modeling Questions

These questions should be answered during implementation with real data:

1. Should `cash` support multiple currencies in v1, or should non-CNY cash be marked `needs_review`?
2. What is the minimum evidence subset that still allows `hold` versus `observe`?
3. Should watchlist stocks require the same evidence completeness as holdings before `start_position`?
4. How should corporate actions such as dividends, splits, and bonus shares appear in review?
5. Should policy version be copied into every `ActionPlan`, or referenced by ID only?

Default for v1:

- Allow multiple cash currencies, but block cross-currency sizing without user review.
- Require full evidence for all action types except `observe`.
- Require full evidence for watchlist `start_position`.
- Treat corporate action differences as `needs_user_check`.
- Reference policy by ID and version in `policy_refs`.
