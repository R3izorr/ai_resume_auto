# TASK-006: JD Analyzer

Status: planned

Sprint: 03

Owner role: llm-worker

## Objective

Turn raw JD text into structured requirements and keywords.

## Inputs

- normalized job object.
- resume-ai prompt reference: `/tmp/resume-ai/backend/prompts/resumePrompt.txt`

## Owned Files

- `src/jobtrack/jd_analyzer.py`
- `src/jobtrack/llm.py`
- `tests/test_jd_analyzer.py`

## Forbidden Files

- CV composer/export modules.

## Steps

1. Define structured output schema.
2. Implement deterministic baseline extraction.
3. Add LLM adapter as optional enhancement.
4. Validate LLM output against schema.

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q tests/test_jd_analyzer.py
```

## Done When

- responsibilities, required skills, preferred skills, and keywords are extracted.
- invalid LLM output cannot pass schema validation.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.
