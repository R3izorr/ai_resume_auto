# TASK-009: CV Composer and Claim Check

Status: planned

Sprint: 04

Owner role: export-worker

## Objective

Compose ATS-friendly CV Markdown and block unsupported claims.

## Inputs

- generated bullets.
- candidate facts.
- JD analysis.
- gap report.

## Owned Files

- `src/jobtrack/cv_composer.py`
- `src/jobtrack/claim_checker.py`
- `tests/test_cv_composer.py`
- `tests/test_claim_checker.py`

## Forbidden Files

- LinkedIn extractor.

## Steps

1. Compose sections: header, summary, skills, experience, projects, education.
2. Apply Singapore defaults.
3. Run claim checker before writing final Markdown.
4. Add tests for unsupported claims.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_cv_composer.py tests/test_claim_checker.py
```

## Done When

- Markdown CV is readable.
- unsupported claims fail.
- Singapore defaults are respected.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
