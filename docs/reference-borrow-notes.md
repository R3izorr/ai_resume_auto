# Reference Borrow Notes

Purpose:

- Capture useful ideas from the two reference repositories.
- Avoid accidental architecture bloat or license contamination.

## AIHawk

Reference clone:

- `/tmp/Jobs_Applier_AI_Agent_AIHawk`

Useful concepts:

- Small job object from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/job.py`.
- Pydantic resume schema concept from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/resume_schemas/resume.py`.
- URL-to-job flow concept from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/libs/resume_and_cover_builder/resume_facade.py`.
- JD-first tailoring concept from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/libs/resume_and_cover_builder/llm/llm_generate_resume_from_job.py`.
- Section prompt separation from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/libs/resume_and_cover_builder/resume_job_description_prompt/strings_feder-cr.py`.
- PDF generation concept from `/tmp/Jobs_Applier_AI_Agent_AIHawk/src/utils/chrome_utils.py`.

Do not borrow:

- Selenium automation as-is.
- LangChain + FAISS parser as-is.
- global mutable config/dynamic module loading.
- interactive `inquirer` CLI.
- apply-to-jobs automation.
- direct source copy without license decision. AIHawk license is AGPL-3.0.

JobTrack approach:

- Playwright for one-page extraction.
- deterministic text extraction first.
- one structured extraction call after JD text exists.
- Markdown-first output, Pandoc export.

## resume-ai

Reference clone:

- `/tmp/resume-ai`

Useful concepts:

- Pipeline shape from `/tmp/resume-ai/backend/services/resumeService.js`.
- no-fabrication prompt rules from `/tmp/resume-ai/backend/prompts/resumePrompt.txt`.
- Markdown template idea from `/tmp/resume-ai/backend/services/markdownService.js` and `/tmp/resume-ai/backend/templates/resumeTemplate.md`.
- Pandoc export concept from `/tmp/resume-ai/backend/services/pandocService.js`.
- local resume version metadata concept from `/tmp/resume-ai/kanban_api/app/models.py` and `/tmp/resume-ai/kanban_api/app/schemas.py`.
- strict output schema idea from `/tmp/resume-ai/backend/services/openaiService.js`.

Do not borrow:

- Docker Compose multi-service stack.
- Kanban board modules.
- direct Markdown generation endpoint from `/tmp/resume-ai/kanban_api/app/routes_ai.py`.
- fragile response cleaning from `/tmp/resume-ai/backend/services/cleanResponseService.js`.
- hardcoded localhost frontend/API wiring.
- shell-string Pandoc execution style.

JobTrack approach:

- Python CLI, not Node/FastAPI app.
- Pydantic schemas.
- local JSON/Markdown files.
- safe subprocess argv calls for Pandoc.
- evidence checking before final CV output.

