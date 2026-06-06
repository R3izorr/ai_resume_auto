# TASK-008: Bullet Generator

Status: planned

Sprint: 04

Owner role: llm-worker

## Objective

Generate strong CV bullets from matched candidate facts only.

## Inputs

- matched fact IDs.
- candidate facts.
- JD analysis.
- resume-ai no-fabrication prompt rules.

## Owned Files

- `src/jobtrack/bullet_generator.py`
- `tests/test_bullet_generator.py`

## Forbidden Files

- exporter modules.
- browser extraction.

## Steps

1. Generate bullet candidates with source fact IDs.
2. Preserve real metrics only.
3. Use JD keywords where supported.
4. Mark low-confidence bullets for review.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_bullet_generator.py
```

## Done When

- every bullet includes source fact IDs internally.
- no bullet contains unmatched new skills/metrics.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
