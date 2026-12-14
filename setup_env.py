#!/usr/bin/env python3
"""Install the maniplot Agent Skill. Install the Python package separately."""

import argparse
import shutil
from pathlib import Path

SKILL_SRC = Path(__file__).resolve().parent / "skills" / "maniplot"


def install_skill(skills_dir: Path) -> None:
    """Link the skill into a skills directory, preserving existing entries."""
    dst = skills_dir.expanduser() / SKILL_SRC.name
    if dst.is_symlink() or dst.exists():
        if dst.resolve() == SKILL_SRC:
            print(f"Already linked: {dst}")
        else:
            print(f"Skipped existing skill: {dst}")
        return

    dst.parent.mkdir(parents=True, exist_ok=True)
    try:
        dst.symlink_to(SKILL_SRC, target_is_directory=True)
    except OSError:
        shutil.copytree(SKILL_SRC, dst)
        print(f"Copied to {dst}. Update this copy manually when the source changes.")
    else:
        print(f"Linked {dst} -> {SKILL_SRC}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--skills-dir", type=Path, default=Path.home() / ".agents" / "skills",
        help="Parent directory for the maniplot skill (default: ~/.agents/skills)",
    )
    install_skill(parser.parse_args().skills_dir)


if __name__ == "__main__":
    main()
