---
name: Professional Workflow
description: Run a change from plan to approved pull request with review, security, and verification gates
---

# Professional Workflow

Use this workflow for any change to tracked files. Read `AGENTS.md` first. The
goal is a small, reversible change that a human can approve with confidence.

## 0. Classify the request

- **Question / read-only investigation**: answer directly. No branch, no PR.
- **Product change**: run the full workflow below.
- **Hotfix**: same workflow, but say why the change cannot wait for the normal
  cycle.

If the request is ambiguous, ask one focused question before changing files.

## Privacy invariant

Before 24 December, the code-to-name mapping must never be committed. A revert
commit does not remove it from git history, and this repository is public. If
you find a populated `docs/datos/nombres.json` in history, stop, report the
commit SHAs, and do not print or quote the names. Treat that as a disclosure
that needs a human decision.

## 1. Branch

Check the working tree, start from an up-to-date `main`, and create a branch:

```powershell
git status --short
git switch main
git pull --ff-only
git switch -c feat/short-description   # or fix/, docs/, test/, refactor/, chore/
```

Never commit directly to `main`. Never push a branch to `main`.

## 2. Plan

For anything larger than a one-file change, launch the `planner` subagent and
review its output. The plan must state:

- goal and acceptance criteria;
- files to change and why;
- risks, especially privacy and compatibility with already-printed QR codes;
- verification commands;
- open questions.

Keep the smallest diff that satisfies the goal. Do not mix refactors,
formatting, or dependency upgrades into a feature change.

## 3. Implement

- Follow the existing Spanish identifiers, docstrings, and user-facing text.
- Keep generated output (`docs/`, `output/`) produced by the code, not by hand.
- Add a dependency only with a stated reason, human approval, and a lockfile
  update.
- Do not edit `people.json`, `output/`, or `docs/datos/nombres.json` as part of
  a code change.
- If a check fails, fix the cause. Do not weaken or delete the check.

## 4. Review gates

Launch `reviewer` on the staged diff. Launch `security-reviewer` as well when the
change touches any of:

- names, codes, secrets, the reveal process, or error messages that could expose
  personal data;
- `.github/workflows/`, repository permissions, or deployment;
- dependencies, build tooling, or public artifacts.

Fix every **blocking** finding and re-review. Report **should fix** findings to
the human with a recommendation; do not silently expand scope.

## 5. Verify

Run the standard gate:

```powershell
uv sync --frozen
uv run python -m compileall -q src
uv run qr-navidad --help
```

Then launch `tester` for behavior-level verification. There is no test runner
yet. Adding `pytest` is a dependency change that needs human approval; do not
commit tests that cannot run.

If the change affects QR generation, the site, or the PDF, a human must run
`uv run qr-navidad generar` with the real base URL and commit the regenerated
`docs/` before merge. Agents must not run it.

Do **not** run `generar`, `simular`, `publicar`, or the `Revelar regalos`
workflow as a verification step. They write personal data or change what users
see.

## 6. Commit

Use Conventional Commits:

```text
feat: add ...
fix: prevent ...
docs: document ...
test: cover ...
refactor: simplify ...
chore: configure ...
```

One logical change per commit. The subject is imperative and under 72
characters. Add a body only when the reason is not obvious.

Before committing, confirm the staged file list:

```powershell
git status --short
git diff --cached --stat
git diff --cached
```

The diff must not contain real names, `people.json`, `output/`, a populated
`docs/datos/nombres.json`, secrets, or token values. If you are unsure, check
counts or field names, never contents.

## 7. Pull request

Push the branch and open a PR with a body built from the repository template:

```powershell
git push -u origin HEAD
gh pr create --base main --body-file <pr-body.md>
```

Copy `.github/pull_request_template.md`, fill in summary, motivation,
verification commands and results, risk/rollback, and the approval checklist.
Do not use `--fill`: it bypasses the template. Wait for CI, including the
privacy guard, to pass.

## 8. Approval gate

Report the PR URL and stop. Do not merge, enable auto-merge, publish, or start the
next phase until a human explicitly approves.

When asked to check status:

```powershell
gh pr view --json state,reviewDecision,statusCheckRollup
```

If there are review comments, address them in new commits; do not force-push
unless the human asks for it. After approval, the human merges unless they
explicitly ask you to merge. If they do, use the strategy they chose, then
update `main` and delete the branch.

## 9. After merge

- Confirm the deploy workflow succeeded when the site changed.
- If the reveal happened, verify the **number** of names, not their contents.
- Summarize what shipped and any follow-up work in a new issue or phase.
