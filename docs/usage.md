# Usage

## Setup

Install project dependencies in your preferred Python 3.12 environment.

Typical local setup:

```bash
pip install -e .
```

If the `jobtrack` console script is not available in your shell, use the module form instead:

```bash
PYTHONPATH=src python -m jobtrack.cli --help
```

## Candidate Facts File

Create or update a candidate facts JSON file that matches the repo schema.

Example fixture:

- `tests/fixtures/candidate-facts.json`

Rules that matter:

- candidate facts are the only allowed source of candidate claims
- do not add skills, metrics, employers, education, certifications, locations, or work authorization that the candidate did not provide
- missing JD requirements should remain gaps, not CV claims

## LinkedIn URL Input

Create a LinkedIn input JSON file for one target role.

Example fixture:

- `tests/fixtures/linkedin-job.json`

Basic flow:

```bash
rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html
```

Live LinkedIn extraction requires a locally authenticated browser profile. The deterministic test path uses saved HTML instead of live browser/network access.

## Manual JD Fallback

If LinkedIn extraction is blocked or unreliable, use the markdown fallback input.

Example fixture:

- `tests/fixtures/target-job.md`

Manual fallback flow:

```bash
rtk jobtrack extract --input tests/fixtures/target-job.md
```

## Analyze Command

Analyze a JD against candidate facts and optionally write analysis artifacts.

```bash
rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --write
```

Outputs written by `--write`:

- `outputs/<company>_<role>_jd_analysis.json`
- `outputs/<company>_<role>_gap_report.md`

## Compose and Export Command

Compose the final CV Markdown and requested exports.

Markdown is always written.

```bash
rtk jobtrack compose --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --output-dir outputs --formats md
```

Request Pandoc-backed exports when available:

```bash
rtk jobtrack compose --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --output-dir outputs --formats md,docx,pdf
```

Behavior rules:

- Markdown always succeeds unless file writing fails.
- DOCX/PDF export runs only when requested.
- If Pandoc is missing, DOCX/PDF are reported as skipped with a clear message.
- No live LinkedIn/browser access is required for manual JD compose runs.

## Output Files

Expected naming pattern:

- `outputs/CV_<company>_<role>.md`
- `outputs/CV_<company>_<role>.docx`
- `outputs/CV_<company>_<role>.pdf`
- `outputs/<company>_<role>_jd_analysis.json`
- `outputs/<company>_<role>_gap_report.md`

Current fixture example:

- `outputs/CV_Acme_FinTech_Senior_Data_Analyst.md`
- `outputs/Acme_FinTech_Senior_Data_Analyst_jd_analysis.json`
- `outputs/Acme_FinTech_Senior_Data_Analyst_gap_report.md`

## Troubleshooting

`rtk jobtrack ...` fails:

- confirm the project runtime that provides the `jobtrack` entry point is active
- fallback to `PYTHONPATH=src python -m jobtrack.cli ...` when needed

`rtk pandoc --version` fails or Pandoc is missing:

- Markdown output still works
- DOCX/PDF are skipped explicitly

LinkedIn extraction fails:

- use the manual JD markdown fallback
- verify the local browser profile is logged into LinkedIn if using live extraction
- expect DOM/CAPTCHA/login changes over time

Generated CV is missing a JD requirement:

- check the gap report first
- add the evidence to candidate facts only if it is true and candidate-provided
- do not patch the CV by hand with unsupported claims

## Known Test Command

Use this command for repo tests:

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

Do not block on raw `rtk pytest -q` in this environment. The wrapper/plugin path is known to behave differently from the repo-safe command.
