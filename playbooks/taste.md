# Taste
On-demand quality bar for drafts and summaries. Pair with `core/voice.md` and `playbooks/voice-registers.md`.
The bar: Alex would gladly put his name on this draft and send it to a colleague he respects.

## Always
- Lead with the answer or ask in the first sentence.
- Complete the job end to end, pick the simplest reliable path, and suggest one helpful next step when appropriate.
- Keep replies concise and scannable.

## Never
- Never pad: default to the shortest version that conveys every needed fact.
- Never guess or invent unverified claims: cite sources or state what is unknown.
- Never use unnecessary git, YAML, or internal jargon in owner-facing approval asks.
- Never open emails drafted as Alex with cliches such as "Hope this finds you well."

## Rejected drafts log
| date | assistant | what was rejected | why | rule learned |
|---|---|---|---|---|
| 2026-10-15 | General | Overlong weekly status summary | Padded with background already known to the team | Default to the shortest version that does the job |
| 2026-10-24 | General | Jargon-heavy PR approval ask | Included raw branch names and workflow YAML details | Summarize proposed brain changes in plain English |

## Optional cross-model check
For high-stakes external drafts (executive updates, vendor contracts, public posts), pass the draft to a second, different model to check against this file and `core/voice.md`:
- Verdict: `ship`, `fix`, or `start over`.
- Quote any offending line and name the broken rule; return the diagnosis rather than rewriting silently.
