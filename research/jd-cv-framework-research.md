# JD Crawler + Tailored CV Framework Research

Date: 2026-06-05

Referenced repos inspected:

- `feder-cr/Jobs_Applier_AI_Agent_AIHawk`
  - URL: https://github.com/feder-cr/Jobs_Applier_AI_Agent_AIHawk
  - Local clone: `/tmp/Jobs_Applier_AI_Agent_AIHawk`
  - Inspected commit: `ab4113d`
- `resume-llm/resume-ai`
  - URL: https://github.com/resume-llm/resume-ai
  - Local clone: `/tmp/resume-ai`
  - Inspected commit: `f78ce8b`

## Target Requirement

Build a framework that:

- Collects job descriptions, focused on LinkedIn and Singapore-based jobs.
- Extracts JD bullets: responsibilities, required skills, nice-to-have skills, seniority, location, company, keywords.
- Uses only candidate information provided by the user.
- Rewrites that information into strong CV bullets for each target job.
- Produces a good ATS-friendly CV format for the job.
- Avoids fabricated experience, skills, metrics, education, or work authorization claims.

## Short Verdict

Do not use either repo directly as the full foundation.

Best path:

- Use `resume-ai` as reference for resume generation prompts, Markdown output, and PDF/DOCX export.
- Use `AIHawk` only as reference for browser-based JD page extraction and styled resume generation.
- Build a lightweight file-first framework around:
  - LinkedIn URL input.
  - structured JD parser.
  - user-owned candidate fact store.
  - evidence-checked bullet generator.
  - ATS CV renderer.

Reason: `AIHawk` is closer to LinkedIn automation, but the open-source repo says third-party provider plugins were removed. It also leans toward job applying automation, which is fragile and higher risk. `resume-ai` is useful for tailoring/export ideas, but it does not crawl LinkedIn or job portals.

## Repo Fit Comparison

| Area | AIHawk | resume-ai | Fit |
|---|---|---|---|
| LinkedIn/job page browsing | Uses Selenium and Chrome utilities. Can open a job URL and read page body HTML. | No crawler. Manual JD paste/input. | AIHawk better reference. |
| Job extraction | Uses LLM parser over page body HTML with FAISS retrieval. Extracts role, company, description, location. | Uses stored application description and pasted JD. | AIHawk useful but overcomplicated. |
| Tailored CV generation | Has resume + cover-letter prompts, CSS styles, PDF generation. | Has resume generation from resume/profile + JD, Markdown, DOCX/PDF export. | Both useful; resume-ai cleaner for product flow. |
| User-provided facts only | Some prompts say not to add data. YAML resume schema exists. | Prompt explicitly says do not create new experiences/skills and leave unknowns empty. | resume-ai stronger reference. |
| App UX | CLI/inquirer workflow. | Frontend + backend + Kanban API. | resume-ai stronger. |
| Export | HTML to PDF via browser. | Markdown to DOCX/PDF via Pandoc. | resume-ai simpler and more portable. |
| Singapore targeting | Config supports locations but no Singapore-specific logic. | No Singapore-specific logic. | Custom needed. |
| Production readiness | Fragile around LinkedIn changes; removed provider plugins. | Multi-service, under-development, duplicated frontend/backend paths. | Custom needed. |

## AIHawk Findings

Useful pieces:

- `main.py` supports actions:
  - generate base resume PDF.
  - generate resume tailored for job description.
  - generate tailored cover letter.
- `src/libs/resume_and_cover_builder/resume_facade.py`
  - `link_to_job(job_url)` opens URL with Selenium.
  - extracts page `body.outerHTML`.
  - uses `LLMParser` to extract role, company, description, location.
  - generates tailored resume PDF from extracted job description.
- `src/libs/resume_and_cover_builder/llm/llm_job_parser.py`
  - chunks page HTML.
  - creates FAISS vector store.
  - asks LLM for role/company/description/location.
- `src/resume_schemas/resume.py`
  - Pydantic-style resume schema over YAML input.
- `src/libs/resume_and_cover_builder/resume_job_description_prompt/strings_feder-cr.py`
  - prompts for ATS-friendly, job-tailored resume sections.

Problems:

- README states third-party provider plugins were removed from open source.
- Main repo is not a clean LinkedIn crawler now.
- Selenium-based LinkedIn scraping is brittle and may trigger login/CAPTCHA/anti-automation.
- Uses LLM to parse raw HTML, which is expensive and less deterministic than DOM-specific extraction.
- Hard-coded OpenAI defaults in places, despite broader dependency list.
- CLI-first flow, not ideal for repeatable job tracking.
- Example `secrets.yaml` contains an API-key-looking value. Treat repo examples carefully.

Conclusion:

AIHawk is a good inspiration for "open job URL, extract JD, tailor resume", but not a good base to fork for this product.

## resume-ai Findings

Useful pieces:

- `backend/services/resumeService.js`
  - takes `resumeText` and `jobDescription`.
  - builds prompt.
  - calls configured LLM service.
  - cleans structured JSON.
  - renders Markdown.
  - converts to DOCX via Pandoc.
- `backend/prompts/resumePrompt.txt`
  - strong rules:
    - rephrase without fictional experience or skills.
    - use STAR method.
    - align with JD keywords.
    - leave unknown information empty/unknown.
    - output valid JSON only.
- `kanban_api/app/routes_ai.py`
  - FastAPI AI routes.
  - `/ai/generate-resume` creates tailored Markdown.
  - supports Ollama or OpenAI-compatible provider.
- `kanban_api/app/routes_resumes.py`
  - stores generated resume versions.
  - exports PDF/DOCX through Pandoc.
- Frontend has a Kanban/job-application workflow and resume generation UI.

Problems:

- No crawler or LinkedIn integration.
- Multiple app paths exist: `backend`, `frontend`, `kanban_api`, `kanban-board`. Architecture is messy.
- Tailoring prompt is useful but too loose for strict evidence checking.
- Some generation path returns Markdown directly without schema validation.
- No Singapore-specific CV style, work eligibility fields, location filter, or portal adapter.
- No bullet-level traceability back to candidate facts.

Conclusion:

resume-ai is a better product/workflow reference than AIHawk. Good concepts to reuse: JD + profile input, structured JSON, Markdown/Pandoc export, resume version history. Still needs a custom crawler and stronger guardrails.

## Recommended Framework

Build a lightweight file-first framework. Not a full app.

User flow:

1. User keeps one reusable candidate facts file.
2. User pastes one LinkedIn job URL into an input file or small local HTML form.
3. Tool opens/extracts that LinkedIn job page.
4. Tool generates a tailored CV for that exact company/role.
5. Output file name uses company + role, for example `CV_Grab_Senior_Backend_Engineer.md`.

No Kanban board, no heavy dashboard, no full product UI for MVP.

Important clarification:

- "Normalize" does not mean make one generic JD or one generic CV.
- It means convert each LinkedIn/company job post into the same internal shape so the system can compare, score, and tailor reliably.
- Each role at each company gets its own record.
- Each generated CV is tied to exactly one target job record.

Example:

- `linkedin: Grab - Senior Backend Engineer - Singapore` -> one normalized job record -> one tailored CV.
- `linkedin: Stripe - Backend Engineer - Singapore` -> separate normalized job record -> separate tailored CV.
- Same candidate facts, different JD emphasis, different bullets/order/keywords.

### 1. LinkedIn URL Input

Purpose: accept one LinkedIn job URL and collect that one JD.

Input options:

- File input: edit `research/templates/linkedin-url-input.template.json`.
- Web input: open `research/templates/user-input-form.template.html`, paste LinkedIn URL, candidate facts path, and output options.

Recommended extraction mode:

- User logs into LinkedIn manually in browser.
- Tool uses browser session/local profile to open the URL.
- Tool extracts title, company, location, and JD text.
- Tool does not store LinkedIn password.

Fallback:

- If LinkedIn blocks extraction, user pastes raw JD into `target-job.template.md`.

Normalized job schema for one role at one company:

```json
{
  "source": "linkedin",
  "url": "",
  "title": "",
  "company": "",
  "location": "",
  "country": "Singapore",
  "employment_type": "",
  "seniority": "",
  "description_raw": "",
  "responsibilities": [],
  "required_skills": [],
  "preferred_skills": [],
  "keywords": [],
  "salary": "",
  "work_arrangement": "",
  "posted_at": "",
  "collected_at": ""
}
```

This is still role-specific. Normalization only makes the fields predictable. It does not remove company/job uniqueness.

Implementation note:

- Prefer Playwright over Selenium for new work.
- Use deterministic DOM extraction first.
- Use LLM only after raw JD text is collected.

### 2. Candidate Fact Store

Purpose: enforce "information provided by me only".

Candidate data should be structured, not just one resume blob.

Suggested schema:

```json
{
  "profile": {
    "name": "",
    "location": "",
    "email": "",
    "phone": "",
    "linkedin": "",
    "github": "",
    "work_authorization": ""
  },
  "experience": [
    {
      "company": "",
      "title": "",
      "location": "",
      "start": "",
      "end": "",
      "facts": [
        {
          "id": "exp1-f1",
          "text": "Built X using Y for Z users.",
          "skills": ["Python", "AWS"],
          "metrics": ["Z users"],
          "evidence_level": "user_provided"
        }
      ]
    }
  ],
  "projects": [],
  "education": [],
  "certifications": [],
  "skills": []
}
```

Rule:

- Every generated CV bullet must cite one or more candidate fact IDs internally.
- If the JD asks for something missing, output a gap, not a fake bullet.
- Candidate facts are reusable across jobs; the selected facts, wording, order, and keywords change per target role.

Input template:

- JSON candidate profile/facts: `research/templates/candidate-facts.template.json`
- JSON LinkedIn URL input: `research/templates/linkedin-url-input.template.json`
- Markdown fallback target job/JD input: `research/templates/target-job.template.md`
- HTML single-page input form mock: `research/templates/user-input-form.template.html`

### 3. JD Analyzer

Purpose: turn a JD into selection criteria.

Outputs:

- required skills.
- preferred skills.
- responsibilities.
- role seniority.
- domain keywords.
- ATS keyword list.
- missing/weak candidate evidence.
- top candidate facts to emphasize.

Use structured output validation with Pydantic/Zod.

### 4. Bullet Generator

Purpose: produce strong CV bullets from candidate facts.

Rules:

- No new facts.
- No invented metrics.
- Can improve wording, action verbs, ordering, and relevance.
- Use STAR/CAR style where facts support it.
- If a metric is absent, do not invent one.
- Keep bullets concise.

Bullet output schema:

```json
{
  "bullet": "",
  "source_fact_ids": ["exp1-f1"],
  "matched_jd_keywords": ["Python", "AWS"],
  "confidence": "high",
  "needs_user_input": false
}
```

### 5. CV Composer

Purpose: assemble final CV for target job.

Inputs:

- normalized JD for one specific role/company.
- candidate facts.
- selected/generated bullets.
- target CV format.

Singapore-friendly default:

- 1-2 pages.
- no photo.
- no NRIC/passport number.
- no date of birth.
- no marital status.
- location can be "Singapore" or current city.
- include work authorization only if useful and user provided.
- clear sections:
  - header.
  - summary.
  - core skills.
  - experience.
  - projects.
  - education/certifications.

Output formats:

- `outputs/CV_<company>_<role>.md` for review.
- `outputs/CV_<company>_<role>.docx` for applications.
- `outputs/CV_<company>_<role>.pdf` for sharing.
- optional JSON Resume for structured storage.

### 6. Minimal Input Place

No app needed. Pick one:

- File-first: user edits JSON/Markdown templates, then runs one command.
- Tiny local web form: static HTML page collects LinkedIn URL and candidate file path, then calls a local script/server later.

Suggested command shape:

```bash
jobtrack generate --input inputs/linkedin-job.json --candidate inputs/candidate-facts.json
```

Expected outputs:

```text
outputs/
  CV_Grab_Senior_Backend_Engineer.md
  CV_Grab_Senior_Backend_Engineer.docx
  CV_Grab_Senior_Backend_Engineer.pdf
  Grab_Senior_Backend_Engineer_jd_analysis.json
  Grab_Senior_Backend_Engineer_gap_report.md
```

## MVP Plan

Phase 1: File input + manual JD fallback

- User fills `candidate-facts.template.json`.
- User fills `linkedin-url-input.template.json` with one LinkedIn job URL.
- If extraction fails, user fills `target-job.template.md` with raw JD.
- System extracts JD bullets/keywords.
- System maps JD to candidate facts.
- System asks for missing facts where needed.
- System generates `CV_<company>_<role>.md`.
- Export `CV_<company>_<role>.docx` and `.pdf`.

Phase 2: LinkedIn URL extractor

- User pastes LinkedIn URL only.
- Playwright opens URL using logged-in browser session/local profile.
- Extract title/company/location/JD.
- Save normalized JD and generate CV.

Phase 3: Singapore-specific polish

- Detect Singapore location/hybrid/remote/on-site.
- Include work authorization only if user provided it.
- Use Singapore CV defaults: no photo, no NRIC, no DOB, no marital status.
- Keep output 1-2 pages.

Phase 4: Quality guardrails

- Fact ID traceability for every bullet.
- "unsupported claim" detector.
- ATS keyword coverage score.
- JD-to-CV gap report.
- user approval before final export.

## Suggested Tech Stack

Recommended:

- Python CLI first.
- Playwright for browser/JD capture.
- Pydantic for JD/CV schemas.
- Local files for storage.
- Markdown as canonical generated CV format.
- Pandoc for DOCX/PDF export.
- OpenAI-compatible LLM interface, with local model option later.

Why Python-first:

- Better browser automation ecosystem for this use case.
- Easier structured extraction with Pydantic.
- Easier document/conversion pipeline.
- Existing local repo appears Python-oriented.

Optional frontend:

- Static HTML input page only.
- Do not start with a complex multi-service setup like `resume-ai`.

## Risks

LinkedIn automation:

- LinkedIn actively changes DOM and can restrict automated scraping.
- Full auto-login and mass crawling are high risk.
- Safer MVP is user-assisted collection: user logs in, opens job, tool extracts visible JD.

Hallucination:

- Main product risk.
- Must enforce fact IDs and unsupported-claim checks.

CV quality:

- Generic LLM resume prompts produce bland bullets.
- Need JD-specific keyword extraction and candidate-fact mapping before writing.

Architecture creep:

- `resume-ai` shows the danger: duplicated backends/frontends and mixed experiments.
- Keep MVP narrow: URL in, CV file out.

## Final Recommendation

Build a custom framework.

Use references this way:

- From AIHawk:
  - browser page capture idea.
  - job URL to JD extraction flow.
  - styled PDF generation concept.
- From resume-ai:
  - resume generation API concept.
  - "do not fabricate" prompt rules.
  - Markdown/Pandoc export.
  - job tracking / resume versioning concept.

Do not fork either repo as-is.

Best first deliverable:

- `jobtrack` CLI that accepts:
  - one LinkedIn URL input file.
  - candidate facts JSON.
- outputs:
  - `jd_analysis.json`
  - `CV_<company>_<role>.md`
  - `CV_<company>_<role>.docx`
  - `gap_report.md`

This gives the core value before dealing with brittle LinkedIn crawling.
