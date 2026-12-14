## Summary

<!-- What changed, in two or three sentences. -->

## Why

<!-- The problem, the user impact, and the acceptance criteria. -->

## Changes

<!-- Bullet the important files and behavior changes. -->

## Verification

- [ ] `uv sync --frozen`
- [ ] `uv run python -m compileall -q src`
- [ ] `uv run qr-navidad --help`
- [ ] `uv run pytest` (only when a locked test suite exists)
- [ ] Manual check described below

<!-- Paste output only after redacting names, codes, and tokens. -->

### Manual check

<!-- What you ran, what you saw, and why that is enough. -->

## Privacy check

- [ ] No `people.json`, `output/`, or populated `docs/datos/nombres.json`
- [ ] No real names, codes, secrets, or tokens in the diff, logs, screenshots, or this PR
- [ ] `docs/datos/nombres.json` is still empty unless this PR is the scheduled reveal
- [ ] No populated `docs/datos/nombres.json` was introduced in any commit (history counts)

## Generated site

- [ ] This PR does not change `sitio.py`
- [ ] If it does, a human regenerated `docs/` with `uv run qr-navidad generar` and committed it

## Risk and rollback

<!-- What can break, who is affected, and how to revert safely. -->

## Approval

- [ ] CI is green, including the privacy guard
- [ ] Reviewer findings resolved
- [ ] Security review completed when the change touches secrets, personal data, workflows, or dependencies
- [ ] Maintainer approval before merge

> Do not merge until a maintainer explicitly approves. Do not publish the site,
> set secrets, or run the reveal workflow as part of this PR.
