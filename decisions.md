# Decisions
Dated architectural and operational decisions and their rationale. Append-only: never delete entries.
When a decision is replaced, move the old line to `archive/superseded/decisions.md`, leave the current decision here with `(replaces YYYY-MM-DD)`, and keep the rationale on the line.
Rollover rule: once `decisions.md` exceeds 12 KB, roll older blocks to `archive/superseded/decisions.md` so this file stays concise and current.

## Standing decisions

- [2026-10-05] Adopt a four-role assistant roster (`Chief of Staff`, `Builder`, `Researcher`, `Podcaster`) with `core/roster.md` as the sole source of truth and `TEAM.md` generated via `.github/scripts/gen_team.py`. — source: Alex Example, initial setup
- [2026-10-18] All brain writes go through `proposed/YYYY-MM-DD-<actor>-<topic>` pull requests guarded by `brain_guard.py`; agents stage candidates to `inbox.md` or a workspace staging area, a nightly reviewer bundles them into ONE PR, and only the owner merges. — source: Alex Example, governance review (replaces 2026-10-05)
- [2026-11-02] Enforce the 20 KB split rule for `facts/<label>.md` (promote to `facts/<label>/INDEX.md` + per-entity files before hitting the 32 KB hard cap) and the 12 KB rollover rule for `decisions.md`. — source: Builder, repo scaling audit
