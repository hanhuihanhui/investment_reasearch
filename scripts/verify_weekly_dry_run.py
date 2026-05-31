from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WEEK_DIR = ROOT / "private" / "weeks" / "2026-W21"

REQUIRED_FILES = [
    ROOT / "private" / "ocr-fixture" / "screenshots" / "holdings.png",
    ROOT / "private" / "ocr-fixture" / "screenshots" / "watchlist.png",
    ROOT / "private" / "ocr-fixture" / "screenshots" / "cash.png",
    ROOT / "private" / "ocr-fixture" / "expected.yaml",
    ROOT / "private" / "policies" / "investment_policy.md",
    ROOT / "private" / "policies" / "investment_policy.yaml",
    WEEK_DIR / "week_run.yaml",
    WEEK_DIR / "confirmed_snapshot.yaml",
    WEEK_DIR / "evidence_bundle.yaml",
    WEEK_DIR / "quality_gate.yaml",
    WEEK_DIR / "weekly_report.md",
    WEEK_DIR / "action_plans.yaml",
    WEEK_DIR / "research_sources.md",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"VERIFY_FAIL: {message}")


def read(path: Path) -> str:
    require(path.exists(), f"missing file: {path.relative_to(ROOT)}")
    return path.read_text(encoding="utf-8")


def main() -> None:
    for path in REQUIRED_FILES:
        require(path.exists(), f"missing required file: {path.relative_to(ROOT)}")

    snapshot = read(WEEK_DIR / "confirmed_snapshot.yaml")
    evidence = read(WEEK_DIR / "evidence_bundle.yaml")
    gate = read(WEEK_DIR / "quality_gate.yaml")
    report = read(WEEK_DIR / "weekly_report.md")
    actions = read(WEEK_DIR / "action_plans.yaml")

    for needle in [
        'week_id: "2026-W21"',
        'stock_code: "600900"',
        'stock_code: "601717"',
        'stock_code: "600941"',
        'stock_code: "000651"',
        'stock_code: "513330"',
        'stock_code: "513220"',
        'available_cash: "212249.35"',
        'total_assets: "768528.15"',
    ]:
        require(needle in snapshot, f"confirmed snapshot missing {needle}")

    require('overall_status: "warn"' in gate, "quality gate must be warn after selected public research")
    require('report_allowed: true' in gate, "quality gate must allow report")
    require('trade_action_recommendations_allowed: true' in gate, "selected researched trade action recommendations must be allowed")
    require('observation_actions_allowed: true' in gate, "observation actions must be allowed")

    require("selected_research_evidence:" in evidence, "selected research evidence overlay missing")
    require("EVR-2026W21-CN_A-600900" in evidence, "600900 researched evidence missing")
    require("EVR-2026W21-CN_A-601717" in evidence, "601717 researched evidence missing")
    require("EVR-2026W21-CN_A-600941" in evidence, "600941 researched evidence missing")
    require("EVR-2026W21-CN_A-000651" in evidence, "000651 researched evidence missing")
    require("EVR-2026W21-CN_A-600036" in evidence, "600036 researched evidence missing")
    require("EVR-2026W21-HK-00981" in evidence, "00981 researched evidence missing")
    require("EVR-2026W21-CN_A-513330" in evidence, "513330 ETF researched evidence missing")
    require("EVR-2026W21-CN_A-513220" in evidence, "513220 ETF researched evidence missing")
    require("EVR-2026W21-CN_A-601398" in evidence, "601398 researched evidence missing")
    require("EVR-2026W21-HK-00100" in evidence, "00100 researched evidence missing")
    require("EVR-2026W21-HK-09988" in evidence, "09988 researched evidence missing")
    require("EVR-2026W21-HK-00700" in evidence, "00700 researched evidence missing")
    require("EVR-2026W21-CN_A-002594" in evidence, "002594 researched evidence missing")
    require('excluded_codes: ["03690"]' in evidence, "03690 exclusion missing")
    require("portfolio_evidence:" in evidence, "portfolio cash evidence missing")

    require("candidate_actions:" in actions, "candidate actions section missing")
    require("blocked_conclusions:" in actions, "blocked conclusions section missing")
    require("plan_level_candidate: true" in actions, "plan-level candidate flag missing")
    require("trade_order: false" in actions, "candidate actions must be non-trade")
    require("ACT-2026W21-CN_A-000651-ADD-001" in actions, "000651 staged add candidate missing")
    require("ACT-2026W21-CN_A-600036-START-001" in actions, "600036 start position candidate missing")
    require("ACT-2026W21-CN_A-600941-REDUCE-001" in actions, "600941 reduce candidate missing")
    require("ACT-2026W21-HK-00981-OBSERVE-001" in actions, "00981 observe candidate missing")
    require("ACT-2026W21-CN_A-513330-ETF-001" in actions, "513330 ETF candidate missing")
    require("ACT-2026W21-CN_A-513220-ETF-001" in actions, "513220 ETF candidate missing")
    require("ACT-2026W21-CN_A-601398-OBSERVE-001" in actions, "601398 observe candidate missing")
    require("ACT-2026W21-HK-00100-OBSERVE-001" in actions, "00100 observe candidate missing")
    require("ACT-2026W21-HK-09988-OBSERVE-001" in actions, "09988 observe candidate missing")
    require("ACT-2026W21-HK-00700-OBSERVE-001" in actions, "00700 observe candidate missing")
    require("ACT-2026W21-CN_A-002594-OBSERVE-001" in actions, "002594 observe candidate missing")
    require("cash_plan:" in actions, "cash plan missing")
    require("comparison_template:" in actions, "comparison template missing")
    require("blocked_conclusions: []" in actions, "blocked conclusions should be empty after including all requested names")
    require("美团-W 03690 已按用户要求剔除本轮分析" in actions, "03690 exclusion note missing")

    for needle in [
        "可作为计划级候选操作的结论",
        "被阻塞或剔除的结论",
        "美团-W",
        "MINIMAX-W",
        "阿里巴巴-W",
        "腾讯控股",
        "比亚迪",
        "小额分批加仓",
        "小仓位建仓",
        "ETF 已纳入",
        "现金处理",
        "统一候选模板",
        "决策依据与推导过程",
        "当前事实",
        "正向依据",
        "反向证据",
        "纪律约束",
        "推导结论",
        "Quality gate 当前状态：**warn**",
    ]:
        require(needle in report, f"weekly report missing section/text: {needle}")

    print("VERIFY_OK weekly dry run artifacts are complete")


if __name__ == "__main__":
    main()
