# Verification Harness

## Minimum Commands

Run after Python project scaffold exists:

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

Run when CLI exists:

```bash
rtk jobtrack --help
rtk jobtrack generate --input tests/fixtures/linkedin-job.json --candidate tests/fixtures/candidate-facts.json --no-browser
```

Run when export exists:

```bash
rtk pandoc --version
```

## Expected Fixture Outputs

Fixture run should create:

```text
outputs/CV_Acme_Data_Engineer.md
outputs/Acme_Data_Engineer_jd_analysis.json
outputs/Acme_Data_Engineer_gap_report.md
```

DOCX/PDF can be skipped in tests if Pandoc is unavailable, but the skip must be explicit.

## Environment Note

In the current workspace, raw `rtk pytest -q` is known to fail before normal repo test collection because the global pytest wrapper/plugin environment is outside this repo's control.

Use the repo-safe command instead:

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```
