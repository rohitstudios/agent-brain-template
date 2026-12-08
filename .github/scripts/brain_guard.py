#!/usr/bin/env python3
"""brain-guard: model-free checks for agent-brain-template. Stdlib only.

Modes:
  proposed  candidate branch vs --base (default origin/main): tree scan + diff checks
  main      whole-tree scan only (merge sanity check)
Matched values are never printed: reports show path:line and a rule id only.
Exit 1 when any FAIL is found. Warnings and owner-review notes do not fail.
"""
import argparse
import base64
from collections import Counter
import os
from pathlib import Path
import re
import subprocess
import sys

LABELS = set("voice rules roster work tech food projects people decisions".split())
MAX_FILE, SPLIT_FILE, MAX_REPO, CORE_TOKENS = 32 * 1024, 20 * 1024, 1024 * 1024, 2500

ALLOWED = [re.compile(p) for p in (
    r"^(AGENTS|CLAUDE|GEMINI|INDEX|TEAM|README|CONTRIBUTING|decisions|inbox)\.md$",
    r"^LICENSE$",
    r"^core/[A-Za-z0-9._-]+\.md$",
    r"^facts/[a-z]+\.md$",
    r"^facts/[a-z]+/[A-Za-z0-9._-]+\.md$",
    r"^log/\.gitkeep$",
    r"^log/\d{4}-\d{2}-\d{2}(-[A-Za-z0-9._-]+)?\.md$",
    r"^log/handoffs/(\.gitkeep|[A-Za-z0-9._-]+\.md)$",
    r"^archive/(superseded|legacy)/[A-Za-z0-9._/-]+\.md$",
    r"^archive/legacy/README\.md$",
    r"^evals/[A-Za-z0-9._-]+\.md$",
    r"^playbooks/[A-Za-z0-9._-]+\.md$",
    r"^skills/README\.md$",
    r"^skills/[a-z0-9-]+/SKILL\.md$",
    r"^skills/[a-z0-9-]+/[A-Za-z0-9._-]+\.(md|json|txt)$",
    r"^ops/[A-Za-z0-9._-]+\.md$",
    r"^proposed/\.gitkeep$",
    r"^CODEOWNERS$",
    r"^\.gitignore$",
    r"^reviews/\d{4}-\d{2}-\d{2}-[a-z0-9-]+\.md$",
)]
OWNER_ONLY = re.compile(r"^(\.github/|CODEOWNERS$|\.gitignore$|\.gitattributes$|LICENSE$)")
OWNER_REVIEW = re.compile(r"^(AGENTS\.md|CLAUDE\.md|GEMINI\.md|core/|ops/|TEAM\.md$|INDEX\.md$)")

SECRETS = {
    "private-key": r"-----BEGIN [A-Z ]*" + r"PRIVATE KEY-----",
    "aws-key": r"\bAKIA" + r"[0-9A-Z]{16}\b",
    "github-token": r"\b(gh[pousr]_[A-Za-z0-9]{30,}|github_" + r"pat_[A-Za-z0-9_]{20,})\b",
    "api-key": r"\b(sk-[A-Za-z0-9_-]{20,}|xai-[A-Za-z0-9]{20,}|AIza[0-9A-Za-z_-]{35}|xox[abprs]-[A-Za-z0-9-]{10,}|[sr]k_live_[A-Za-z0-9]{10,})\b",
    "jwt": r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}",
    "bearer": r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]{20,}",
    "url-credentials": r"://[^/\s:@]+:[^/\s@]+@",
    "url-token-param": r"(?i)[?&](token|access_token|key|api_key|secret|auth|code)=[A-Za-z0-9._~%-]{12,}",
    "secret-assignment": r"(?i)\b(password|passwd|secret|api[_-]?key|access[_-]?token|auth[_-]?token)\b\s*[:=]\s*[\"']?[^\s\"'`<>]{8,}",
}
PII = {
    "ssn": r"(?<!\d)\d{3}-\d{2}-\d{4}(?!\d)",
    "phone": r"(?<![\d.])(\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?![\d-])|\+\d{10,14}(?!\d)",
    "long-digit-run": r"(?<![\d.$,-])\d{9,}(?![\d.])",
    "card-like": r"\b\d{4}[ -]\d{4}[ -]\d{4}[ -]\d{1,4}\b",
    "account-number": r"(?i)\b(acct|account|policy|routing|member|claim|confirmation|license|licence)\b[^\n]{0,24}?(#|no\.?|number|id)?\s*[:#]?\s*\d{6,}",
    "street-address": r"\b\d{1,6}\s+(?:[A-Z][a-zA-Z.']+\s+){1,4}(?:St|Street|Ave|Avenue|Rd|Road|Dr|Drive|Ln|Lane|Ct|Court|Blvd|Boulevard|Way|Pl|Place|Ter|Terrace|Cir|Circle|Pkwy|Parkway|Hwy|Highway|Trl|Trail)\b",
    "po-box": r"(?i)\bP\.?\s?O\.?\s+Box\s+\d+",
    "access-code": r"(?i)\b(lock|door|gate|garage|alarm|wi-?fi)[ -]?(code|pin|password)\b\s*(is|:|=)?\s*\S*\d{3,}",
}
WARN = {
    "email-address": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    "long-token-like": r"(?<![/\w.-])[A-Za-z0-9+/_-]{40,}(?![/\w.-])",
}
C = lambda d: {k: re.compile(v) for k, v in d.items()}
SECRETS, PII, WARN = C(SECRETS), C(PII), C(WARN)
FACT = re.compile(r"^- \[(\d{4}-\d{2}-\d{2})\] \[([a-z]+)\] .+ — source: .+$")
BRANCH = re.compile(r"^proposed/\d{4}-\d{2}-\d{2}-[a-z0-9]+-[a-z0-9._-]+$")
SKILL_FILE = re.compile(r"^skills/([a-z0-9-]+)/SKILL\.md$")
SKILL_BLOCK = {">-", ">", "|", "|-"}


def sh(args, cwd):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def tracked_files(repo):
    r = sh(["git", "ls-files", "-z"], repo)
    files = [f for f in r.stdout.split("\0") if f] if r.returncode == 0 and r.stdout else []
    if not files:
        for root, ds, fs in os.walk(repo):
            ds[:] = [d for d in ds if d != ".git"]
            files += [Path(root, f).relative_to(repo).as_posix() for f in fs]
    return sorted(files)


class Report:
    def __init__(self):
        self.fails, self.warns, self.notes = [], [], []

    def fail(self, p, line, rule):
        self.fails.append((p, line, rule))

    def warn(self, p, line, rule):
        self.warns.append((p, line, rule))

    def note(self, p, why):
        self.notes.append((p, why))


def scan_text(rep, rel, text):
    for i, line in enumerate(text.splitlines(), 1):
        for name, rx in SECRETS.items():
            if rx.search(line):
                rep.fail(rel, i, "secret:" + name)
        for name, rx in PII.items():
            if rx.search(line):
                rep.fail(rel, i, "pii:" + name)
        for name, rx in WARN.items():
            if rx.search(line):
                rep.warn(rel, i, "check:" + name)


def check_skill(rep, rel, text):
    m = SKILL_FILE.match(rel)
    if not m:
        return
    folder = m.group(1)
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        rep.fail(rel, 1, "skill-frontmatter")
        return
    try:
        end = lines.index("---", 1)
    except ValueError:
        rep.fail(rel, 1, "skill-frontmatter")
        return
    fields, i = [], 1
    while i < end:
        line, lineno = lines[i], i + 1
        if not line or line[0].isspace() or ":" not in line:
            rep.fail(rel, lineno, "skill-frontmatter")
            return
        key, val = line.split(":", 1)
        key, val = key.strip(), val.strip()
        if val in SKILL_BLOCK:
            i += 1
            saw_text = False
            while i < end and lines[i][:1].isspace():
                if lines[i].strip():
                    saw_text = True
                i += 1
            if not saw_text:
                rep.fail(rel, lineno, "skill-frontmatter")
                return
            fields.append((key, val))
            continue
        if not val:
            rep.fail(rel, lineno, "skill-frontmatter")
            return
        fields.append((key, val))
        i += 1
    if [k for k, _ in fields] != ["name", "description"]:
        rep.fail(rel, 1, "skill-frontmatter")
        return
    if fields[0][1] != folder:
        rep.fail(rel, 2, "skill-name-mismatch")


def check_tree(rep, repo, files):
    total, boot_chars = 0, 0
    for rel in files:
        p = repo / rel
        if p.is_symlink():
            rep.fail(rel, 0, "symlink-not-allowed")
            continue
        if not p.is_file():
            continue
        data = p.read_bytes()
        total += len(data)
        if rel.startswith(".github/"):
            continue  # scanner source itself; protected by the owner-only path rule
        if not any(r.match(rel) for r in ALLOWED):
            rep.fail(rel, 0, "path-not-allowed")
        if b"\0" in data:
            rep.fail(rel, 0, "binary-file")
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            rep.fail(rel, 0, "not-utf8")
            continue
        if len(data) > MAX_FILE:
            rep.fail(rel, 0, f"file-over-32KB({len(data)//1024}KB)")
        elif len(data) > SPLIT_FILE:
            rep.warn(rel, 0, "file-over-20KB: split per INDEX.md rule")
        if rel == "AGENTS.md" or rel.startswith("core/"):
            boot_chars += len(text)
        if rel in ("CLAUDE.md", "GEMINI.md") and text.strip() != "@AGENTS.md":
            rep.fail(rel, 1, "must-be-exactly-@AGENTS.md")
        scan_text(rep, rel, text)
        check_skill(rep, rel, text)
        m = re.match(r"^facts/([a-z]+)(?:\.md|/)", rel)
        if m:
            label = m.group(1)
            if label not in LABELS or label == "decisions":
                rep.fail(rel, 0, "unknown-fact-label")
            for i, line in enumerate(text.splitlines(), 1):
                if "~~" in line:
                    rep.fail(rel, i, "struck-through-line-in-facts")
                if line.startswith("- ["):
                    fm = FACT.match(line)
                    if not fm:
                        rep.fail(rel, i, "fact-line-format")
                    elif fm.group(2) != label:
                        rep.fail(rel, i, "fact-label-mismatch")
        if rel == "inbox.md":
            for i, line in enumerate(text.splitlines(), 1):
                fm = FACT.match(line)
                if line.startswith("- [20") and (not fm or fm.group(2) not in LABELS):
                    rep.fail(rel, i, "inbox-line-format")
    if total > MAX_REPO:
        rep.warn("(repo)", 0, f"repo-size-over-1MB({total//1024}KB)")
    if boot_chars // 4 > CORE_TOKENS:
        rep.warn("core/", 0, f"boot-over-{CORE_TOKENS}-tokens(~{boot_chars//4})")
    gen = repo / ".github/scripts/gen_team.py"
    if gen.exists() and (repo / "core/roster.md").exists():
        if sh([sys.executable, str(gen), "--repo", str(repo), "--check"], repo).returncode != 0:
            rep.warn("TEAM.md", 0, "roster-drift: TEAM.md differs from core/roster.md")


def check_archive_diff(rep, diff_text):
    """Verify removed lines in facts/, archive/, and decisions.md are moved or archived."""
    cur = None
    removed = []
    added_arch = []
    added_by_file = {}
    for line in diff_text.splitlines():
        if line.startswith("+++ "):
            cur = line[6:] if line.startswith("+++ b/") else None
        elif line.startswith("--- "):
            continue
        elif line.startswith("-") and cur:
            removed.append((cur, line[1:]))
        elif line.startswith("+") and cur:
            stripped = line[1:].strip()
            added_by_file.setdefault(cur, Counter())[stripped] += 1
            if cur.startswith("archive/superseded/"):
                added_arch.append((cur, stripped))
    for pth, text in removed:
        stripped = text.strip()
        if not stripped:
            continue
        if pth.startswith("facts/") and not text.startswith("- ["):
            continue
        # Treat a line re-added verbatim elsewhere in the same file as a move, not a removal.
        same_file_adds = added_by_file.get(pth)
        if same_file_adds and same_file_adds[stripped] > 0:
            same_file_adds[stripped] -= 1
            continue
        head = stripped[:60]
        archived = any(head in a for _, a in added_arch)
        if pth.startswith("facts/") and archived:
            continue
        if pth == "decisions.md" and any(
            ap == "archive/superseded/decisions.md" and head in a for ap, a in added_arch
        ):
            continue
        rep.fail(pth, 0, "line-removed-without-archive-copy")


def check_diff(rep, repo, base):
    r = sh(["git", "diff", "--name-status", "-M", f"{base}...HEAD"], repo)
    if r.returncode != 0:
        rep.warn("(diff)", 0, "base-ref-missing: diff checks skipped")
        return
    for line in r.stdout.splitlines():
        parts = line.split("\t")
        st = parts[0][0]
        paths = parts[1:]
        for pth in paths:
            if OWNER_ONLY.match(pth):
                rep.fail(pth, 0, "owner-only-path: needs owner review, edit directly")
            elif OWNER_REVIEW.match(pth):
                rep.note(pth, "owner-review: core/loader/roster change")
        if st == "D":
            for pth in paths:
                if pth.startswith(("facts/", "archive/")) or pth == "decisions.md":
                    rep.fail(pth, 0, "never-delete-file")
        if st == "R":
            rep.warn(paths[-1], 0, "file-renamed: confirm intent")
    d = sh(["git", "diff", "-U0", f"{base}...HEAD", "--", "facts", "archive", "decisions.md"], repo).stdout
    check_archive_diff(rep, d)


def render(rep, mode, branch):
    ok = not rep.fails
    out = [f"## brain-guard: {'PASS' if ok else 'FAIL'} ({mode}{', ' + branch if branch else ''})", ""]
    out.append("Matched values are redacted. Rules only; open the file at the line to see it.\n")

    def block(title, rows, fmt):
        if rows:
            out.append(f"**{title} ({len(rows)})**")
            out.extend(fmt(r) for r in rows[:60])
            if len(rows) > 60:
                out.append(f"- ... and {len(rows)-60} more")
            out.append("")

    loc = lambda r: f"- `{r[0]}{':' + str(r[1]) if r[1] else ''}`: {r[2]}"
    block("Failures (block the PR)", rep.fails, loc)
    block("Warnings", rep.warns, loc)
    block("Needs owner review", rep.notes, lambda r: f"- `{r[0]}`: {r[1]}")
    if ok and not (rep.warns or rep.notes):
        out.append("No findings.")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default=".")
    ap.add_argument("--mode", choices=["proposed", "main"], default="main")
    ap.add_argument("--base", default="origin/main")
    ap.add_argument("--branch", default="")
    ap.add_argument("--report-file", default="")
    a = ap.parse_args()
    repo = Path(a.repo).resolve()
    rep = Report()
    check_tree(rep, repo, tracked_files(repo))
    if a.mode == "proposed":
        if a.branch and not BRANCH.match(a.branch):
            rep.warn("(branch)", 0, "branch-name: expected proposed/YYYY-MM-DD-<actor>-<topic>")
        check_diff(rep, repo, a.base)
    text = render(rep, a.mode, a.branch)
    sys.stdout.write(text)
    if a.report_file:
        Path(a.report_file).write_text(text, encoding="utf-8")
    out = os.environ.get("GITHUB_OUTPUT")
    if out:
        with open(out, "a", encoding="utf-8") as f:
            f.write(f"result={'fail' if rep.fails else 'pass'}\n")
            f.write("report_b64=" + base64.b64encode(text.encode()).decode() + "\n")
    summ = os.environ.get("GITHUB_STEP_SUMMARY")
    if summ:
        with open(summ, "a", encoding="utf-8") as f:
            f.write(text)
    return 1 if rep.fails else 0


if __name__ == "__main__":
    sys.exit(main())
