"""One-command installer for mounting the 3 open-sourced compute skills into local AI coding harnesses
(Google Antigravity / Codex ~/.agents/skills and Claude Code ~/.claude/skills) and checking readiness.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_SRC = ROOT / "skills"
SKILL_NAMES = ("modelscope-compute", "inkstone-compute", "moark-compute")


def default_targets() -> list[Path]:
    home = Path.home()
    return [home / ".agents" / "skills", home / ".claude" / "skills"]


def env_present(name: str) -> bool:
    if os.getenv(name):
        return True
    if sys.platform == "win32":
        try:
            import winreg
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as h:
                val = winreg.QueryValueEx(h, name)[0]
                return bool(str(val).strip())
        except Exception:
            return False
    return False


def main() -> None:
    parser = argparse.ArgumentParser(description="Install the 3 compute skills for local AI Agents")
    parser.add_argument("--dry-run", action="store_true", help="Preview copy targets without modifying disk")
    parser.add_argument("--install-deps", action="store_true", help="Install Python deps (requests, paramiko)")
    parser.add_argument("--target", action="append", type=Path, help="Custom skills directory (repeatable)")
    args = parser.parse_args()

    targets = args.target or default_targets()
    actions = []

    for base in targets:
        for name in SKILL_NAMES:
            src = SKILLS_SRC / name
            dst = base / name
            if not src.exists():
                raise FileNotFoundError(f"Missing bundled skill directory: {src}")
            actions.append({"skill": name, "src": str(src), "dst": str(dst)})
            if not args.dry_run:
                dst.parent.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)

    deps_installed = False
    if args.install_deps and not args.dry_run:
        req = SKILLS_SRC / "moark-compute" / "requirements.txt"
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(req)], check=True)
        deps_installed = True

    env_status = {
        "MODELSCOPE_API_TOKEN": env_present("MODELSCOPE_API_TOKEN"),
        "DISCOVERY_ACCESS_KEY": env_present("DISCOVERY_ACCESS_KEY"),
        "DISCOVERY_SECRET_KEY": env_present("DISCOVERY_SECRET_KEY"),
        "MOARK_API_KEY": env_present("MOARK_API_KEY"),
    }

    print(
        json.dumps(
            {
                "dry_run": args.dry_run,
                "mounted": actions,
                "deps_installed": deps_installed,
                "env_keys_present": env_status,
                "next_step": "Fill missing keys per docs/SETUP_KEYS.md, then run: python scripts/wish_probe.py",
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
