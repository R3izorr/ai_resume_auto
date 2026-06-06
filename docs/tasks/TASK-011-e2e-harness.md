# TASK-011: End-to-End Harness

Status: planned

Sprint: 05

Owner role: test-worker

## Objective

Verify the full file-first flow with fixtures.

## Inputs

- all implemented modules.
- fixture candidate facts.
- fixture manual JD or saved LinkedIn HTML.

## Owned Files

- `tests/test_e2e_generate.py`
- `tests/fixtures/**`
- `docs/harness/verification.md`

## Forbidden Files

- production modules unless explicitly fixing a test-discovered bug.

## Steps

1. Build complete fixture flow.
2. Run CLI against fixtures.
3. Assert output files exist.
4. Assert unsupported claims are absent.
5. Assert gap report exists.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_e2e_generate.py
```

## Done When

- fixture creates `CV_Acme_Data_Engineer.md`.
- analysis and gap report files exist.
- all claims trace to facts.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
