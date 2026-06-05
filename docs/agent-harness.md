# Codex Agent Harness

This file tells Codex CLI how to split work across subagents.

## Operating Rule

Main agent owns integration.

Subagents own bounded, disjoint tasks. They must not revert unrelated files or edits by other agents.

Every implementation task must update `docs/implementation-notes.md`.

Implementation-notes rule:

- While implementing any task, keep `docs/implementation-notes.md` running and current.
- Record decisions that were not in the spec.
- Record things that changed from the plan.
- Record tradeoffs made to keep progress.
- Record failed commands, blockers, and verification.
- Do not leave this as a final cleanup chore only.

## Agent Roles

### architect

Scope:

- docs.
- contracts.
- sprint/task definitions.
- integration decisions.

Owns:

- `docs/**`
- schema contracts in `src/jobtrack/schemas.py` when explicitly assigned.

### schema-worker

Scope:

- Pydantic models.
- JSON/Markdown input loading.
- validation errors.

Owns:

- `src/jobtrack/schemas.py`
- `src/jobtrack/loaders.py`
- `tests/test_schemas.py`
- `tests/fixtures/**`

### extractor-worker

Scope:

- LinkedIn URL extraction.
- Playwright browser profile handling.
- manual JD fallback.

Owns:

- `src/jobtrack/linkedin_extractor.py`
- `src/jobtrack/manual_jd.py`
- `tests/test_linkedin_extractor.py`
- `tests/test_manual_jd.py`

### llm-worker

Scope:

- JD analysis.
- fact matching.
- bullet generation.
- unsupported claim checks.

Owns:

- `src/jobtrack/jd_analyzer.py`
- `src/jobtrack/fact_matcher.py`
- `src/jobtrack/bullet_generator.py`
- `src/jobtrack/claim_checker.py`
- `src/jobtrack/llm.py`
- `tests/test_jd_analyzer.py`
- `tests/test_fact_matcher.py`
- `tests/test_claim_checker.py`

### export-worker

Scope:

- CV Markdown composition.
- file naming.
- DOCX/PDF export.

Owns:

- `src/jobtrack/cv_composer.py`
- `src/jobtrack/exporters.py`
- `src/jobtrack/file_naming.py`
- `tests/test_cv_composer.py`
- `tests/test_exporters.py`

### test-worker

Scope:

- fixtures.
- E2E flow.
- regression tests.
- CI commands once project exists.

Owns:

- `tests/**`
- `docs/harness/verification.md`

## Task Prompt Template

Use this when spawning a worker:

```text
You are a subagent working in /home/kuri/projects/jobtrack.

Task: <task id and title>

Read first:
- docs/plan.md
- docs/agent-harness.md
- docs/implementation-notes.md
- <task file>

Owned files:
- <paths>

Forbidden files:
- <paths or "all unrelated files">

Rules:
- Do not revert or overwrite unrelated changes.
- You are not alone in the codebase; work around edits by others.
- Keep changes inside owned files.
- Keep docs/implementation-notes.md updated while you work, including decisions not in the spec, plan changes, tradeoffs, blockers, failed commands, and verification.
- Run verification commands listed in the task file.

Return:
- files changed.
- verification results.
- blockers.
```

## Integration Protocol

Main agent does:

1. Read returned subagent summaries.
2. Inspect changed files.
3. Resolve conflicts.
4. Run full verification.
5. Add integration note to `docs/implementation-notes.md`.

## MCP Usage

Use MCP/tools only when helpful:

- multi-agent tools for parallel bounded implementation or testing tasks.
- codegraph for codebase orientation after code exists.
- browser/Playwright verification only when a browser workflow exists.

Do not install unrelated plugins just to satisfy the plan.
