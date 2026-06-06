# Verification Harness

## Minimum Commands

Repo-safe test command:

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

CLI checks:

```bash
rtk jobtrack --help
rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json
rtk jobtrack extract --input tests/fixtures/linkedin-job.json --html tests/fixtures/linkedin_job_page.html
rtk jobtrack extract --input tests/fixtures/target-job.md
rtk jobtrack analyze --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --write
rtk jobtrack compose --job tests/fixtures/target-job.md --candidate tests/fixtures/candidate-facts.json --formats md,docx,pdf
```

Pandoc check:

```bash
rtk pandoc --version
```

## Expected Fixture Outputs

Fixture compose run should create:

```text
outputs/CV_Acme_FinTech_Senior_Data_Analyst.md
outputs/Acme_FinTech_Senior_Data_Analyst_jd_analysis.json
outputs/Acme_FinTech_Senior_Data_Analyst_gap_report.md
```

If Pandoc is available and DOCX/PDF are requested, it should also create:

```text
outputs/CV_Acme_FinTech_Senior_Data_Analyst.docx
outputs/CV_Acme_FinTech_Senior_Data_Analyst.pdf
```

DOCX/PDF can be skipped when Pandoc is unavailable, but the skip must be explicit in CLI output and exporter results.

## Environment Note

In this workspace, the raw `rtk pytest -q` path is still not reliable because the global pytest wrapper/plugin environment is outside this repo's control.

Use the repo-safe command instead:

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

During Sprint 05 completion work, the local shell environment available to Codex did not expose `rtk`, `pytest`, or project Python dependencies on PATH, so final verification in-chat was limited to syntax checks and git diff validation rather than full test execution.
