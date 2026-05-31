from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SKILLS = {
    "investment-policy-builder": [
        "private/policies/investment_policy.md",
        "private/policies/investment_policy.yaml",
        "Guardrails",
    ],
    "screenshot-ocr-confirmation": [
        "private/ocr-fixture/expected.yaml",
        "confirmed_snapshot.yaml",
        "OCR draft is never trusted",
    ],
    "stock-evidence-builder": [
        "research_sources.md",
        "evidence_bundle.yaml",
        "Browse current public sources",
    ],
    "weekly-report-generator": [
        "weekly_report.md",
        "action_plans.yaml",
        "decision rationale",
    ],
    "action-review": [
        "review_result.yaml",
        "previous_week",
        "Do not overwrite user-recorded status",
    ],
}

REQUIRED_FILES = [
    "workflows/weekly-research.md",
    "workflows/weekly-review.md",
    "prompts/weekly-report.md",
    "prompts/action-plan.md",
    "prompts/stock-evidence.md",
    "prompts/review.md",
    "docs/technical/next-week-codex-workflow.md",
]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(f"VERIFY_FAIL: {message}")


def read(path: Path) -> str:
    require(path.exists(), f"missing file: {path.relative_to(ROOT)}")
    return path.read_text(encoding="utf-8")


def verify_skill(name: str, needles: list[str]) -> None:
    skill_dir = ROOT / "skills" / name
    if not skill_dir.exists():
        skill_dir = ROOT / ".agents" / "skills" / name
    text = read(skill_dir / "SKILL.md")
    require(text.startswith("---\n"), f"{name} missing YAML frontmatter")
    require(f"name: {name}" in text, f"{name} frontmatter name mismatch")
    require("description:" in text, f"{name} missing description")
    require("## Inputs" in text, f"{name} missing Inputs section")
    require("## Workflow" in text, f"{name} missing Workflow section")
    require("## Output" in text, f"{name} missing Output section")
    for needle in needles:
        require(needle in text, f"{name} missing contract text: {needle}")


def main() -> None:
    for name, needles in SKILLS.items():
        verify_skill(name, needles)

    for rel in REQUIRED_FILES:
        text = read(ROOT / rel)
        require(len(text.strip()) > 0, f"{rel} is empty")

    review = read(ROOT / "workflows" / "weekly-review.md")
    for needle in [
        "Copy-Paste Codex Prompt",
        "2026-W22",
        "screenshot-ocr-confirmation",
        "action-review",
        "stock-evidence-builder",
        "weekly-report-generator",
        "verify_skills_contract.py",
    ]:
        require(needle in review, f"weekly-review missing {needle}")

    print("VERIFY_OK skills contract is complete")


if __name__ == "__main__":
    main()
