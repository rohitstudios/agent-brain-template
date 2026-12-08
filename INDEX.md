# INDEX

Fixed vocabulary of 8 fact labels: `voice` `rules` `roster` `work` `tech` `food` `projects` `people`. `decisions.md` stays at the repository root and is not a `facts/` label. Adding a new label requires owner approval.

## Topic → file

| Label / Topic | File |
|---|---|
| identity | `core/me.md` (always loaded) |
| voice | `core/voice.md` (always loaded) and `facts/voice.md` (optional dated lines) |
| rules | `core/rules.md` (always loaded) and `facts/rules.md` |
| roster | `core/roster.md` (always loaded; sole source of truth) and `TEAM.md` (generated) |
| work | `facts/work.md` |
| tech | `facts/tech.md` |
| food | `facts/food.md` |
| projects | `facts/projects.md` |
| people | `facts/people.md` (optional dated lines for collaborators) |
| decisions (root file, not a facts label) | `decisions.md` |
| cold-start loader | `AGENTS.md` (`CLAUDE.md` and `GEMINI.md` each contain `@AGENTS.md`) |
| superseded history | `archive/superseded/<label>.md` |
| expired legacy notes | `archive/legacy/` (read-only; never auto-loaded) |
| short-term capture | `inbox.md`, `log/YYYY-MM-DD.md`, `log/handoffs/YYYY-MM-DD-<topic>.md` |
| evals | `evals/brain-eval.md` (never auto-loaded) |
| taste and rejected drafts | `playbooks/taste.md` (on demand) |
| voice registers and refinement loops | `playbooks/voice-registers.md`, `playbooks/refinement-loops.md` (on demand) |
| skills | `skills/README.md`, `skills/<slug>/SKILL.md` (on demand) |
| scanner scope | `ops/scanner-scope.md` |

## Lookup ladder (stop at the first hit)

Stop at the first file that answers the query. For "latest / newest" questions, scan to the last appended dated line because notes are append-only.

1. Boot context already loaded (`AGENTS.md`, `core/me.md`, `core/voice.md`, `core/rules.md`, `core/roster.md` — together ≤ 2,500 tokens).
2. Targeted search in the mapped `facts/<label>.md` file (`rg -n "\[<label>\]" facts/<label>.md`).
3. Open the single matching file (target ≤ 1 page, split at 20 KB).
4. Search `archive/superseded/` if prior wording or rationale is needed.
5. Search `log/` and `inbox.md` for recent unpromoted captures (never auto-injected).

## Staging → promotion flow & write path

1. **Stage candidates:** Agents write candidate lines to a local staging area or commit them to `proposed/inbox-append.md` (format: `- [YYYY-MM-DD] [label] fact — source: <actor/context>`).
2. **Nightly bundle:** A scheduled nightly reviewer collects staged candidate lines and bundles them into **ONE** `proposed/YYYY-MM-DD-<actor>-<topic>` branch and pull request. (`proposed-pr.yml` folds `proposed/inbox-append.md` into `inbox.md`, regenerates `TEAM.md` if `core/roster.md` changed, and runs `brain_guard.py`.)
3. **Owner merge:** Only the owner approves and merges pull requests to `main`. Never push directly to `main` and never auto-merge.
4. **Supersede, never delete:** When a fact changes, move the old line and reason to `archive/superseded/<label>.md`, leave the clean replacement in `facts/<label>.md` with `(replaces YYYY-MM-DD)`, and log the rationale in `decisions.md`. Never leave struck-through lines in active `facts/`.

## Size caps & guards

- `AGENTS.md` + `core/*`: ≤ 2,500 tokens total (`chars // 4`).
- `decisions.md`: roll older blocks to `archive/superseded/decisions.md` once it exceeds 12 KB.
- `facts/<label>.md`: split into `facts/<label>/INDEX.md` plus per-entity files once it exceeds 20 KB (hard cap: 32 KB per file; 1 MB repo warning).
