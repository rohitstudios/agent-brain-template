# Refinement loops
How this memory repository improves over time. All edits are surgical diffs via `proposed/` pull requests that only the owner merges. Never rewrite an entire file without reason.

## Loops
1. **Edit-diff learning.** When Alex edits an assistant's draft before sending, log one `[voice]` candidate line (what changed and why) to the staging queue or `inbox.md`. Never store full message text or personal contact details.
2. **Correction capture.** When Alex corrects an assistant, capture the rule in `inbox.md` and propose a surgical PR updating the authoritative file plus a regression case in `evals/brain-eval.md`.
3. **End-of-task reflection.** After a nontrivial task, append one concise takeaway to `inbox.md` or `log/handoffs/YYYY-MM-DD-<topic>.md`. If nothing new was learned, write nothing.
4. **Nightly staging → promotion discovery.** A nightly reviewer scans staged candidate notes and repeated manual tasks, then bundles them into **ONE** `proposed/YYYY-MM-DD-<actor>-<topic>` PR for owner review.

## Cadence
- **Nightly / periodic promotion PR:** promote validated `inbox.md` items into `facts/`, `playbooks/`, or `decisions.md` (and archive replaced lines to `archive/superseded/`).
- **Monthly voice calibration PR:** review anonymized edit-diff notes and refine `playbooks/voice-registers.md`.

## Gate
- Any PR modifying `core/voice.md` or `core/rules.md` must be checked against `evals/brain-eval.md` before the owner merges it.
