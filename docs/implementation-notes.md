# Implementation Notes

Purpose:

- Keep a running record of decisions, changes from plan, tradeoffs, blockers, and verification.
- Update this file during every implementation task.
- This follows the requested pattern: keep implementation notes while building, including decisions not in the spec and tradeoffs made.

## Required During Implementation

While implementing any spec or task, keep this file running and current.

Agents must record:

- decisions made that were not already in the spec.
- implementation details that changed from the plan.
- tradeoffs accepted to make progress.
- blockers and why they happened.
- failed commands as well as passing commands.
- verification results.
- anything the next agent or human should know before continuing.

Do not wait until the end of a sprint to reconstruct notes from memory. Update this file as work progresses.

## Protocol

Every task must append one entry.

Template:

```md
## YYYY-MM-DD - <task id> - <short title>

Agent:

- <main | subagent nickname/type>

Files touched:

- `<path>`

Decision:

- <what changed or what was decided>

Reason:

- <why>

Tradeoffs:

- <what was accepted or deferred>

Spec changes:

- <anything different from docs/plan.md>

Verification:

- `<command>` -> <pass/fail/not run>

Follow-up:

- <next task, blocker, or none>
```

## Log

## 2026-06-05 - PLAN-001 - Development docs created

Agent:

- main

Files touched:

- `docs/README.md`
- `docs/plan.md`
- `docs/agent-harness.md`
- `docs/implementation-notes.md`
- `docs/sprints/*.md`
- `docs/tasks/*.md`

Decision:

- Build this as a file-first CLI workflow: LinkedIn URL in, `CV_<company>_<role>` files out.
- Do not make a full app, Kanban board, or dashboard.

Reason:

- User asked for an input place/file flow, not an app.
- Fastest useful product is a CLI plus optional static HTML input template.

Tradeoffs:

- Local files first instead of database.
- Manual LinkedIn login/profile instead of storing credentials.
- Manual JD fallback if LinkedIn blocks extraction.

Spec changes:

- `resume-ai` is reference for prompts/export only, not app structure.
- `AIHawk` is reference for URL extraction flow only, not applying automation.

Verification:

- Docs created. No code tests yet.

Follow-up:

- Start Sprint 1 with schemas, loaders, file naming, and CLI skeleton.

## 2026-06-05 - PLAN-002 - Reference repo synthesis integrated

Agent:

- main
- subagent explorer for AIHawk
- subagent explorer for resume-ai
- subagent explorer for harness design

Files touched:

- `docs/plan.md`
- `docs/reference-borrow-notes.md`
- `docs/implementation-notes.md`

Decision:

- Borrow concepts only from AIHawk because AGPL-3.0 creates license risk for copied code.
- Use resume-ai prompt/export ideas, but not its app architecture.
- Add privacy, prompt injection, and license risks to plan.

Reason:

- The target tool is file-first and local, not a multi-service app.
- The safest fast path is to reuse ideas and rewrite small focused modules.

Tradeoffs:

- Slightly slower than copying code directly.
- Lower legal/architecture risk.

Spec changes:

- Added explicit no raw PII prompt logging rule.
- Added JD prompt-injection sanitation rule.
- Added safe Pandoc subprocess guidance.

Verification:

- Documentation-only change. No code tests.

Follow-up:

- Sprint 1 should create schemas/loaders and CLI skeleton.

## 2026-06-06 - TASK-001 - Project scaffold

Agent:

- schema-worker

Files touched:

- `pyproject.toml`
- `src/jobtrack/__init__.py`
- `src/jobtrack/cli.py`
- `tests/__init__.py`
- `tests/test_cli_smoke.py`

Decision:

- Added a minimal `src/` package scaffold with a Click-based `jobtrack` CLI group and `generate` command entrypoint.
- Added a test package bootstrap so `rtk pytest -q` can import `src/jobtrack` without extra test runner config.

Reason:

- Sprint 01 needs `jobtrack --help` and a stable command surface before extraction or generation exists.

Tradeoffs:

- Used Click because it is already available in the environment and keeps the CLI thin.
- Left generation behavior as planning output only.

Spec changes:

- None.

Verification:

- `rtk pytest -q tests/test_cli_smoke.py` -> pending
- `rtk jobtrack --help` -> pending

Follow-up:

- Implement TASK-002 schemas and loaders.

## 2026-06-06 - TASK-002 - Schemas and loaders

Agent:

- schema-worker

Files touched:

- `src/jobtrack/schemas.py`
- `src/jobtrack/loaders.py`
- `tests/test_schemas.py`
- `tests/fixtures/candidate-facts.json`
- `tests/fixtures/linkedin-job.json`
- `tests/fixtures/target-job.md`

Decision:

- Added Pydantic models for candidate facts, LinkedIn input, normalized job, JD analysis, and gap report.
- Added JSON loaders plus a minimal Markdown fallback parser for `target-job.md`.

Reason:

- Sprint 01 requires validated file contracts before browser extraction or LLM analysis exists.

Tradeoffs:

- The Markdown parser is intentionally narrow and template-shaped for now.
- `linkedin-job.json` accepts optional `company` and `role_title` fields as a temporary planning bridge before Sprint 02 extraction fills those fields automatically.

Spec changes:

- Added optional pre-extraction job metadata fields to the LinkedIn input schema and fixture to support deterministic filename planning in Sprint 01.

Verification:

- `rtk pytest -q tests/test_schemas.py` -> pending

Follow-up:

- Implement TASK-003 file naming and CLI wiring.

## 2026-06-06 - TASK-003 - File naming and CLI wiring

Agent:

- schema-worker

Files touched:

- `src/jobtrack/file_naming.py`
- `src/jobtrack/cli.py`
- `tests/test_file_naming.py`
- `tests/test_cli_generate.py`

Decision:

- Implemented filesystem-safe slugging, `CV_{company}_{role}` basename planning, and CLI wiring that loads candidate/input files and prints planned output paths.

Reason:

- Sprint 01 needs concrete, testable output planning without depending on browser automation, LLMs, or export tooling.

Tradeoffs:

- CLI prints planned paths only and does not create files yet.

Spec changes:

- None beyond the temporary LinkedIn metadata bridge already recorded in TASK-002.

Verification:

- `rtk pytest -q tests/test_file_naming.py tests/test_cli_generate.py` -> pending
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pending

Follow-up:

- Run full Sprint 01 verification and fix failures.

## 2026-06-06 - SPRINT-01 - Integration verification

Agent:

- main

Files touched:

- `tests/fixtures/_tmp_invalid.json`
- `tests/fixtures/_tmp_linkedin_missing_metadata.json`
- `docs/implementation-notes.md`

Decision:

- Removed temporary JSON artifacts left by earlier test runs.
- Verified Sprint 01 with the required CLI commands after installing the package in editable mode.

Reason:

- The repo should stay clean after verification.
- The requested shell verification depends on `jobtrack` resolving as a console entrypoint.

Tradeoffs:

- `rtk pytest -q` needed elevated execution in this environment because an installed pytest plugin opens a local socket that sandboxed execution blocks.

Spec changes:

- None.

Verification:

- `rtk python -m pip install -e .` -> pass
- `rtk pytest -q` -> pass
- `rtk jobtrack --help` -> pass
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass

Follow-up:

- Start Sprint 02 when ready.

## 2026-06-06 - DOCS-001 - Running implementation-notes requirement clarified

Agent:

- main

Files touched:

- `docs/implementation-notes.md`
- `docs/agent-harness.md`
- `docs/harness/task-template.md`

Decision:

- Made the implementation-notes rule explicit in the harness and task template.
- Agents must keep notes running while implementing, not reconstruct notes only at the end.

Reason:

- The user asked for the screenshot-style instruction to be visible in Markdown so agents can report decisions made during development.

Tradeoffs:

- Kept one central `docs/implementation-notes.md` instead of one file per task to match existing project docs and user wording.

Spec changes:

- Expanded required notes content: decisions outside the spec, plan changes, tradeoffs, blockers, failed commands, passing verification, and follow-up.

Verification:

- `rtk pytest -q` -> fail, no tests collected by current `rtk pytest` path.
- `rtk python -m pytest -q` -> fail, current venv has no `pytest` module.
- `rtk pytest tests -q` -> fail, no tests collected by current `rtk pytest` path.
- `rtk jobtrack --help` -> pass.
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass.

Follow-up:

- Investigate pytest environment if needed. Sprint 01 logic and CLI smoke checks are present and passing through installed `jobtrack`.
