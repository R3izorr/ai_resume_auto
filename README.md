# ai_resume_auto

JobTrack is a file-first CLI that turns one target job description plus one candidate facts file into a tailored CV package.

What it produces:

- `CV_<company>_<role>.md`
- optional `CV_<company>_<role>.docx`
- optional `CV_<company>_<role>.pdf`
- `<company>_<role>_jd_analysis.json`
- `<company>_<role>_gap_report.md`

## Setup

Use Python 3.12 and install the project dependencies in your preferred environment.

```bash
pip install -e .
```

If the console script is unavailable, use:

```bash
PYTHONPATH=src python -m jobtrack.cli --help
```

## Quickstart

Plan outputs from a LinkedIn input file:

```bash
rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json
```

Extract a JD from saved LinkedIn HTML:

```bash
rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html
```

Analyze a manual JD fallback against candidate facts:

```bash
rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --write
```

Compose the final CV package:

```bash
rtk jobtrack compose --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --output-dir outputs --formats md,docx,pdf
```

## Outputs

Markdown is always generated.

DOCX/PDF are generated only when requested and Pandoc is available. If Pandoc is missing, the command still writes Markdown and reports DOCX/PDF as skipped.

## Limitations

- Candidate facts are the only source of candidate claims.
- Missing JD requirements stay in the gap report.
- LinkedIn extraction depends on local login state, CAPTCHA behavior, ToS constraints, and DOM stability.
- Manual JD markdown fallback exists for extraction failures.
- The current compose flow is deterministic and fact-backed; it does not use a live LLM generation step in this repo state.
- The repo-safe test command is `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q`.

## Docs

- Usage guide: `docs/usage.md`
- Reference audit: `docs/reference-audit.md`
- Development plan: `docs/plan.md`
- Implementation notes: `docs/implementation-notes.md`
