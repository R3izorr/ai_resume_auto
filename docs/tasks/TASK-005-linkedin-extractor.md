# TASK-005: LinkedIn URL Extractor

Status: planned

Sprint: 02

Owner role: extractor-worker

## Objective

Extract one LinkedIn job page using Playwright and a user-controlled logged-in browser profile.

## Inputs

- `research/templates/linkedin-url-input.template.json`
- AIHawk reference: `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/libs/resume_and_cover_builder/resume_facade.py`

## Owned Files

- `src/jobtrack/linkedin_extractor.py`
- `tests/test_linkedin_extractor.py`
- `tests/fixtures/linkedin_job_page.html`

## Forbidden Files

- LLM modules.
- CV generation modules.

## Steps

1. Add extractor interface.
2. Implement Playwright extraction.
3. Support saved HTML fixture for tests.
4. Do not store LinkedIn credentials.
5. Return normalized job object.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_linkedin_extractor.py
```

Manual browser verification when implemented:

```bash
rtk jobtrack extract --input inputs/linkedin-job.json
```

## Done When

- fixture extraction works.
- real browser extraction has clear setup docs.
- failure path points to manual JD fallback.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
