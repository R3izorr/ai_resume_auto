# Reference Audit

## Scope

This project was built with two reference repositories available for concept review:

- `feder-cr/Jobs_Applier_AI_Agent_AIHawk`
- `resume-llm/resume-ai`

This document records which concepts informed JobTrack, what was intentionally not reused, and the current license/privacy risk notes.

## AIHawk Concepts Used

Concepts referenced from AIHawk:

- URL-to-job extraction flow as a product pattern.
- Small normalized job object concept.
- Resume schema discipline for structured inputs.
- Separation between JD parsing and final resume generation.
- Export pipeline awareness for downstream file generation.

Concepts intentionally not used:

- Selenium-first browser automation.
- Apply-to-jobs automation.
- Interactive CLI questionnaire flow.
- Direct source reuse from AGPL-governed modules.

## resume-ai Concepts Used

Concepts referenced from resume-ai:

- Markdown-first resume generation flow.
- Pandoc as the document export tool for DOCX/PDF.
- Explicit no-fabrication posture for generated content.
- Local save/version mindset for generated artifacts.

Concepts intentionally not used:

- Node multi-service application structure.
- Kanban board and API stack.
- Shell-string command execution for Pandoc.
- Response-cleaning layers tied to LLM web APIs.

## Direct Code Copy Statement

No direct source code from AIHawk or resume-ai is intentionally copied into the current JobTrack implementation.

Current implementation status:

- LinkedIn extraction, analysis, matching, gap reporting, compose, and export logic were written locally for this repo.
- The Pandoc exporter uses Python `subprocess.run([...])` argv calls rather than copying the shell-string style from resume-ai.

If future work introduces direct copied code, it should be listed here file-by-file with source path, commit/reference link, and license review notes.

## License Risk Note

AIHawk is AGPL-3.0. Direct code copy from AIHawk would require explicit license review before distribution or reuse outside a purely conceptual reference pattern.

resume-ai concepts were used as design input, but current JobTrack code remains locally authored. That still does not remove the need for review if any future patch imports direct code or templates from either reference repo.

## Privacy Note

Candidate facts files and generated CV outputs contain PII by design.

Current local-first posture:

- candidate facts stay in local files by default
- generated CV Markdown/DOCX/PDF stay in local output directories by default
- there is no built-in remote storage layer in this repo

Operators should still treat `inputs/`, `tests/fixtures/`, and `outputs/` as sensitive because they can contain names, email addresses, phone numbers, work history, and credential details.

## LinkedIn Risk Note

LinkedIn extraction remains operationally fragile because it depends on:

- authenticated browser state
- CAPTCHA or anti-bot responses
- LinkedIn Terms of Service constraints
- DOM/layout changes on the job page

Current mitigation:

- manual JD markdown fallback is supported
- saved LinkedIn fixture HTML can be used for deterministic testing
- compose/analyze can run from manual JD input without live browser or network access

## Current Audit Result

- Concept borrowing: yes
- Direct code copy detected in current repo: no
- AGPL-triggering copy detected in current repo: no
- Privacy-sensitive local files present: yes
- Manual JD fallback available: yes
