# TASK-003: File Naming and CLI Wiring

Status: planned

Sprint: 01

Owner role: export-worker

## Objective

Wire CLI input parsing to stable output filenames.

## Inputs

- `docs/plan.md`
- schemas from TASK-002.

## Owned Files

- `src/jobtrack/file_naming.py`
- `src/jobtrack/cli.py`
- `tests/test_file_naming.py`
- `tests/test_cli_generate.py`

## Forbidden Files

- extractor/generation/export implementation except stubs needed for CLI wiring.

## Steps

1. Implement safe slug for company/role.
2. Implement basename template `CV_{company}_{role}`.
3. Wire CLI to load input/candidate files.
4. Print planned output paths before generation exists.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_file_naming.py tests/test_cli_generate.py
```

## Done When

- company/role names become filesystem-safe.
- `CV_<company>_<role>` naming is stable.
- CLI does not need browser or LLM yet.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
