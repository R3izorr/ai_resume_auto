# TASK-007: Fact Matcher and Gap Report

Status: planned

Sprint: 03

Owner role: llm-worker

## Objective

Map JD criteria to candidate facts and list missing requirements.

## Inputs

- candidate facts.
- JD analysis.

## Owned Files

- `src/jobtrack/fact_matcher.py`
- `src/jobtrack/gap_report.py`
- `tests/test_fact_matcher.py`
- `tests/test_gap_report.py`

## Forbidden Files

- browser extraction.
- export modules.

## Steps

1. Match skills/keywords to fact IDs.
2. Rank most relevant candidate facts.
3. Produce gap report for unmatched requirements.
4. Add tests for missing skills and unsupported claims.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_fact_matcher.py tests/test_gap_report.py
```

## Done When

- matched output references fact IDs.
- gap report lists missing requirements instead of inventing facts.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
