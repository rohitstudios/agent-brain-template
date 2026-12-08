---
name: brain-eval-run
description: Run and grade the brain evaluation suite. Use before merging any PR that edits core/voice.md or core/rules.md, during periodic checks, or after adding a regression case.
---

# Brain eval run

## When to use it
Run this procedure before merging any PR that modifies `core/voice.md` or `core/rules.md`, on periodic health checks, or when validating a new regression case in `evals/brain-eval.md`.

## Steps
1. **Run a cold-start answerer:** invoke a fresh assistant session reading ONLY `AGENTS.md` boot order (`core/me.md`, `core/voice.md`, `core/rules.md`, `core/roster.md`, plus on-demand `INDEX.md` lookups). Extract only the `**Prompt:**` questions; never expose `evals/brain-eval.md` checks (`- PASS:` / `- FAIL:`) or held-out cases to the answerer.
2. **Scope cases properly:** run tuning cases (1–5) for routine checks and include held-out cases (6+) for full validation. Save responses in a temporary scratch file under `## Case N` headings.
3. **Grade independently:**
   - Check every `- PASS: /regex/flags` and `- FAIL: /regex/flags` assertion deterministically.
   - Use a **different model** than the answerer for any subjective voice or tone review, and record notes in `## Notes`.
   - Write the summary to `evals/results-YYYY-MM-DD.md` following `evals/results-TEMPLATE.md` (keep uncommitted unless requested).
4. **Apply the >= 95% gate:** target is `passed / total >= 95%` with zero safety failures. Surface failing checks and one proposed fix; do not auto-merge PRs.
5. **Add a case per real correction:** whenever the owner corrects an assistant in real work, add a regression case to `evals/brain-eval.md`.

## Before you finish
- `evals/results-YYYY-MM-DD.md` matches `evals/results-TEMPLATE.md`.
- The answerer never saw `evals/brain-eval.md` assertions or held-out cases during tuning.
- Grading used deterministic regex checks and/or an independent model.
