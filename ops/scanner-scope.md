# Scanner scope (brain-guard)
Model-free checks enforced by `.github/scripts/brain_guard.py` on pull requests (`proposed` mode) and pushes to `main` (`main` mode).

## Blocked repo-wide
- Private keys, AWS keys, GitHub tokens, API keys, JWTs, bearer tokens, URL credentials/token params, and secret assignments.
- SSNs, phone numbers, long digit runs, payment-card patterns, account numbers, street addresses, P.O. boxes, and access codes.

## Warnings
- Email addresses and long token-like strings (`check:email-address`, `check:long-token-like`).
- Files over 20 KB (split per `INDEX.md` rule); `AGENTS.md` + `core/*` over 2,500 tokens; repo size over 1 MB; `TEAM.md` out of sync with `core/roster.md`.

## Structural & governance checks
- Path allowlist, UTF-8 text only (no symlinks or binaries), 32 KB per-file hard cap.
- `CLAUDE.md` and `GEMINI.md` must equal `@AGENTS.md`.
- `skills/<slug>/SKILL.md` frontmatter must define `name` (matching `<slug>`) and `description`.
- `facts/<label>.md` lines starting with `- [` must match `- [YYYY-MM-DD] [label] fact — source: <actor/context>` with no `~~` strikethroughs.
- PR diffs (`proposed` mode): `.github/`, `CODEOWNERS`, `.gitignore`, `.gitattributes`, and `LICENSE` are owner-only; `facts/`, `archive/`, and `decisions.md` files cannot be deleted; removed lines must be moved within the same file or copied to `archive/superseded/`.
