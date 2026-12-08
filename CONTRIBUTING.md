# Contributing

Both humans and AI assistants follow the same write rules so the repository stays clean, auditable, and free of secrets.

## Write workflow
1. Never push directly to `main` and never auto-merge pull requests.
2. Create a branch named `proposed/YYYY-MM-DD-<actor>-<topic>` (for example, `proposed/2026-11-10-builder-ci-docs`).
3. Stage quick notes in `inbox.md` (or `proposed/inbox-append.md`) using:
   ```markdown
   - [YYYY-MM-DD] [label] concise note — source: <actor/context>
   ```
4. Promote durable facts into `facts/<label>.md` using a label from `INDEX.md`.

## Superseding and rollover rules
- **Never delete** lines from `facts/`, `decisions.md`, or `archive/`.
- **Never use strikethroughs (`~~`)** in active `facts/`.
- When a fact or decision changes:
  1. Move the old line (with `superseded YYYY-MM-DD: <reason>`) to `archive/superseded/<label>.md` (or `archive/superseded/decisions.md`).
  2. Write the updated clean line in `facts/<label>.md` (or `decisions.md`) with `(replaces YYYY-MM-DD)` before `— source:`.
  3. Record the rationale in `decisions.md`.
- **12 KB rollover (`decisions.md`):** Once `decisions.md` exceeds 12 KB, roll older blocks to `archive/superseded/decisions.md`.
- **20 KB split (`facts/<label>.md`):** Once a fact file exceeds 20 KB, split it into `facts/<label>/INDEX.md` plus per-entity markdown files (hard cap: 32 KB).

## Updating the roster
Edit `core/roster.md`, then regenerate `TEAM.md` in the same PR:
```bash
python .github/scripts/gen_team.py --repo .
```

## Running checks before opening a PR
```bash
python .github/scripts/brain_guard.py --repo . --mode proposed --base origin/main
python .github/scripts/gen_team.py --repo . --check
python -m unittest discover -s .github/scripts -p "test_*.py" -v
```
