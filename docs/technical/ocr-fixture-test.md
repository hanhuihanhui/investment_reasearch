# OCR Fixture Test

日期：2026-05-24

这个测试夹具用于验证东方财富截图 OCR 的第一条真实样本。它先不要求 OCR 代码已经完成，而是先固定输入目录和期望输出格式。

## Directory A

把截图放到：

```text
private/ocr-fixture/screenshots/
```

建议文件名：

```text
holdings.png
watchlist.png
cash.png
```

如果你只想先测一张截图，也可以只放其中一个文件。真实截图属于敏感数据，`private/` 已经被 `.gitignore` 排除。

## File B

把截图里真实看到的信息填到：

```text
private/ocr-fixture/expected.yaml
```

这个文件不是 OCR 输出，而是人工标注的期望结果。后续 OCR 单测会读取截图，跑 OCR，再和这里的字段做对比。

## Expected Format

`expected.yaml` 的结构分三块：

- `holdings`：持仓截图里实际有的股票。
- `watchlist`：自选截图里实际有的股票。
- `cash`：资产/现金截图里的现金和总资产。

字段可以先少填，但建议至少填截图中清楚可见的字段。这个 fixture 用于 OCR 单测，字段值优先填写截图原始可见文本，例如 `上海A股`、`深圳A股`、`人民币`。后续 confirmation/schema 单测再把这些值归一化成 `CN_A`、`HK`、`CNY` 等结构化枚举。

OCR 单测只应比较你填了的字段，空字段不参与断言。

## Matching Rule

后续 OCR 单测应遵守：

1. 只比较 `expected.yaml` 中非空字段。
2. 股票代码、股票名称、市场和币种按截图原始可见文本精确匹配。
3. 金额和价格字段允许配置容差。
4. 缺少截图时跳过对应分组，不把它当成失败。
5. OCR 低置信字段应该进入 warning，而不是直接覆盖期望值。
