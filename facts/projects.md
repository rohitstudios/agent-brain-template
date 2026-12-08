# projects
One fact per line: `- [YYYY-MM-DD] [projects] fact — source: <actor/context>`. Active files stay current-state only. When a fact changes, move the old line and the reason to `archive/superseded/projects.md`, leave the clean fact here with `(replaces YYYY-MM-DD)`, and log the rationale in `decisions.md`. Never delete. Tag unsure items `[confirm]`. If this file exceeds 20 KB, split it to `facts/projects/INDEX.md` plus per-entity files.

- [2026-10-15] [projects] `agent-brain-template` is the shared portable memory repository read by all assistants at cold start — source: Alex Example, project kickoff
- [2026-10-28] [projects] Weekly audio recap workflow summarizes shipped PRs and open blockers for Monday morning review — source: Podcaster, schedule setup
- [2026-11-05] [projects] Eval suite (`evals/brain-eval.md`) gates any proposed changes to `core/voice.md` or `core/rules.md` — source: Researcher, eval rollout
