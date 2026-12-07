#!/usr/bin/env python3
"""Create the project files required by the design-system slide workflow."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_ROOT / "scripts"
TEMPLATES_DIR = SKILL_ROOT / "templates"


def copy_if_missing(source: Path, target: Path, created: list[str], skipped: list[str]):
    if target.exists():
        skipped.append(str(target))
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    created.append(str(target))


def main():
    parser = argparse.ArgumentParser(
        description="Initialize design tokens, brand guidance, and slide assets"
    )
    parser.add_argument(
        "--project-root",
        default=os.environ.get("DESIGN_SYSTEM_PROJECT_ROOT") or os.getcwd(),
        help="Project root to initialize (default: current directory)",
    )
    args = parser.parse_args()

    project_root = Path(args.project_root).expanduser().resolve()
    project_root.mkdir(parents=True, exist_ok=True)

    created = []
    skipped = []
    tokens_json = project_root / "assets" / "design-tokens.json"
    tokens_css = project_root / "assets" / "design-tokens.css"
    animations_css = project_root / "assets" / "css" / "slide-animations.css"
    brand_guidelines = project_root / "docs" / "brand-guidelines.md"
    slides_dir = project_root / "assets" / "designs" / "slides"

    copy_if_missing(
        TEMPLATES_DIR / "design-tokens-starter.json", tokens_json, created, skipped
    )
    copy_if_missing(
        TEMPLATES_DIR / "slide-animations.css", animations_css, created, skipped
    )
    copy_if_missing(
        TEMPLATES_DIR / "brand-guidelines-starter.md",
        brand_guidelines,
        created,
        skipped,
    )

    slides_dir.mkdir(parents=True, exist_ok=True)

    if tokens_css.exists():
        skipped.append(str(tokens_css))
    else:
        node = shutil.which("node")
        if not node:
            print("Error: Node.js is required to generate design-tokens.css", file=sys.stderr)
            return 1
        result = subprocess.run(
            [
                node,
                str(SCRIPTS_DIR / "generate-tokens.cjs"),
                "--config",
                str(tokens_json),
                "--output",
                str(tokens_css),
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
        )
        if result.returncode != 0:
            print(result.stderr or result.stdout, file=sys.stderr)
            return result.returncode
        created.append(str(tokens_css))

    print(f"Design-system project ready: {project_root}")
    for label, paths in (("Created", created), ("Kept", skipped)):
        for path in paths:
            print(f"  {label}: {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
