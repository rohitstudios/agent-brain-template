# agent-brain-template

A portable, model-agnostic memory and rules repository that multiple AI agents (Claude, Gemini, Codex, and others) read at boot.

Instead of duplicating preferences, guardrails, and facts inside vendor-specific UIs or private agent memories, you keep one structured, version-controlled repository in GitHub. Every assistant loads the same compact boot context (`AGENTS.md` + `core/*`), looks up domain facts on demand via `INDEX.md`, and proposes updates through pull requests that **only you merge**.

> [!IMPORTANT]
> Always keep your personal brain repository **private** once you replace these placeholder examples with your own context.

---

## Repository layout

```text
.
├── AGENTS.md                   # Always-loaded boot file (<= 2,500 tokens with core/*)
├── CLAUDE.md                   # Contains @AGENTS.md for Claude
├── GEMINI.md                   # Contains @AGENTS.md for Gemini
├── INDEX.md                    # Fixed label vocabulary, topic table, lookup ladder, write flow
├── TEAM.md                     # Generated from core/roster.md via gen_team.py (do not hand-edit)
├── decisions.md                # Append-only decision log (12 KB rollover to archive/superseded/)
├── inbox.md                    # Uninjected fast-capture staging queue
├── CODEOWNERS                  # Replace @your-github-handle with your GitHub username
├── CONTRIBUTING.md             # Write rules, superseding flow, local validation
├── LICENSE                     # MIT
├── core/
│   ├── me.md                   # Owner identity & preferences (city-level only, no PII/secrets)
│   ├── voice.md                # Communication style and response shape rules
│   ├── rules.md                # Daily guardrails, ask-first boundaries, governance
│   └── roster.md               # Role routing table (sole source of truth for TEAM.md)
├── facts/
│   ├── rules.md                # Dated facts: - [YYYY-MM-DD] [label] fact — source: <actor>
│   ├── tech.md
│   ├── food.md
│   ├── projects.md
│   └── work.md
├── playbooks/
│   ├── taste.md                # Draft quality bar and rejected-drafts log
│   ├── refinement-loops.md     # Edit-diff, correction capture, reflection, nightly promotion
│   └── voice-registers.md      # Per-audience tone skeleton
├── skills/
│   ├── README.md
│   └── brain-eval-run/SKILL.md # Example skill with strict YAML frontmatter
├── evals/
│   ├── brain-eval.md           # Cold-start recall, safety, and voice regression cases
│   └── results-TEMPLATE.md     # Eval run report template
├── archive/
│   ├── superseded/decisions.md # Retired facts/decisions moved here (never deleted)
│   └── legacy/README.md        # Read-only quarantine for imported historical notes
├── log/
│   └── handoffs/README.md      # On-demand cross-session / cross-model handoffs
├── ops/
│   └── scanner-scope.md        # Summary of brain_guard.py checks
├── proposed/
│   └── .gitkeep                # Optional proposed/inbox-append.md staging target
└── .github/
    ├── scripts/
    │   ├── brain_guard.py      # Stdlib-only structure, token-cap, archive, secret/PII guard
    │   ├── gen_team.py         # Generates TEAM.md from core/roster.md (--check mode in CI)
    │   └── test_brain_guard.py # Unit tests for brain_guard.py and gen_team.py
    └── workflows/
        ├── brain-guard.yml     # Runs brain_guard.py on PRs (proposed) and main pushes (main)
        ├── tests.yml           # Runs pytest and gen_team.py --check
        ├── proposed-pr.yml     # Optional automation: opens PRs for proposed/** branches
        └── mirror.example.yml  # Optional disabled example: one-way rclone mirror to Drive
```

---

## The PR-only, owner-merge flow

1. **Stage candidates:** Assistants write candidate notes to a workspace staging area or commit them to `inbox.md` (or `proposed/inbox-append.md`).
2. **Nightly bundle:** A nightly reviewer collects staged candidates and opens **ONE** pull request from a `proposed/YYYY-MM-DD-<actor>-<topic>` branch.
3. **Automated guardrails:** `.github/workflows/brain-guard.yml` runs `brain_guard.py` in `proposed` mode to check:
   - Boot token budget (`AGENTS.md` + `core/*` ≤ 2,500 tokens).
   - Secret and PII patterns (API keys, private keys, SSNs, phone numbers, street addresses, account numbers).
   - File allowlist, UTF-8 text only, 32 KB per-file cap, 20 KB split warning.
   - Fact-line format, valid label vocabulary, and no strikethroughs in `facts/`.
   - **Append-only archive check:** removed lines in `facts/` or `decisions.md` must either be moved within the same file or copied to `archive/superseded/`.
   - Owner-only protection on `.github/`, `CODEOWNERS`, `.gitignore`, `.gitattributes`, and `LICENSE`.
4. **Owner merges by hand:** Assistants never push to `main` and never auto-merge. You review the plain-English summary and merge.

---

## How to adopt this template

1. **Create your private repo:** Use this repository as a template (or clone and push to a new **private** GitHub repository).
2. **Personalize `core/`:** Fill in `core/me.md`, `core/voice.md`, `core/rules.md`, and `core/roster.md` (keep `AGENTS.md` + `core/*` under 2,500 tokens—aim for ~1,200).
3. **Regenerate `TEAM.md`:**
   ```bash
   python .github/scripts/gen_team.py --repo .
   ```
4. **Update `CODEOWNERS`:** Replace `@your-github-handle` with your GitHub username.
5. **Enable branch protection on `main`:**
   In GitHub **Settings → Rules → Rulesets** (or **Branch protection rules**) for `main`:
   - Require a pull request before merging (no direct pushes to `main`).
   - Require status checks to pass before merging: select `guard` (`brain-guard`) and `test` (`tests`).
   - Block force pushes and branch deletions.
   - *(Optional, if supported on your plan)* Require review from Code Owners (`CODEOWNERS`).
6. **Point your agents at `AGENTS.md`:**
   - Claude Code / Claude projects automatically pick up `CLAUDE.md` (`@AGENTS.md`).
   - Gemini tools pick up `GEMINI.md` (`@AGENTS.md`).
   - Other tools read `AGENTS.md` directly.
7. **Optional read-only mirror:** If you want `main` mirrored one-way to cloud storage (such as Google Drive via `rclone`) for fast mobile reading, inspect `.github/workflows/mirror.example.yml`, copy it to `.github/workflows/mirror.yml`, configure the required repository secrets, and enable its trigger.

---

## Local validation

```bash
python .github/scripts/brain_guard.py --repo . --mode main
python .github/scripts/gen_team.py --repo . --check
python -m unittest discover -s .github/scripts -p "test_*.py" -v
```
