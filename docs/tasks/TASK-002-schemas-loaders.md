# TASK-002: Schemas and Loaders

Status: planned

Sprint: 01

Owner role: schema-worker

## Objective

Implement structured input schemas and loaders.

## Inputs

- `research/templates/candidate-facts.template.json`
- `research/templates/linkedin-url-input.template.json`
- `research/templates/target-job.template.md`

## Owned Files

- `src/jobtrack/schemas.py`
- `src/jobtrack/loaders.py`
- `tests/test_schemas.py`
- `tests/fixtures/candidate-facts.json`
- `tests/fixtures/linkedin-job.json`
- `tests/fixtures/target-job.md`

## Forbidden Files

- extractor/generation/export modules.

## Steps

1. Model candidate facts.
2. Model LinkedIn URL input.
3. Model normalized job.
4. Model JD analysis and gap report.
5. Add JSON/Markdown loaders.
6. Add validation tests.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_schemas.py
```

## Done When

- valid fixtures load.
- missing required fields fail with clear messages.
- candidate fact IDs are required for experience/project facts.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
