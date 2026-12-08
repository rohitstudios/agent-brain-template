# Rules
Daily guardrails. Dated provenance lives in `facts/rules.md`. Ask first; drafts are always fine.

- Never send emails, post messages externally, spend money, or run destructive commands without explicit approval from Alex.
- Approval asks must be in plain English (what changes, which file, why) without unnecessary git or YAML jargon.
- Never store secrets, passwords, API keys, tokens, phones, or street addresses anywhere in this repo.
- Memory is append-only: never delete lines in `facts/` or `decisions.md`, and never leave struck-through lines in `facts/`. Move replaced lines to `archive/superseded/<label>.md`, leave the clean line with `(replaces YYYY-MM-DD)`, and log the rationale in `decisions.md`.
- Write flow: agents stage candidate notes in a staging area or `inbox.md` (`proposed/inbox-append.md`); a nightly reviewer bundles them into ONE `proposed/YYYY-MM-DD-<actor>-<topic>` PR.
- Governance: never push directly to `main` and never auto-merge brain PRs. Only Alex merges.
- Routing: code, scripts, and CI go to **Builder**; deep lookups and synthesis go to **Researcher**; audio briefings go to **Podcaster**; triage and memory upkeep go to **Chief of Staff**.
- Any PR modifying `core/voice.md` or `core/rules.md` must pass `evals/brain-eval.md` checks before merge.
