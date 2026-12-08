# tech
One fact per line: `- [YYYY-MM-DD] [tech] fact — source: <actor/context>`. Active files stay current-state only. When a fact changes, move the old line and the reason to `archive/superseded/tech.md`, leave the clean fact here with `(replaces YYYY-MM-DD)`, and log the rationale in `decisions.md`. Never delete. Tag unsure items `[confirm]`. If this file exceeds 20 KB, split it to `facts/tech/INDEX.md` plus per-entity files.

- [2026-10-10] [tech] Primary workstation uses a standing desk, mechanical keyboard, and Linux/macOS-compatible shell tooling — source: Alex Example, setup note
- [2026-10-14] [tech] Preferred languages for automation and internal tools are Python 3 (stdlib-first) and TypeScript — source: Builder, repo audit
- [2026-11-04] [tech] Pre-commit and CI checks run stdlib-only Python linters without requiring external API keys — source: Builder, CI setup
