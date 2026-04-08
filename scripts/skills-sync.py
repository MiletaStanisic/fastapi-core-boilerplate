from __future__ import annotations

import json
import subprocess
from pathlib import Path


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, check=True)


def main() -> None:
    repo_root = Path(__file__).resolve().parents[1]
    lock = json.loads((repo_root / "skills-lock.json").read_text(encoding="utf-8"))
    vendor = lock.get("vendor", {})

    if not vendor.get("enabled", False):
        print("Vendor skills sync skipped (vendor.enabled=false).")
        return

    vendor_root = repo_root / ".agents" / "vendor"
    vendor_dir = vendor_root / "vercel-agent-skills"
    vendor_root.mkdir(parents=True, exist_ok=True)

    source = str(vendor.get("source", "")).strip()
    ref = str(vendor.get("ref", "")).strip()
    if not source or not ref:
        raise RuntimeError(
            "Invalid vendor config. Expected non-empty source/ref in skills-lock.json"
        )

    if not vendor_dir.exists():
        run(["git", "clone", "--filter=blob:none", source, str(vendor_dir)])

    run(["git", "-C", str(vendor_dir), "fetch", "--depth=1", "origin", ref])
    run(["git", "-C", str(vendor_dir), "checkout", "--force", ref])

    print(f"Synced vendor skills to {ref}")


if __name__ == "__main__":
    main()
