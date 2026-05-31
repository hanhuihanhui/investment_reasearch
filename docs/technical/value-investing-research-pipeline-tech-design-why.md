# Technical Design: Value Investing Research Pipeline, Why-First Version

日期：2026-05-24

状态：技术方案 v1，评审版

对应 PRD：[../prd/PRD-value-investing-research-pipeline.md](../prd/PRD-value-investing-research-pipeline.md)

上一篇技术方案回答“怎么做”。这一版主要回答“为什么这样做”，方便评审者判断架构取舍是否成立。

## 1. Review Thesis

这个项目的技术核心不是“把截图转成报告”，而是“把一个高风险、半自动、需要人工判断的投资研究流程，拆成可验证、可阻塞、可复盘的本地工作流”。

因此第一版技术方案的主张是：

1. **把确定性工作交给 CLI 和 schema。** OCR、字段清洗、数据源拉取、证据包生成、质量门禁都应是可测试的程序逻辑。
2. **把判断性工作交给 Codex，但必须受证据和 Prompt 约束。** Codex 可以写研究周报，但不能绕过证据、policy 和 quality gate。
3. **把敏感数据留在本地文件系统。** 第一版不引入服务端、数据库、云 OCR 或内置 LLM SDK，避免把个人持仓和现金信息扩散到更多边界。
4. **把“不能给建议”作为一等结果。** 对投资研究来说，缺数据时阻塞比生成貌似完整的建议更有价值。

评审这份方案时，重点应看这些判断是否成立，而不是只看工具列表。

## 2. Decision Map

| Decision | Choice | Why |
| --- | --- | --- |
| Runtime | 本地 Python CLI | 贴合 Codex 使用方式，低成本，可测试，敏感数据边界小 |
| Storage | 文件系统优先 | 第一版只有个人两周闭环，不需要数据库复杂度 |
| OCR | PaddleOCR 主选，Tesseract 备用 | 中文截图和表格场景更适合 PaddleOCR，本地运行避免上传截图 |
| Data source | AKShare 主选，Tushare 可选增强 | 免费公开数据优先，Tushare token 不应成为第一版门槛 |
| Data trust | OCR 草稿必须人工确认 | 投资金额相关字段不能信任机器识别 |
| Research boundary | Evidence bundle 作为报告输入 | 让 Codex 生成内容有可审计依据 |
| Recommendation boundary | Quality gate 先于周报 | 数据不可信时不应先输出操作结论 |
| LLM integration | 不内置 LLM SDK | PRD 明确 Codex 是使用环境，不是产品服务 |
| Privacy | `private/` 默认忽略 | 真实截图、持仓、现金、周报和操作记录都应默认不可提交 |
| Scope | 不做 Web UI、数据库、自动交易 | 第一版目标是两周真实闭环，不是投研平台 |

## 3. Why Local CLI Instead of a Web App

### Decision

第一版使用本地 CLI 作为入口，不做 Web App。

### Why

PRD 的第一用户已经在 Codex 中打开仓库工作，核心操作是“准备截图、运行 Workflow、读取证据、生成报告”。CLI 与这个使用方式天然匹配：

- Codex 可以直接运行 CLI、查看输出、读取生成文件。
- CLI 适合做可重复、可测试、可审计的步骤。
- 用户不需要登录系统、启动服务或配置权限。
- 敏感数据不需要暴露给浏览器服务、端口、session、cookie 或额外进程。

第一版的关键风险不是交互体验不够漂亮，而是 OCR 错、数据缺、建议空泛、真实持仓泄露。CLI 更适合先解决这些基础风险。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 本地 Web App | 会引入前端、后端、状态管理、文件上传界面和本地服务安全问题，超过第一版目标 |
| Notebook | 适合探索，不适合沉淀可复用 Skills、Workflow 和普通用户执行路径 |
| 纯 Prompt，无 CLI | 无法可靠做 OCR、schema 校验、数据源拉取和质量门禁 |

### Cost

CLI 的人工校验体验会比 Web UI 简陋。第一版接受这个代价，因为 PRD 的完成标准是两周闭环，不是最佳校对体验。

### Revisit When

- 用户连续使用后，人工确认字段成为主要摩擦。
- 需要支持更多截图版式和批量校对。
- 需要历史仪表盘或多周对比视图。

到那时再做本地 Web 校对界面更合理，因为已经知道真实字段、错误类型和用户校对习惯。

## 4. Why File System Instead of a Database

### Decision

第一版使用文件系统保存截图、OCR 草稿、确认数据、证据包、报告和操作记录。

### Why

这个系统第一版的数据规模很小：每周一次，个人账户，几十只股票以内。它真正需要的是：

- 文件可读，便于用户和 Codex 检查。
- Git 可管理公开模板和样例。
- 敏感数据可通过目录边界隔离。
- 每周产物可独立归档和复盘。

文件系统比数据库更贴合这些需求。`yaml/json/markdown` 文件也更适合 Prompt Template 和 Codex 直接读取。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| SQLite | 查询能力更好，但 schema migration、导出、人工编辑和敏感数据隔离都增加复杂度 |
| DuckDB | 适合分析历史数据，不适合第一版工作流状态管理 |
| 远程数据库 | 与个人本地敏感数据目标冲突，完全不需要 |

### Cost

文件系统会带来一致性问题，例如用户手工改错字段、文件命名错误、周次目录缺失。解决方式是 CLI 做 schema 校验和 quality gate，而不是提前引入数据库。

### Revisit When

- 需要跨多年月度/年度统计。
- 需要收益归因、历史回测或仪表盘查询。
- 单纯靠文件读取已经影响性能或正确性。

## 5. Why Python

### Decision

第一版使用 Python 3.11+。

### Why

这个项目的技术工作集中在 OCR、表格处理、金融数据抓取、schema 校验和文件处理。Python 在这些方向上生态最成熟：

- OCR 和数据源库优先支持 Python。
- `pandas` 适合处理表格和第三方数据源返回。
- `pydantic` 适合定义严格 schema 和错误报告。
- `typer` 适合快速做清晰的 CLI。
- 测试和脚本分发成本低。

这里不需要高并发、复杂服务端或强类型前端，所以 TypeScript/Go/Rust 的优势不明显。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| TypeScript | 做 CLI 可以，但 OCR 和 A/H 股数据源生态不如 Python 直接 |
| Go | 分发好，但 OCR、pandas 类处理和投研数据生态弱 |
| Rust | 可靠性强，但开发成本超过第一版收益 |

### Cost

Python 环境和原生依赖可能让安装变复杂，尤其是 PaddleOCR。需要用清晰的安装文档、可选依赖分组和 fallback 策略降低风险。

## 6. Why PaddleOCR Primary and Tesseract Backup

### Decision

第一版 OCR 主选 PaddleOCR，Tesseract 作为备用。

### Why

截图来自东方财富 App，主要是中文、数字、表格和移动端 UI。识别难点不是单个字符，而是：

- 中文股票名。
- 股票代码。
- 成本价、现价、盈亏、数量等数值。
- 多列对齐和截图裁切。
- 深色/浅色模式、不同手机尺寸。

PaddleOCR 对中文 OCR 和表格/版面场景更贴近。Tesseract 成熟、轻量、可离线，但在移动端截图表格恢复上通常需要更多手工后处理，所以适合作为备用或降级方案。

### Why Not Cloud OCR

云 OCR 可能准确率高，但第一版不选，原因是：

- 截图包含真实持仓、成本、现金，隐私风险高。
- PRD 要求本地 OCR。
- 云服务会引入账号、费用、配额、网络和供应商绑定。
- 开源复用用户不一定愿意上传资产截图。

### Cost

PaddleOCR 依赖较重，首次安装可能更慢。这个代价可以接受，因为它换来的是更高概率跑通中文截图识别。

### Revisit When

- 真实截图测试显示 PaddleOCR 准确率不够。
- 安装成本成为用户最大阻碍。
- 用户明确愿意用云 OCR 换准确率。

## 7. Why OCR Draft Must Be Manually Confirmed

### Decision

OCR 只能生成草稿。股票代码、名称、持仓数量、成本价、最新价、盈亏、市场、可用现金必须人工确认。

### Why

这是整个方案里最重要的安全决策之一。投资研究系统可以接受“慢一点”，不能接受“错得很自信”。

OCR 错误的影响不是普通文本错别字，而可能直接影响：

- 仓位判断。
- 加仓或减仓金额。
- 盈亏归因。
- 现金可用性。
- 第二周复盘状态。

因此 OCR 的职责是降低录入成本，不是替代用户确认。人工确认把“机器猜测”转换成“可信输入”，后续 research、quality gate 和报告才有基础。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 完全信任 OCR | 风险不可接受，尤其是数量、价格和现金 |
| 完全手工录入 | 准确但成本高，无法实现 PRD 的降整理成本目标 |
| OCR + 自动修正 | 可以辅助，但不能替代确认；自动修正本身也可能引入错误 |

### Review Question

评审时应重点挑战：第一版人工确认形式是否足够轻？如果确认流程太繁琐，用户可能绕过它；如果太弱，系统会把 OCR 错误带入建议。

## 8. Why AKShare Primary and Tushare Optional

### Decision

第一版以 AKShare 作为默认公开数据源，Tushare Pro 作为可选增强，不作为默认依赖。

### Why

PRD 明确要求“免费公开数据源优先”和“不要求内置 API Key”。AKShare 符合第一版门槛：

- Python 生态直接可用。
- 覆盖 A 股、港股、行情、部分估值和财务数据。
- 不要求每个复用用户先申请 token。

Tushare Pro 数据结构更产品化，但需要 token 和权限条件。把它作为默认依赖会抬高第一版使用门槛，也不符合“未来 GitHub 用户 fork 后替换自己的数据即可复用”的目标。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| Tushare 默认 | token 和权限是门槛，不适合第一版默认路径 |
| 直接爬交易所/公司公告 | 维护成本高，结构差异大，第一版容易卡在适配细节 |
| 只允许手工 CSV | 稳定但失去自动整理研究数据的价值 |
| 多数据源同时强依赖 | 正确性可能更好，但第一版复杂度过高 |

### Cost

AKShare 是免费公开数据源聚合层，接口和字段稳定性需要持续验证。方案用数据源适配层和 schema 校验来降低影响：第三方字段变化只能影响 adapter，不能直接污染 evidence schema。

### Revisit When

- AKShare 目标数据覆盖不足。
- 免费接口频繁变更导致周流程不稳定。
- 用户愿意提供 Tushare token 并接受更高配置门槛。

## 9. Why Normalize Data Into Evidence Bundles

### Decision

所有行情、估值、财务、公告、行业、反向证据和退出条件先进入统一 evidence bundle，再供 Codex 生成报告。

### Why

Codex 直接读取零散数据源输出会带来三个问题：

1. 字段口径不一致，容易误读。
2. 缺失数据不明显，容易生成空泛判断。
3. 复盘时难以知道建议基于哪些证据。

Evidence bundle 是确定性程序和生成式写作之间的边界。它让系统可以在报告前回答：

- 这只股票有哪些证据？
- 哪些维度缺失？
- 每个结论引用什么来源？
- 这条操作建议为什么允许生成？

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| Prompt 直接读取原始 API 输出 | 快，但不可控，无法稳定做质量门禁 |
| 每只股票一篇自由格式研究笔记 | 可读性好，但结构化检查困难 |
| 只生成最终报告，不保存证据包 | 无法复盘，也无法解释建议来源 |

### Cost

Evidence schema 会带来前期设计成本。这个成本是必要的，因为 PRD 的 KR3 明确要求阻塞数据错误、逻辑空泛和缺少风险/退出条件的建议。

## 10. Why Quality Gate Must Run Before Report Generation

### Decision

正式周报生成前必须先运行 data gate、evidence gate 和 policy gate。

### Why

投资研究报告的最大失败模式不是“没有报告”，而是“数据不可信但报告看起来完整”。如果周报先给操作摘要，再在后面提示数据缺失，用户可能已经被结论影响。

所以流程必须反过来：

1. 先判断数据是否可信。
2. 再判断证据是否完整。
3. 再判断建议是否符合投资纪律。
4. 最后才允许输出操作摘要。

这与 PRD 中“三段式周报必须先说明数据是否可信”的要求一致。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 报告里自然语言提示风险 | 风险提示容易被忽略，且不能阻塞错误建议 |
| 只做 schema 校验 | schema 正确不代表证据完整或符合 policy |
| 让 Codex 自己判断是否阻塞 | 生成式判断不够稳定，必须有程序化门禁 |

### Cost

门禁会让流程更“硬”，用户可能遇到缺数据就无法得到买卖建议。这个代价符合价值投资研究的目标：宁可输出“不能建议”，也不输出缺依据的建议。

## 11. Why No Built-In LLM SDK

### Decision

仓库不内置 OpenAI 或其他 LLM SDK。报告生成由用户在 Codex 中按 Workflow 执行。

### Why

PRD 已经明确 Codex 是用户使用工具和执行环境，而不是产品里的内置服务。这个边界很重要：

- 不需要用户配置 API Key。
- 不需要处理模型供应商、计费、限流和请求日志。
- 不把仓库变成一个 SaaS 或自动投顾工具。
- Skill 和 Prompt Template 可以被用户阅读、修改和复用。

这个项目要沉淀的是研究框架和本地工具，而不是封装一个黑盒 LLM 应用。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 内置 OpenAI SDK 自动生成报告 | 违背 PRD 约束，增加 API Key 和敏感数据传输问题 |
| 接多个模型 provider | 复杂度更高，第一版没有必要 |
| 完全不用 Codex，只输出数据 | 会失去 PRD 要求的周报和计划级候选操作生成能力 |

### Cost

报告生成步骤依赖用户在 Codex 中执行 Workflow，不是纯脚本一键完成。这个代价是有意保留的：用户在生成和采纳建议之间必须保持人工参与。

## 12. Why Skills, Prompts, and Workflows Are Separate

### Decision

仓库中分别维护 Skills、Prompt Template 和 Workflow。

### Why

三者职责不同：

- Skill 定义 Codex 的行为边界和质量要求。
- Prompt Template 定义某类输出的上下文结构和格式要求。
- Workflow 定义一周流程中先做什么、后做什么、何时阻塞。

如果全部混在一个大 Prompt 里，后续会难以维护：OCR、投资纪律、证据包、周报、复盘都在同一段文本中纠缠。分开后，每个部分可以独立测试、改写和复用。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 一个总 Prompt 管所有流程 | 初期快，但会变成不可维护的大文本 |
| 只有脚本，没有 Skills | 无法约束 Codex 生成报告的行为 |
| 只有 Skills，没有 Prompt Template | 输出格式和上下文组织会不稳定 |

### Cost

文件数量会增加。为了避免复杂度失控，第一版只建议五个项目 Skill：investment policy、OCR confirmation、stock evidence、weekly report、action review。

## 13. Why `private/` Is a First-Class Boundary

### Decision

真实数据默认进入 `private/`，并通过 `.gitignore` 排除。

### Why

这个项目未来可能放到 GitHub 分享，但用户真实数据非常敏感。必须让“可公开内容”和“不可公开内容”在目录结构上天然分离。

公开内容包括：

- PRD。
- 技术方案。
- Prompt Template。
- Skills。
- Workflow。
- 脱敏样例。
- 配置示例。

私有内容包括：

- 真实截图。
- 持仓、成本、盈亏和现金。
- 周报。
- 候选操作。
- 投资纪律。
- 数据源缓存。

这不是普通工程整洁问题，而是产品安全边界。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 靠用户记住哪些文件不能提交 | 不可靠 |
| 每个敏感文件单独 ignore | 容易漏 |
| 单独建私有仓库 | 可行，但会降低未来开源模板复用便利性 |

### Cost

`private/` 目录内文件不能被 Git 管理，用户需要自行备份。第一版可以接受，因为泄露风险高于版本管理收益。

## 14. Why Not Automatic Trading

### Decision

系统只输出计划级候选操作，不接交易接口，不自动下单。

### Why

PRD 明确排除自动交易。技术上也应该保持这个边界：

- OCR 和公开数据源都不是交易级可靠数据。
- Codex 生成内容不是确定性交易策略。
- 价值投资场景需要用户最终判断。
- 自动交易会引入监管、风控、认证、权限和资金安全问题。

计划级候选操作的价值在于让用户更有纪律，而不是替用户交易。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 接券商 API 自动下单 | 严重越界，风险极高 |
| 生成可导入交易软件的订单文件 | 容易被误用为自动交易指令 |
| 只给方向不给计划 | 太空泛，达不到 PRD 的计划级要求 |

### Cost

用户需要手工执行交易。如果这个成本不能接受，说明用户需求已经偏向交易自动化，不属于第一版目标用户。

## 15. Why Plan-Level Actions Instead of Simple Recommendations

### Decision

候选操作必须包含方向、触发条件、金额或股数、目标仓位、分批计划、风险条件、退出条件、复盘日期和证据引用。

### Why

“建议买入/持有/卖出”对真实决策帮助有限。它缺少关键约束：

- 什么时候做？
- 做多少？
- 如果错了怎么办？
- 多久复盘？
- 依据是什么？

计划级候选操作让建议可执行、可拒绝、可复盘。它也能暴露建议是否空泛：如果写不出触发条件、退出条件和证据引用，说明不应该给建议。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 只给评级 | 太粗糙，不可执行 |
| 只给研究结论，不给操作 | 安全但无法满足 PRD 的候选操作目标 |
| 直接给交易指令 | 越过人工判断边界 |

### Cost

生成计划级操作要求更多证据，流程更慢。但这是 KR2 和 KR3 的核心，不应简化。

## 16. Why Two-Week Closure Is the First Acceptance Target

### Decision

第一版以连续两周跑通作为完成标准。

### Why

一周只能证明“能生成报告”。两周才能证明：

- action ID 是否稳定。
- 用户是否真的会采纳、拒绝或执行建议。
- 新截图能否校验上周持仓和现金变化。
- 周报是否能进入真实决策参考。
- 复盘记录是否有价值。

这比堆更多功能更能验证产品风险。

### Alternatives Considered

| Alternative | Why Not First |
| --- | --- |
| 一周 Demo 即完成 | 无法验证复盘闭环 |
| 先做历史仪表盘 | 容易偏离核心流程 |
| 先支持更多资产类型 | 会扩大数据源和研究规则复杂度 |

### Cost

第一版看起来功能范围不大，但验证周期至少需要两周。这个代价值得，因为它验证的是用户真实使用，而不是一次性生成能力。

## 17. Review Checklist

评审这份技术方案时，建议按下面的问题判断：

1. CLI 是否足够支撑第一版真实使用，还是人工确认必须提前做 Web UI？
2. 文件系统是否足够支撑两周闭环，是否有必须提前引入数据库的理由？
3. PaddleOCR 的安装成本是否可接受？
4. AKShare 是否足够覆盖用户当前持仓和自选股？
5. Evidence bundle 的字段是否足够让 Codex 写出可信研究？
6. Quality gate 是否过严，导致用户经常拿不到建议？
7. `private/` 隔离是否足够防止误提交真实数据？
8. 不内置 LLM SDK 是否符合预期的使用体验？
9. 计划级候选操作是否会被用户真正使用，而不是成为形式化输出？

## 18. Implementation Implications

这份 why-first 方案会直接影响实现顺序：

1. 先实现 schema、目录边界和 `.gitignore`，因为它们定义可信数据和敏感数据边界。
2. 再实现 OCR 草稿和人工确认，因为没有可信输入就不能做研究。
3. 再实现数据源 adapter 和 evidence bundle，因为报告必须基于统一证据。
4. 再实现 quality gate，因为它决定能不能生成建议。
5. 最后写 Skills、Prompt Template 和 Workflow，因为它们应围绕已经稳定的数据结构工作。

如果实现顺序反过来，先写 Prompt 或周报模板，很容易生成好看的文本，但没有可验证的数据基础。

## 19. What Would Change My Mind

下面这些事实会推翻当前方案：

- 真实用户无法接受 CLI 人工确认，必须有本地校对 UI。
- PaddleOCR 在真实东方财富截图上的准确率低到无法节省整理成本。
- AKShare 无法稳定覆盖用户主要持仓和自选股。
- 用户明确希望完全离线，不允许 Codex 读取真实数据上下文。
- 用户希望自动交易或交易提醒，这会变成另一个产品，不应在本方案内扩展。

## 20. References

- PaddleOCR documentation: https://www.paddleocr.ai/
- Tesseract documentation: https://tesseract-ocr.github.io/tessdoc/
- AKShare GitHub: https://github.com/akfamily/akshare
- AKShare stock data docs: https://akshare.akfamily.xyz/data/stock/stock.html
- Tushare docs: https://tushare.pro/
