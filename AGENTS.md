# AGENTS.md

Instructions for AI agents working in this repository. Read this file before
changing anything.

## What this project is

Each Christmas gift carries an anonymous QR code. The code resolves to a web
page that hides the recipient's name until **24 December**, then reveals exactly
one name. The published site must not contain the code-to-name mapping before
the reveal date.

The user-facing documentation is in Spanish. Keep it that way.

## Stack and commands

- Python 3.12, managed by `uv`.
- Runtime dependencies: `numpy`, `pillow`, `qrcode` (see `pyproject.toml`).
- No test suite yet. Add tests under `tests/` when a change needs behavioral
  coverage.

```powershell
uv sync
uv run qr-navidad demo
uv run qr-navidad generar --base-url http://localhost:8000
uv run qr-navidad servir
uv run qr-navidad simular [--ocultar]
uv run qr-navidad publicar
```

Standard verification gate:

```powershell
uv sync --frozen
uv run python -m compileall -q src
uv run qr-navidad --help
```

There is no test runner yet. Adding `pytest` is a dependency change that needs a
stated reason and human approval. Do not commit tests that cannot run.

## Layout

| Path | Purpose |
| --- | --- |
| `src/qr_secret_santa_presents/cli.py` | Command-line entry point and publishing flow |
| `src/qr_secret_santa_presents/datos.py` | Load people, assign stable codes, build the secret |
| `src/qr_secret_santa_presents/formas.py` | Christmas motif definitions |
| `src/qr_secret_santa_presents/qr_generator.py` | QR rendering and shape demo |
| `src/qr_secret_santa_presents/imprimir.py` | A4 label sheet PDF |
| `src/qr_secret_santa_presents/sitio.py` | Static site generator |
| `docs/` | Generated GitHub Pages site (tracked, deployed on `main`) |
| `.github/workflows/paginas.yml` | Deploy `docs/` to Pages |
| `.github/workflows/revelar.yml` | Scheduled reveal on 24 December |
| `.github/workflows/ci.yml` | PR verification and pre-reveal privacy guard |
| `.github/scripts/verificar_privacidad.py` | Shared pre-reveal privacy guard used by CI and Pages deploy |
| `.github/pull_request_template.md` | PR summary, verification, and approval checklist |
| `opencode.jsonc` | OpenCode project config, default agent, and permission rules |
| `.opencode/agents/` | Delivery orchestrator and review subagents |
| `.opencode/skills/professional-workflow/` | Branch, review, verify, PR, and approval workflow |

## Data and privacy invariants

Data path:

`people.json` -> `output/_personas.json` -> GitHub secret `PERSONAS` ->
`revelar.yml` -> `docs/datos/nombres.json` -> public site.

- `people.json`, `output/`, and `output/_personas.json` are private and
  gitignored. Never commit them.
- `people.json` maps names to codes locally. Agents must ask before reading or
  editing it, and must never print real names, quote its contents, or include it
  in a summary, PR body, issue, commit, or test fixture.
- Codes are 5 characters from `23456789ABCDEFGHJKLMNPQRSTUVWXYZ` (no `0/O`,
  `1/I/L`). Once printed, a code must never change or be reassigned.
- `docs/datos/nombres.json` stays `{"nombres": {}}` until the real reveal.
  Never commit a populated version before 24 December. A later revert does not
  remove it from git history, and this repository is public. If you discover
  names in history, stop and report the commit SHAs only; never quote the
  contents or paste them into a PR, issue, or report.
- `docs/` is generated. Change `sitio.py` and regenerate; see *Generated site
  changes*. Never hand-edit the generated HTML.
- The QR matrix is never altered; only the colors change. Preserve the 4-module
  quiet zone and the contrast assumptions described in the README.

## Workflow

Follow `.opencode/skills/professional-workflow/SKILL.md`.

1. Never work on `main`. Create `feat/`, `fix/`, `docs/`, `test/`, `refactor/`,
   or `chore/` branches.
2. Plan multi-file changes with the `planner` subagent.
3. Implement the smallest correct diff.
4. Review with `reviewer`; add `security-reviewer` for secrets, personal data,
   workflows, dependencies, or public output.
5. Verify with `tester` and the standard gate.
6. Commit with Conventional Commits, one logical change per commit.
7. Open a PR, wait for CI, and **stop for explicit human approval**. The human
   merges unless they explicitly ask you to merge; never enable auto-merge.

## Agents

| Agent | When to use it |
| --- | --- |
| `orchestrator` | Default delivery lead for implementation work |
| `planner` | Investigate and produce a plan without edits |
| `reviewer` | Code review of the diff |
| `tester` | Run verification and add tests only under `tests/` |
| `security-reviewer` | Privacy, secrets, and GitHub Actions audit |

## Conventions

- Keep user-facing text, CLI help, docstrings, and README changes in Spanish.
- Use `path:line` references in reviews and reports.
- Do not add a dependency, formatter, linter, or framework without a stated
  reason and human approval.
- Do not reformat unrelated code.
- Prefer `uv run ...` over activating the virtualenv.
- PowerShell is the documented shell for Windows; workflows run on Ubuntu.

## Generated site changes

`docs/` is committed and deployed as-is; `.github/workflows/paginas.yml` does not
regenerate it. If a change touches `sitio.py`, a human must run
`uv run qr-navidad generar` with the real base URL and commit the regenerated
`docs/` before merge. Agents must not run `generar` and must not hand-edit the
generated HTML.

## Prohibited without explicit approval

- `uv run qr-navidad publicar`, `generar`, or `simular` (writes personal data or
  changes what users see).
- Starting `Revelar regalos` manually, including through `gh workflow run`.
- Setting repository secrets with `gh secret set`.
- Force-pushing, rewriting history, running `git reset --hard`, or deleting
  branches with unmerged work.
- Reading or quoting `people.json`, `output/_personas.json`, a populated
  `docs/datos/nombres.json`, or the `PERSONAS` secret.
- Testing the real reveal on GitHub before 24 December. A revert commit does not
  undo the public history.
