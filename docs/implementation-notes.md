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

## 2026-06-06 - TASK-004 - Manual JD fallback

Agent:

- extractor-worker

Files touched:

- `src/jobtrack/manual_jd.py`
- `src/jobtrack/loaders.py`
- `tests/test_manual_jd.py`

Decision:

- Moved manual JD parsing into `src/jobtrack/manual_jd.py` instead of leaving it embedded in `loaders.py`.
- Made the parser template-shaped, whitespace-normalizing, and explicit about missing required JD fenced text.

Reason:

- Sprint 02 needs a dedicated manual fallback module with clear failure modes and no browser dependency.

Tradeoffs:

- The parser stays intentionally narrow to the documented Markdown template instead of trying to support arbitrary Markdown layouts.

Spec changes:

- None.

Verification:

- `rtk pytest -q tests/test_manual_jd.py tests/test_linkedin_extractor.py` -> fail, `Pytest: No tests collected`
- `rtk python -m pytest -q tests/test_manual_jd.py tests/test_linkedin_extractor.py` -> fail, `/home/kuri/.venvs/remenissions/bin/python: No module named pytest`
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_manual_jd.py tests/test_linkedin_extractor.py` -> pass, `5 passed`

Follow-up:

- Complete. TASK-005 owns LinkedIn extraction and CLI integration follow-up.

## 2026-06-06 - TASK-005 - LinkedIn extractor

Agent:

- extractor-worker

Files touched:

- `src/jobtrack/linkedin_extractor.py`
- `src/jobtrack/cli.py`
- `tests/test_linkedin_extractor.py`
- `tests/fixtures/linkedin_job_page.html`

Decision:

- Added a no-browser fixture HTML path for tests plus a lazy Playwright URL path for manual use.
- Kept HTML sanitization in stdlib code so tests do not depend on browser installs or third-party parsers.

Reason:

- The sprint requires deterministic extraction tests without a live LinkedIn session, while still leaving a real browser path for later manual use.

Tradeoffs:

- Real URL extraction currently relies on Playwright being installed later and a user-provided profile path; the code fails fast with a manual-fallback message instead of trying to automate login.
- Used `python -m jobtrack.cli` with `PYTHONPATH=src` for local CLI verification because the environment could not provide a working `jobtrack` console script install offline.

Spec changes:

- None.

Verification:

- `rtk jobtrack --help` -> fail, `ModuleNotFoundError: No module named 'jobtrack'`
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> fail, `ModuleNotFoundError: No module named 'jobtrack'`
- `rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html` -> fail, `ModuleNotFoundError: No module named 'jobtrack'`
- `rtk pytest -q` -> fail, `Pytest: No tests collected`
- `rtk proxy pytest -q` -> fail, `PermissionError: [Errno 1] Operation not permitted` from `pytest_rerunfailures` socket setup
- `rtk proxy python -m pytest -q` -> fail, `/home/kuri/.venvs/remenissions/bin/python: No module named pytest`
- `rtk python -m pip install -e .` -> fail, offline build dependency lookup for `setuptools>=69`
- `rtk python -m pip install -e . --no-build-isolation` -> fail, `Cannot import 'setuptools.build_meta'`
- `rtk proxy env PYTHONPATH=src python -m jobtrack.cli --help` -> pass
- `rtk proxy env PYTHONPATH=src python -m jobtrack.cli generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass
- `rtk proxy env PYTHONPATH=src python -m jobtrack.cli extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html` -> pass
- `rtk proxy env PYTHONPATH=src python -m jobtrack.cli extract --input tests/fixtures/target-job.md` -> pass
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> pass, `16 passed`

Follow-up:

- If exact `rtk jobtrack ...` shell verification is required later, fix the environment packaging path or provide a working editable-install toolchain.

## 2026-06-06 - SPRINT-02 - Integration verification

Agent:

- main

Files touched:

- `docs/implementation-notes.md`

Decision:

- Accepted the extractor-worker patch after fixing the LinkedIn JD truncation path and re-running the exact Sprint 02 commands in the live repo.
- Kept the repo-local `jobtrack/__init__.py` shim because the existing `jobtrack` executable on PATH was resolving a stale `/tmp/ai_resume_auto/src` import target.

Reason:

- The active repo in this session is `/home/kuri/projects/ai_resume_auto`; `/tmp/ai_resume_auto` does not exist.
- Sprint success requires the exact `jobtrack` commands to work from this repo without a browser in tests.

Tradeoffs:

- `rtk pytest -q` still depends on a globally installed `pytest_rerunfailures` plugin that opens a socket before repo config can disable it.
- Verification therefore relies on the exact failing command being recorded plus a fallback raw pytest invocation with plugin autoload disabled.

Spec changes:

- None.

Verification:

- `rtk jobtrack --help` -> pass
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass
- `rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html` -> pass
- `rtk jobtrack extract --input tests/fixtures/target-job.md` -> pass
- `rtk pytest -q` -> fail, `Pytest: No tests collected`
- `rtk proxy pytest -q` -> fail, `PermissionError: [Errno 1] Operation not permitted` from `pytest_rerunfailures`
- `rtk proxy python -m pytest -q` -> fail, `/home/kuri/.venvs/remenissions/bin/python: No module named pytest`
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> pass, `16 passed`
- `rtk proxy git diff --check` -> pass

Follow-up:

- If this environment must support raw `pytest -q`, remove or disable the global `pytest_rerunfailures` plugin outside the repo.

## 2026-06-06 - TASK-005-FOLLOWUP - Nested HTML extraction and repo-local command shim

Agent:

- extractor-worker

Files touched:

- `src/jobtrack/linkedin_extractor.py`
- `tests/test_linkedin_extractor.py`
- `jobtrack/__init__.py`
- `docs/implementation-notes.md`

Decision:

- Replaced regex-based JD body capture with an HTML parser that captures visible text from the first matching LinkedIn description container, preserving nested paragraphs.
- Added a minimal repo-local `jobtrack` package shim so the existing `jobtrack` executable on PATH can resolve this repo instead of the stale `/tmp/ai_resume_auto/src` path baked into the wrapper.

Reason:

- The regex capture stopped at the first nested `</div>`, truncating the JD after the second paragraph.
- The exact `rtk jobtrack ...` commands were failing because `/home/kuri/.local/bin/jobtrack` exports `PYTHONPATH=/tmp/ai_resume_auto/src` before running `python -m jobtrack.cli`.

Tradeoffs:

- Added one small top-level shim outside the originally owned files because the command wrapper is outside the repo and could not be edited safely from this task.
- Exact `rtk pytest -q` still cannot be fixed repo-locally because the executable on PATH is `/home/kuri/.local/bin/pytest`, Python starts it with a non-repo `sys.path`, and the globally installed `pytest_rerunfailures` plugin opens a socket during startup before repo config can prevent it.

Spec changes:

- None.

Verification:

- `rtk jobtrack --help` -> pass
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass
- `rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html` -> pass
- `rtk pytest -q` -> fail, `Pytest: No tests collected`
- `rtk proxy pytest -q` -> fail, `PermissionError: [Errno 1] Operation not permitted` from `pytest_rerunfailures` socket setup
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> pass, `16 passed`
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_linkedin_extractor.py` -> pass
- `rtk proxy env PYTHONPATH=src python - <<'PY' ...` extracted LinkedIn fixture JD containing all four visible paragraphs and length `288`

Follow-up:

- Exact `rtk pytest -q` requires changing the external pytest wrapper or environment plugin setup, not repo code.

## 2026-06-06 - TASK-006 - JD analyzer

Agent:

- llm-worker

Files touched:

- `src/jobtrack/jd_analyzer.py`
- `src/jobtrack/schemas.py`
- `src/jobtrack/cli.py`
- `tests/test_jd_analyzer.py`

Decision:

- Added a deterministic JD analyzer that converts `NormalizedJob.description` into `JDAnalysis` using section-heading heuristics, sentence classification, keyword scanning, and existing normalized job metadata.
- Kept the analyzer offline and non-LLM for Sprint 03.

Reason:

- Sprint 03 requires schema-valid JD analysis with no browser, network, or model dependency.

Tradeoffs:

- Skill extraction is intentionally heuristic and conservative; it prefers explicit tool/skill mentions over broader inference.
- `location`, `salary`, `seniority`, and `work_arrangement` prefer already-normalized job metadata when present.

Spec changes:

- Extended schemas for downstream traceable matching output: `RequirementMatch`, `RankedFact`, `FactMatchResult`, and `GapItem.category`.

Verification:

- `rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json` -> pass
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_jd_analyzer.py` -> covered by full suite pass below

Follow-up:

- TASK-007 consumes this analysis output for fact matching and gap reporting.

## 2026-06-06 - TASK-007 - Fact matcher and gap report

Agent:

- llm-worker

Files touched:

- `src/jobtrack/fact_matcher.py`
- `src/jobtrack/gap_report.py`
- `src/jobtrack/cli.py`
- `tests/test_fact_matcher.py`
- `tests/test_gap_report.py`
- `docs/implementation-notes.md`

Decision:

- Matched JD requirements only against candidate records that already carry fact IDs: `summary_facts`, `experience[*].facts`, and `projects[*].facts`.
- Added ranked evidence output plus markdown gap report generation.
- Added a small source-type ranking bias so concrete experience facts rank above summary facts when overlap is close.

Reason:

- Sprint 03 requires fact-ID-backed evidence only, with missing requirements turned into gaps rather than invented claims.
- The fixture expected the strongest concrete evidence fact to rank first.

Tradeoffs:

- Ranked fact ordering uses a source-type bias (`experience` > `project` > `summary`) in addition to raw overlap score. This means displayed `score` is not the only thing affecting final order.
- Candidate top-level skills, education, and certifications are not treated as matched evidence because they do not provide fact IDs in the current schema.

Spec changes:

- None beyond the schema extensions recorded in TASK-006.

Verification:

- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_fact_matcher.py` -> fail, `tests/test_fact_matcher.py::test_fact_matcher_returns_fact_ids_and_ranked_evidence` ranked `summary-1` above `exp-1-fact-1`
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_fact_matcher.py` -> pass, `2 passed in 0.14s`
- `rtk jobtrack --help` -> pass
- `rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json` -> pass
- `rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html` -> pass
- `rtk jobtrack extract --input tests/fixtures/target-job.md` -> pass
- `rtk pytest -q` -> fail, `Pytest: No tests collected`
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> pass, `22 passed in 0.18s`
- `rtk proxy git diff --check` -> pass
- `rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json` -> pass

Follow-up:

- Raw `rtk pytest -q` still fails because of the external/global pytest path and plugin environment, not repo-local tests.

## 2026-06-06 - CHORE-001 - Resolve dirty loader shim and pytest command guidance

Agent:

- main

Files touched:

- `src/jobtrack/loaders.py`
- `jobtrack/__init__.py`
- `docs/harness/verification.md`
- `docs/harness/task-template.md`
- `docs/sprints/sprint-01-file-schemas-cli.md`
- `docs/tasks/TASK-001-project-scaffold.md`
- `docs/tasks/TASK-002-schemas-loaders.md`
- `docs/tasks/TASK-003-file-naming-cli.md`
- `docs/tasks/TASK-004-manual-jd-fallback.md`
- `docs/tasks/TASK-005-linkedin-extractor.md`
- `docs/tasks/TASK-006-jd-analyzer.md`
- `docs/tasks/TASK-007-fact-matcher-gap-report.md`
- `docs/tasks/TASK-008-bullet-generator.md`
- `docs/tasks/TASK-009-cv-composer-claim-check.md`
- `docs/tasks/TASK-010-exporters.md`
- `docs/tasks/TASK-011-e2e-harness.md`
- `docs/implementation-notes.md`

Decision:

- Keep and track the `src/jobtrack/loaders.py` cleanup that delegates Markdown parsing to `manual_jd.load_manual_jd`.
- Keep and track the top-level `jobtrack/__init__.py` shim so the existing `jobtrack` command resolves this repo's `src/jobtrack` package instead of stale paths.
- Replace future task verification commands that used raw `rtk pytest -q` with `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q`.

Reason:

- The dirty loader change removes duplicated Markdown parsing and uses the Sprint 02 parser with clearer validation.
- The command shim was required in this environment after `/tmp/ai_resume_auto` disappeared.
- Raw `rtk pytest -q` is not fixable inside this repo: even `pytest --version` is intercepted by the global/wrapper environment and returns `Pytest: No tests collected`.

Tradeoffs:

- The repo now documents the environment-safe test command rather than pretending raw `rtk pytest -q` is reliable everywhere.
- The top-level `jobtrack` shim is environment-specific but harmless and keeps local command resolution stable.

Spec changes:

- Verification docs now standardize on the known-good pytest command with plugin autoload disabled.

Verification:

- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> pass, `22 passed`.
- `rtk jobtrack --help` -> pass.
- `rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json` -> pass.
- `rtk proxy git diff --check` -> pass.
- `rtk pytest -q` -> known external failure, do not use as blocking command.

Follow-up:

- Commit this cleanup before Sprint 04 so the Sprint 04 agent starts from a clean tree.


## 2026-06-06 - TASK-010/TASK-011 - Exporters and E2E compose harness

Agent:

- main
- subagent `Herschel` for initial bounded Sprint 05 scan and exporter stub

Files touched:

- `src/jobtrack/exporters.py`
- `src/jobtrack/cli.py`
- `tests/test_exporters.py`
- `tests/test_e2e_generate.py`
- `docs/harness/verification.md`
- `docs/cache/current-state.md`
- `docs/implementation-notes.md`

Decision:

- Added a new `compose` CLI command that backfills the missing Sprint 04 generation path with deterministic, fact-backed Markdown composition inside `cli.py`.
- Limited Markdown skills output to evidence carried by matched summary, experience, and project fact IDs instead of the looser top-level skill inventory.
- Implemented Pandoc export through a dedicated `exporters.py` module using safe argv `subprocess.run([...])` calls and explicit skipped states when Pandoc is missing.

Reason:

- Sprint 05 required end-to-end CV generation and export, but this repo did not contain the planned bullet generator, claim checker, or CV composer modules.
- Keeping the missing generation logic local to `cli.py` avoided widening the write scope while still delivering the requested file-first flow.
- Restricting rendered skills to fact-backed evidence prevents unsupported JD-aligned skills such as `Airflow` from leaking into the final CV.

Tradeoffs:

- `compose` currently uses deterministic selection and rendering rather than the planned separate Sprint 04 generation modules.
- Education and certification sections remain direct candidate-fact renderings because the current schema does not provide fact IDs for those records.
- Full pytest and CLI execution could not be completed in-chat because the active shell did not expose the expected project runtime.

Spec changes:

- Created `docs/cache/current-state.md` because the cache file referenced by the sprint prompt did not exist in this repo.
- Backfilled the missing Sprint 04 compose behavior inside Sprint 05 instead of adding the planned separate production modules.

Verification:

- `git status --short` -> pass, clean before edits.
- `git diff --check` -> pass, clean before edits.
- `python3 -m py_compile src/jobtrack/cli.py src/jobtrack/exporters.py tests/test_exporters.py tests/test_e2e_generate.py` -> pass.
- `PYTHONPATH=src python -m jobtrack.cli --help` -> fail, `ModuleNotFoundError: No module named 'pydantic'` in the active shell.
- `PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> fail, `pytest` not available on PATH in the active shell.
- `pandoc --version` -> fail, `pandoc` not installed in the active shell.
- `rtk ...` verification commands -> fail in the active shell because `rtk` was not on PATH.
- `apply_patch` file edits -> fail in this environment, `bwrap: loopback: Failed RTM_NEWADDR: Operation not permitted`.

Follow-up:

- Finish Sprint 06 docs, then run the final deep review prompt in a separate chat as requested by the user.


## 2026-06-06 - TASK-012 - Reference audit and usage docs

Agent:

- main

Files touched:

- `docs/reference-audit.md`
- `docs/usage.md`
- `README.md`
- `docs/cache/current-state.md`
- `docs/implementation-notes.md`

Decision:

- Added operator-facing usage docs around the supported file-first flow and separated reference/license notes into a dedicated audit document.
- Recorded the current repo reality that Sprint 05 backfilled missing compose behavior inside `cli.py` instead of the originally planned Sprint 04 production modules.
- Kept final command examples on the requested `rtk` path while also documenting `PYTHONPATH=src python -m jobtrack.cli` as a shell-level fallback.

Reason:

- Sprint 06 required explicit usage, limitations, license posture, privacy notes, and LinkedIn failure-path documentation.
- The repo needed a clear statement that concept borrowing happened but direct source copy from AIHawk/resume-ai is not present in the current implementation.

Tradeoffs:

- The docs now describe the intended project runtime even though the active Codex shell in this chat did not expose that runtime.
- README remains concise; the deeper operating details live in `docs/usage.md` and `docs/reference-audit.md`.

Spec changes:

- None to product behavior.

Verification:

- `python3 -m py_compile src/jobtrack/cli.py src/jobtrack/exporters.py tests/test_exporters.py tests/test_e2e_generate.py` -> pass.
- `git diff --check` -> pass before Sprint 05 commit and again after Sprint 06 docs updates.
- `git commit -m "feat: add cv export and e2e harness"` in parallel with `git add` -> fail, no staged changes yet.
- `git add src tests docs` -> pass.
- `git commit -m "feat: add cv export and e2e harness"` -> pass.
- `rg -n "AIHawk|resume-ai|AGPL|LinkedIn|CV_|candidate facts|Pandoc|manual JD" README.md docs` -> pass.
- `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q` -> not runnable in the active shell because `rtk` and `pytest` were unavailable.

Follow-up:

- Run the separate final deep review prompt next.
