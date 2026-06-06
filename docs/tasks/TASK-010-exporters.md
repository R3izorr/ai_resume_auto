# TASK-010: DOCX/PDF Exporters

Status: planned

Sprint: 05

Owner role: export-worker

## Objective

Export Markdown CV to DOCX and PDF using Pandoc when available.

## Inputs

- CV Markdown path.
- output basename.
- resume-ai reference: `/tmp/resume-ai/backend/services/pandocService.js`

## Owned Files

- `src/jobtrack/exporters.py`
- `tests/test_exporters.py`

## Forbidden Files

- LLM modules.
- extractor modules.

## Steps

1. Always write Markdown.
2. Detect Pandoc availability.
3. Export DOCX/PDF if requested.
4. Warn clearly if Pandoc is missing.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_exporters.py
rtk pandoc --version
```

## Done When

- Markdown always succeeds.
- DOCX/PDF behavior is deterministic.
- missing Pandoc does not corrupt output.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
