from __future__ import annotations

import json
import sys
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    lock = json.loads((repo_root / "skills-lock.json").read_text(encoding="utf-8"))

    missing: list[str] = []
    local_skills = lock.get("requiredLocalSkills", [])
    vendor = lock.get("vendor", {})
    vendor_dir = repo_root / ".agents" / "vendor" / "vercel-agent-skills"

    for local_skill in local_skills:
        if not (repo_root / local_skill).exists():
            missing.append(local_skill)

    if vendor.get("enabled", False):
        for vendor_skill in vendor.get("requiredSkills", []):
            full_path = vendor_dir / vendor_skill
            if not full_path.exists():
                missing.append(f".agents/vendor/vercel-agent-skills/{vendor_skill}")

    if missing:
        print("Missing required skills:", file=sys.stderr)
        for item in missing:
            print(f"- {item}", file=sys.stderr)
        if vendor.get("enabled", False):
            print("Run: python scripts/skills-sync.py", file=sys.stderr)
        raise SystemExit(1)

    print("Skill verification passed.")


if __name__ == "__main__":
    main()
