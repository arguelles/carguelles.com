"""Refuse to go live while placeholders remain.

Usage: python scripts/check_release.py PUBLIC_DIR [--allow-drafts]

Exit 1 (listing offenders) if any built page contains a draft badge, a placeholder image,
or a placeholder person. Press entries without a url are reported as a warning.
With --allow-drafts, everything is reported as a warning and the exit code is 0.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

PATTERNS = {
    "draft-badge": "page still marked draft_review",
    "placeholder.svg": "placeholder image in use",
    "data-placeholder": "placeholder person in data/people.yaml",
}


def scan(public: Path) -> tuple[list[str], list[str]]:
    """Return (blockers, warnings). Press items without a link are a warning: they render as text."""
    problems: list[str] = []
    warnings: list[str] = []
    for page in sorted(public.rglob("*.html")):
        text = page.read_text(encoding="utf-8", errors="replace")
        for needle, why in PATTERNS.items():
            if needle in text:
                problems.append(f"{page.relative_to(public)}: {needle} ({why})")
    press = Path("data/press.yaml")
    if press.exists():
        missing = [e["outlet"] for e in yaml.safe_load(press.read_text()) if not e.get("url")]
        if missing:
            warnings.append(f"data/press.yaml: {len(missing)} entries without url ({', '.join(missing[:5])}...)")
    return problems, warnings


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("public", type=Path)
    ap.add_argument("--allow-drafts", action="store_true")
    args = ap.parse_args()
    problems, warnings = scan(args.public)
    for w in warnings:
        print(f"warning: {w}")
    if not problems:
        print("release check: clean" + (f" ({len(warnings)} warning(s))" if warnings else ""))
        return 0
    label = "warning" if args.allow_drafts else "blocker"
    for p in problems:
        print(f"{label}: {p}")
    print(f"release check: {len(problems)} {label}(s)")
    return 0 if args.allow_drafts else 1


if __name__ == "__main__":
    sys.exit(main())
