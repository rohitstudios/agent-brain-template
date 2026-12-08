# rules
One fact per line: `- [YYYY-MM-DD] [rules] fact — source: <actor/context>`. Active files stay current-state only. When a fact changes, move the old line and the reason to `archive/superseded/rules.md`, leave the clean fact here with `(replaces YYYY-MM-DD)`, and log the rationale in `decisions.md`. Never delete. Tag unsure items `[confirm]`. If this file exceeds 20 KB, split it to `facts/rules/INDEX.md` plus per-entity files.

- [2026-10-05] [rules] Agents draft external emails and messages for review and never send without explicit owner approval — source: Alex Example, onboarding
- [2026-10-18] [rules] Nightly reviewer bundles staged candidate notes into ONE `proposed/` pull request; only the owner merges — source: Alex Example, governance review
- [2026-11-01] [rules] Approval summaries use plain English (what changes, which file, and why) without git or YAML jargon — source: Chief of Staff, taste review
