# TASK-001: Project Scaffold

Status: planned

Sprint: 01

Owner role: schema-worker

## Objective

Create the Python package/test scaffold for the file-first CLI.

## Inputs

- `docs/plan.md`
- `docs/agent-harness.md`

## Owned Files

- `pyproject.toml`
- `src/jobtrack/__init__.py`
- `src/jobtrack/cli.py`
- `tests/__init__.py`
- `tests/test_cli_smoke.py`

## Forbidden Files

- `src/jobtrack/linkedin_extractor.py`
- `src/jobtrack/jd_analyzer.py`
- `src/jobtrack/cv_composer.py`
- unrelated files.

## Steps

1. Define package metadata and dependencies.
2. Add CLI entrypoint.
3. Add `generate` command stub.
4. Add smoke test for `--help`.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
rtk jobtrack --help
```

## Done When

- CLI imports.
- `jobtrack --help` works.
- smoke tests pass.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
