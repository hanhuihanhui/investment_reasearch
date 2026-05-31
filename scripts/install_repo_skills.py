from pathlib import Path
import shutil


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "skills"
DEST = Path.home() / ".codex" / "skills"


def main() -> None:
    if not SOURCE.exists():
        raise SystemExit(f"missing source skills dir: {SOURCE}")
    DEST.mkdir(parents=True, exist_ok=True)
    installed = []
    for skill_dir in sorted(p for p in SOURCE.iterdir() if p.is_dir()):
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.exists():
            raise SystemExit(f"missing SKILL.md: {skill_dir}")
        target = DEST / skill_dir.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(skill_dir, target)
        installed.append(skill_dir.name)
    print("Installed repo skills:")
    for name in installed:
        print(f"- {name}")
    print("Restart Codex to pick up new skills.")


if __name__ == "__main__":
    main()
