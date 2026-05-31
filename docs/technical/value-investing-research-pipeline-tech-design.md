# Technical Design: Value Investing Research Pipeline

日期：2026-05-24

状态：技术方案 v1，待实现前评审

对应 PRD：[../prd/PRD-value-investing-research-pipeline.md](../prd/PRD-value-investing-research-pipeline.md)

## 1. Summary

本技术方案定义一套面向 Codex 使用场景的个人价值投资研究流水线。第一版以 Python CLI、本地 OCR、本地文件工作区、Prompt Template、Codex Skills 和人工确认为核心，不内置 LLM SDK，不接交易接口，不自动下单。

第一版目标不是做完整投研平台，而是跑通两周闭环：

1. 第一周从东方财富三类截图生成可信的 Markdown 周报和计划级候选操作方案。
2. 第二周读取上周建议状态，用新截图校验持仓、成本和现金变化。
3. 真实截图、持仓、现金、周报和操作记录默认隔离在本地敏感目录，不进入公开 Git 提交。

## 2. Design Inputs

### 2.1 Requirements

- 输入必须覆盖三类截图：持仓、自选、资产/现金。
- OCR 草稿必须经过人工确认后才能进入正式研究。
- 必须有投资纪律文件；没有 policy 时阻塞正式周报。
- A 股和港股个股研究必须覆盖行情、估值、财务、公告/新闻、行业/同业、反向证据、退出条件。
- 缺关键证据时，不输出操作建议。
- 周报先输出数据质量和风险门槛，再输出操作摘要和逐股研究。
- 每条候选操作必须达到计划级，包含方向、触发条件、金额或股数、目标仓位、分批计划、风险条件、退出条件、复盘日期和证据引用。
- 建议状态以用户手工标记为准，第二周截图只做校验，不自动覆盖用户记录。

### 2.2 Constraints

- 第一版入口是 CLI。
- 使用本地 OCR。
- 免费公开数据源优先。
- 不内置 LLM SDK 或 API Key。
- Codex 是用户运行 Workflow 和生成报告的执行环境，不是产品内置服务。
- 不接券商交易接口，不自动下单。
- 第一版只为个人使用优化，不做多用户权限和服务端部署。

### 2.3 Assumptions

- 用户每周能提供三类东方财富截图。
- 截图质量足够 OCR 提取表格字段。
- 用户愿意人工确认关键字段。
- 免费公开数据源可以覆盖大部分 A 股和港股研究维度，但稳定性需要监控。
- 用户接受由 Codex 按本仓库 Prompt Template 生成研究文本和候选操作。

## 3. Proposed Architecture

### 3.1 Component Overview

```mermaid
flowchart LR
    A["Input screenshots"] --> B["OCR extraction CLI"]
    B --> C["OCR draft data"]
    C --> D["Manual confirmation"]
    D --> E["Confirmed portfolio/watchlist/cash data"]
    E --> F["Market data fetcher"]
    F --> G["Research evidence builder"]
    G --> H["Quality gate"]
    H --> I["Prompt context bundle"]
    I --> J["Codex report workflow"]
    J --> K["Weekly report"]
    J --> L["Action plan records"]
    L --> M["Review workflow"]
    E --> M
```

### 3.2 Runtime Shape

第一版是本地 CLI + 文件系统工作区：

- CLI 负责确定性任务：OCR 调用、字段解析、schema 校验、数据源拉取、证据包整理、质量门禁、文件读写。
- Codex 负责半结构化研究：按 Prompt Template 读取证据包、投资纪律和门禁结果，生成 Markdown 周报和候选操作。
- Skills 负责约束 Codex 行为：定义步骤、禁止越界、要求引用证据、缺数据时阻塞建议。

不引入常驻服务、不引入数据库、不引入 Web UI。这样能降低第一版维护成本，并减少敏感数据暴露面。

## 4. Technology Decisions

### 4.1 Language and CLI

建议使用 Python 3.11+。

推荐依赖：

- `typer`：CLI 命令结构。
- `pydantic`：schema 和字段校验。
- `pandas`：表格后处理和数据源结果整理。
- `pyyaml` 或 `ruamel.yaml`：读取 policy 和配置。
- `rich`：CLI 输出、错误提示和人工校验提示。
- `pytest`：单元测试和集成测试。

第一版 CLI 命令建议：

```text
invest-research init
invest-research ocr screenshots --week 2026-W22
invest-research confirm --week 2026-W22
invest-research fetch-data --week 2026-W22
invest-research build-evidence --week 2026-W22
invest-research validate --week 2026-W22
invest-research build-prompt-context --week 2026-W22
invest-research review-actions --week 2026-W23 --previous-week 2026-W22
```

`report` 不建议作为纯 CLI 命令自动生成最终文本，因为 PRD 明确不内置 LLM SDK。报告生成应由 Codex Workflow 使用 Prompt Template 和证据包完成。

### 4.2 OCR Engine

推荐第一版主选 PaddleOCR，Tesseract 作为备用。

原因：

- PaddleOCR 官方能力覆盖中文 OCR、多语言识别和表格结构识别，适合中文 App 截图和表格型内容。
- Tesseract 安装成熟，支持简体中文训练数据，但对移动端截图表格结构恢复通常需要更多后处理。

第一版不依赖端到端表格识别作为唯一来源。更稳妥的方式是：

1. OCR 输出文本框、置信度和坐标。
2. 针对东方财富截图类型做 layout profile。
3. 按 y 坐标聚类为行，按 x 坐标映射字段。
4. 输出 `ocr_draft`，标记低置信字段。
5. 用户人工确认后生成 `confirmed` 数据。

### 4.3 Market and Research Data Sources

推荐数据源策略：

- 主数据源：AKShare。
- 可选增强：Tushare Pro，但不作为默认依赖，因为需要 token 和积分/权限。
- 用户补充：当公告、财务、同业或估值数据缺失时，允许用户把手工材料放入证据目录。

第一版数据覆盖建议：

| 研究维度 | 默认来源 | 备用策略 |
| --- | --- | --- |
| A 股行情 | AKShare 东方财富/新浪相关接口 | 用户手工 CSV |
| 港股行情 | AKShare 港股接口 | 用户手工 CSV |
| 历史价格 | AKShare 日线接口 | 用户手工 CSV |
| 估值指标 | AKShare 可用估值接口 | 手工补充或标记缺失 |
| 财务摘要 | AKShare 财务接口 | 手工补充或标记缺失 |
| 公告/新闻风险 | AKShare、交易所/公司公告链接、用户补充 | 缺失时阻塞建议 |
| 行业/同业 | AKShare 行业/板块相关接口、用户补充 | 缺失时降级为观察 |

数据源必须可替换。所有抓取模块输出统一 schema，不能让报告 Prompt 直接依赖某个第三方库的原始字段名。

### 4.4 Storage

第一版使用文件系统，不引入数据库。

建议目录结构：

```text
.
├── docs/
│   ├── prd/
│   └── technical/
├── src/
│   └── invest_research/
│       ├── cli.py
│       ├── config.py
│       ├── ocr/
│       ├── schemas/
│       ├── data_sources/
│       ├── evidence/
│       ├── validation/
│       └── review/
├── prompts/
│   ├── weekly-report.md
│   ├── stock-research.md
│   ├── action-plan.md
│   └── review.md
├── skills/
│   ├── investment-policy-builder/
│   ├── screenshot-ocr-confirmation/
│   ├── stock-evidence-builder/
│   ├── weekly-report-generator/
│   └── action-review/
├── workflows/
│   ├── weekly-research.md
│   └── weekly-review.md
├── examples/
│   ├── sample-screenshots/
│   ├── sample-confirmed/
│   └── sample-reports/
└── private/
    ├── screenshots/
    ├── weeks/
    ├── reports/
    ├── policies/
    └── cache/
```

`private/` 是默认敏感目录，不提交 Git。开源仓库只提交 `docs/`、`src/`、`prompts/`、`skills/`、`workflows/`、`examples/` 和配置示例。

## 5. Domain Model

### 5.1 Bounded Contexts

| Context | Responsibility |
| --- | --- |
| Input Capture | 管理截图路径、截图类型、周次和 OCR 原始结果。 |
| Confirmation | 把 OCR 草稿转成用户确认后的可信输入。 |
| Investment Policy | 保存用户投资纪律的人类可读版和结构化版。 |
| Market Data | 拉取和标准化行情、估值、财务、公告、行业数据。 |
| Evidence | 生成逐股证据包和证据引用 ID。 |
| Quality Gate | 判断数据是否足够进入正式报告和操作建议。 |
| Reporting | 组织 Prompt context，生成周报和候选操作。 |
| Review | 跟踪建议状态，并用下一周截图校验执行和持仓变化。 |

### 5.2 Core Entities

```yaml
WeekRun:
  week_id: "2026-W22"
  status: "draft|confirmed|evidence_ready|blocked|reported|reviewed"
  created_at: "ISO-8601"
  inputs:
    - ScreenshotInput
  confirmed_snapshot: ConfirmedSnapshot
  evidence_bundle: EvidenceBundle
  quality_gate: QualityGateResult

ScreenshotInput:
  id: "screenshot_holdings_001"
  type: "holdings|watchlist|cash"
  path: "private/screenshots/2026-W22/holdings.png"
  sha256: "..."
  captured_at: "ISO-8601|null"

OcrDraft:
  screenshot_id: "screenshot_holdings_001"
  engine: "paddleocr|tesseract"
  rows:
    - raw_text: "..."
      fields:
        stock_code:
          value: "600519"
          confidence: 0.94
          bbox: [10, 20, 80, 40]
      warnings: []

ConfirmedSnapshot:
  week_id: "2026-W22"
  holdings:
    - Holding
  watchlist:
    - WatchItem
  cash: CashSnapshot
  confirmed_by: "user"
  confirmed_at: "ISO-8601"

Holding:
  stock_code: "600519"
  stock_name: "贵州茅台"
  market: "CN_A|HK"
  quantity: 100
  cost_price: 1600.0
  latest_price: 1700.0
  market_value: 170000.0
  unrealized_pnl: 10000.0
  unrealized_pnl_pct: 0.0625

WatchItem:
  stock_code: "00700"
  stock_name: "腾讯控股"
  market: "HK"
  latest_price: 0.0
  note: ""

CashSnapshot:
  currency: "CNY|HKD"
  available_cash: 10000.0
  total_assets: 200000.0
```

### 5.3 Evidence and Action Entities

```yaml
StockEvidence:
  evidence_id: "EV-2026W22-600519"
  stock_code: "600519"
  stock_name: "贵州茅台"
  market: "CN_A"
  dimensions:
    market_price: EvidenceDimension
    valuation: EvidenceDimension
    financials: EvidenceDimension
    announcements_news: EvidenceDimension
    industry_peers: EvidenceDimension
    counter_evidence: EvidenceDimension
    exit_conditions: EvidenceDimension
  completeness:
    required_dimensions_present: true
    missing_dimensions: []
  citations:
    - source: "akshare"
      fetched_at: "ISO-8601"
      url: ""

EvidenceDimension:
  status: "present|missing|manual"
  summary: ""
  data:
    key: "value"
  source_refs:
    - "SRC-001"

ActionPlan:
  action_id: "ACT-2026W22-600519-001"
  week_id: "2026-W22"
  stock_code: "600519"
  action_type: "hold|add|reduce|sell|clear|observe|start_position|staged_position"
  trigger_condition: ""
  amount_or_shares: ""
  target_position_pct: 0.1
  staged_plan: ""
  risk_condition: ""
  exit_condition: ""
  review_date: "2026-05-31"
  evidence_refs:
    - "EV-2026W22-600519"
  status: "proposed|accepted|rejected|executed|expired|needs_review|invalidated"
  user_note: ""
```

### 5.4 Invariants

- `ConfirmedSnapshot` 不能由 OCR 自动生成，必须有用户确认时间。
- 正式周报必须存在 holdings、watchlist、cash 三类输入。
- `ActionPlan` 必须引用至少一个完整的 `StockEvidence`。
- 任何股票缺少关键证据维度时，只能输出观察或缺失说明，不能输出买卖建议。
- 复盘状态以用户手工标记为准，校验流程只能产生 warning 或 suggested_diff。
- `private/` 下的真实数据不得进入 Git。

## 6. Workflow Design

### 6.1 Weekly Research Workflow

1. 用户把三类截图放到 `private/screenshots/<week_id>/`。
2. 执行 `invest-research ocr screenshots --week <week_id>`。
3. CLI 输出 OCR 草稿到 `private/weeks/<week_id>/ocr_draft/`。
4. 执行 `invest-research confirm --week <week_id>`，用户人工确认关键字段。
5. CLI 输出 `confirmed_snapshot.yaml`。
6. 执行 `invest-research fetch-data --week <week_id>`。
7. 执行 `invest-research build-evidence --week <week_id>`。
8. 执行 `invest-research validate --week <week_id>`。
9. 如果质量门禁通过，执行 `invest-research build-prompt-context --week <week_id>`。
10. Codex 按 `workflows/weekly-research.md` 和 `prompts/weekly-report.md` 生成周报和候选操作。
11. 用户手工确认或修改 `action_plans.yaml` 的状态。

### 6.2 Review Workflow

1. 用户准备新一周三类截图。
2. CLI 完成 OCR 和人工确认。
3. 执行 `invest-research review-actions --week <new_week> --previous-week <old_week>`。
4. CLI 对比上一周 `action_plans.yaml` 和新一周 `confirmed_snapshot.yaml`。
5. 输出复盘草稿：执行状态、持仓变化、现金变化、异常项。
6. Codex 按 `workflows/weekly-review.md` 生成复盘段落。

## 7. Prompt and Skill Organization

### 7.1 Prompt Templates

`prompts/weekly-report.md` 应明确要求：

- 先读取 quality gate 结果。
- 数据不可信时先阻塞，不输出操作摘要。
- 每条操作建议必须引用 evidence ID。
- 禁止基于缺失数据编造结论。
- 输出免责声明：内容是研究参考和计划草案，不是自动交易指令。

### 7.2 Codex Skills

仓库建议保存可分发的 Skill 源文件：

- `investment-policy-builder`：共建投资纪律。
- `screenshot-ocr-confirmation`：指导截图 OCR 和人工确认。
- `stock-evidence-builder`：要求逐股证据覆盖和反向证据。
- `weekly-report-generator`：生成三段式周报。
- `action-review`：第二周复盘和状态跟踪。

为了兼容 Codex 发现机制，第一版不要假设仓库内 Skill 一定会被自动发现。建议额外提供安装脚本或 README，指导用户把 `skills/*` 复制或安装到 Codex 的用户 Skills 目录。

## 8. Quality Gates

### 8.1 Data Gate

正式周报阻塞条件：

- 缺持仓、自选或现金任一截图。
- OCR 草稿未被用户确认。
- 股票代码或市场字段无法校验。
- 可用现金缺失。
- 持仓数量、成本价、最新价存在非数值或负数异常。

### 8.2 Evidence Gate

操作建议阻塞条件：

- 缺行情表现。
- 缺估值或估值口径不明。
- 缺财务摘要。
- 缺公告/新闻风险扫描。
- 缺行业/同业对比。
- 缺反向证据。
- 缺退出条件。

### 8.3 Policy Gate

操作建议阻塞条件：

- 缺 `investment_policy.md`。
- 缺结构化 policy。
- 建议违反单只最大仓位、现金保留、分批规则或卖出规则。
- 建议没有触发条件或复盘日期。

## 9. Security and Privacy Model

### 9.1 Assets

敏感资产：

- 东方财富真实截图。
- 持仓、成本、盈亏、可用现金。
- 周报和候选操作。
- 用户投资纪律。
- 数据源缓存。

非敏感或可公开资产：

- PRD 和技术方案。
- Prompt Template。
- Codex Skill 源文件。
- Workflow 文档。
- 脱敏样例数据。
- 配置示例。

### 9.2 Trust Boundaries

| Boundary | Risk | Mitigation |
| --- | --- | --- |
| 用户截图进入本地仓库 | 真实资产信息泄露 | 只放 `private/`，默认 Git ignore |
| OCR 草稿进入确认流程 | OCR 错误导致错误决策 | 关键字段必须人工确认 |
| 免费数据源进入证据包 | 数据源不稳定或字段变更 | schema 校验、source refs、缺失时阻塞 |
| Prompt context 进入 Codex | 敏感数据被带入模型上下文 | 用户个人使用可接受；公开分享时只用样例数据 |
| GitHub 同步 | 误提交真实数据 | `.gitignore`、pre-commit secret scan、README 警告 |

### 9.3 Git Ignore Strategy

建议 `.gitignore` 至少包含：

```gitignore
/private/
/.cache/
/.env
*.local.yaml
*.local.json
*real*
*holding*
*portfolio*
*cash*
```

更稳妥的方式是在初始化时生成 `private/README.md`，说明该目录只存本地敏感数据；同时在 `examples/` 中提供脱敏样例，避免用户为了测试把真实数据放到公开目录。

## 10. Testing Strategy

### 10.1 Unit Tests

- 股票代码和市场识别。
- OCR 文本框行列聚类。
- 数值字段清洗和异常检测。
- Pydantic schema 校验。
- quality gate 阻塞规则。
- action ID 稳定生成。

### 10.2 Integration Tests

- 样例截图到 OCR 草稿。
- 样例 OCR 草稿到 confirmed snapshot。
- confirmed snapshot 到 evidence bundle。
- evidence bundle 到 quality gate。
- 上周 action plan 和本周 snapshot 的复盘对比。

### 10.3 Golden Files

在 `examples/` 中维护脱敏 golden files：

- `sample-confirmed/confirmed_snapshot.yaml`
- `sample-evidence/evidence_bundle.yaml`
- `sample-quality-gate/quality_gate.yaml`
- `sample-reports/weekly_report.md`
- `sample-actions/action_plans.yaml`

Golden files 用于防止 schema 和 Prompt context 结构无意破坏。

## 11. Open Questions

- 东方财富截图版式是否稳定，是否需要区分深色/浅色模式和不同手机尺寸。
- PaddleOCR 在真实截图上的准确率是否足够，是否需要为东方财富截图做专门预处理。
- AKShare 对目标 A 股和港股标的的估值、财务、公告覆盖是否稳定。
- 投资纪律 policy 的第一版字段是否够表达用户真实规则。
- Codex Workflow 生成的候选操作是否能达到用户可执行参考标准。

## 12. Risks and Tradeoffs

| Risk | Impact | Mitigation |
| --- | --- | --- |
| OCR 对截图识别不稳定 | 错误持仓或现金进入研究 | 人工确认、低置信字段高亮、样例回归测试 |
| 免费数据源字段变化 | evidence 构建失败 | 数据源适配层、schema 校验、缺失阻塞 |
| Prompt 生成空泛建议 | 用户不信任周报 | 强制 evidence ID、反向证据、退出条件、policy gate |
| 真实数据误提交 | 隐私泄露 | `private/`、`.gitignore`、pre-commit、脱敏样例 |
| 第一版范围过大 | 无法跑通两周闭环 | 不做 Web UI、数据库、自动交易、多用户 |

## 13. Architecture Review Notes

本方案与 PRD 约束一致：入口是 CLI，OCR 本地运行，报告生成依赖 Codex 使用 Prompt Template，不在仓库内接入 LLM SDK，不接交易接口。

主要维护风险在两个地方：

1. OCR 和数据源都是不稳定边界，必须通过 schema、quality gate 和人工确认隔离。
2. Codex 生成内容不是确定性程序输出，必须通过 Skill、Prompt Template 和 evidence 引用约束其行为。

第一版不建议引入数据库或 Web UI。文件系统已经足够支持两周闭环，后续如果要做历史仪表盘或多周收益归因，再考虑 SQLite 或 DuckDB。

## 14. Implementation Plan

### Phase 1: Foundation

- 建立 Python 项目结构。
- 定义 Pydantic schemas。
- 增加 `.gitignore` 和 `private/` 说明。
- 创建 sample data 和 golden files。

### Phase 2: OCR and Confirmation

- 接入 PaddleOCR。
- 实现截图类型识别和 layout profile。
- 输出 OCR 草稿。
- 实现人工确认文件格式和校验。

### Phase 3: Evidence and Gates

- 接入 AKShare 数据源适配层。
- 生成逐股 evidence bundle。
- 实现 data/evidence/policy 三类 quality gate。

### Phase 4: Prompts, Skills, Workflows

- 创建 Prompt Template。
- 创建五个 Codex Skill。
- 创建 weekly research 和 weekly review Workflow。
- 生成第一份真实周报。

### Phase 5: Second Week Review

- 实现 action plan 状态文件。
- 实现第二周持仓、现金、成本变化校验。
- 输出复盘草稿和异常项。

## 15. References

- PaddleOCR documentation: https://www.paddleocr.ai/
- Tesseract documentation: https://tesseract-ocr.github.io/tessdoc/
- AKShare GitHub: https://github.com/akfamily/akshare
- AKShare stock data docs: https://akshare.akfamily.xyz/data/stock/stock.html
- Tushare docs: https://tushare.pro/
