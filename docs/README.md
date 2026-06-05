# JobTrack Development Docs

Read order for Codex CLI:

1. `docs/plan.md`
2. `docs/agent-harness.md`
3. `docs/implementation-notes.md`
4. Current sprint file in `docs/sprints/`
5. Task file in `docs/tasks/`

Core product shape:

- File-first tool, not a full app.
- Input: one LinkedIn job URL plus one candidate facts file.
- Output: `CV_<company>_<role>.md`, `.docx`, `.pdf`, plus analysis/gap files.
- Candidate facts are the only allowed source of candidate claims.

Reference docs:

- Research: `research/jd-cv-framework-research.md`
- Candidate input template: `research/templates/candidate-facts.template.json`
- LinkedIn URL input template: `research/templates/linkedin-url-input.template.json`
- Static input form template: `research/templates/user-input-form.template.html`

