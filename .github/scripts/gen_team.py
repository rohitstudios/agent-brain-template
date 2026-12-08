#!/usr/bin/env python3
"""Generate TEAM.md from core/roster.md. No model, stdlib only.
Usage: gen_team.py [--repo DIR] [--check]
--check exits 1 if TEAM.md differs from the generated text (and writes nothing).
"""
import argparse
import re
import sys
from pathlib import Path

BANNER = (
    "<!-- GENERATED from core/roster.md by .github/scripts/gen_team.py. "
    "Do not edit by hand; change core/roster.md in a roster PR. -->\n"
)


def build(repo: Path) -> str:
    roster = (repo / "core" / "roster.md").read_text(encoding="utf-8")
    names, seen = [], set()
    for m in re.finditer(r"\*\*([^*\n]+)\*\*", roster):
        n = m.group(1).strip()
        if n and n not in seen:
            seen.add(n)
            names.append(n)
    body = roster.replace("# Roster", "# TEAM", 1)
    out = BANNER + body.rstrip() + "\n"
    out += "\n## Assistants named above (generated index)\n" + "".join(f"- {n}\n" for n in names)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    repo = Path(a.repo)
    text = build(repo)
    dest = repo / "TEAM.md"
    cur = dest.read_text(encoding="utf-8") if dest.exists() else None
    if a.check:
        return 0 if cur == text else 1
    if cur != text:
        dest.write_text(text, encoding="utf-8")
        print("TEAM.md updated")
    else:
        print("TEAM.md already current")
    return 0


if __name__ == "__main__":
    sys.exit(main())
