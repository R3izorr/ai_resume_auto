# TASK-004: Manual JD Fallback

Status: planned

Sprint: 02

Owner role: extractor-worker

## Objective

Parse a manually pasted JD Markdown file when LinkedIn extraction fails.

## Inputs

- `research/templates/target-job.template.md`
- `tests/fixtures/target-job.md`

## Owned Files

- `src/jobtrack/manual_jd.py`
- `tests/test_manual_jd.py`
- `tests/fixtures/target-job.md`

## Forbidden Files

- `src/jobtrack/linkedin_extractor.py`
- LLM modules.

## Steps

1. Parse job identity fields.
2. Extract raw JD fenced text.
3. Return normalized job object.
4. Add tests.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_manual_jd.py
```

## Done When

- manual JD fallback returns title/company/location/raw JD.
- missing raw JD fails clearly.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
