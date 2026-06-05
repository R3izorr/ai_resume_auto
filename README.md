# ai_resume_auto

File-first planning repo for a LinkedIn job URL to tailored CV generator.

Goal:

- Input: one LinkedIn job URL and one candidate facts JSON file.
- Output:
  - `CV_<company>_<role>.md`
  - `CV_<company>_<role>.docx`
  - `CV_<company>_<role>.pdf`
  - JD analysis JSON.
  - gap report Markdown.

Read first:

1. `docs/plan.md`
2. `docs/agent-harness.md`
3. `docs/implementation-notes.md`
4. `research/jd-cv-framework-research.md`

Core rules:

- No full app for MVP.
- URL in, CV files out.
- Manual JD fallback if LinkedIn blocks extraction.
- Candidate-provided facts only.
- Every CV bullet must trace to candidate fact IDs internally.
- Unsupported requirements go to the gap report, not fake CV claims.

