# Sprint 02: JD Extraction

Status: planned

## Objective

Collect one job description from LinkedIn URL or manual fallback.

## Deliverables

- Playwright extractor.
- manual JD fallback parser.
- normalized job object.
- extractor fixtures.

## Tasks

- `TASK-004-manual-jd-fallback.md`
- `TASK-005-linkedin-extractor.md`

## Acceptance Criteria

- manual JD fixture parses title/company/location/JD.
- LinkedIn extractor opens URL with user browser profile.
- tool never stores LinkedIn password.
- extraction failures produce actionable fallback message.

