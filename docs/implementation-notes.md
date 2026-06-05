# Implementation Notes

Purpose:

- Keep a running record of decisions, changes from plan, tradeoffs, blockers, and verification.
- Update this file during every implementation task.
- This follows the requested pattern: keep implementation notes while building, including decisions not in the spec and tradeoffs made.

## Protocol

Every task must append one entry.

Template:

```md
## YYYY-MM-DD - <task id> - <short title>

Agent:

- <main | subagent nickname/type>

Files touched:

- `<path>`

Decision:

- <what changed or what was decided>

Reason:

- <why>

Tradeoffs:

- <what was accepted or deferred>

Spec changes:

- <anything different from docs/plan.md>

Verification:

- `<command>` -> <pass/fail/not run>

Follow-up:

- <next task, blocker, or none>
```

## Log

## 2026-06-05 - PLAN-001 - Development docs created

Agent:

- main

Files touched:

- `docs/README.md`
- `docs/plan.md`
- `docs/agent-harness.md`
- `docs/implementation-notes.md`
- `docs/sprints/*.md`
- `docs/tasks/*.md`

Decision:

- Build this as a file-first CLI workflow: LinkedIn URL in, `CV_<company>_<role>` files out.
- Do not make a full app, Kanban board, or dashboard.

Reason:

- User asked for an input place/file flow, not an app.
- Fastest useful product is a CLI plus optional static HTML input template.

Tradeoffs:

- Local files first instead of database.
- Manual LinkedIn login/profile instead of storing credentials.
- Manual JD fallback if LinkedIn blocks extraction.

Spec changes:

- `resume-ai` is reference for prompts/export only, not app structure.
- `AIHawk` is reference for URL extraction flow only, not applying automation.

Verification:

- Docs created. No code tests yet.

Follow-up:

- Start Sprint 1 with schemas, loaders, file naming, and CLI skeleton.

## 2026-06-05 - PLAN-002 - Reference repo synthesis integrated

Agent:

- main
- subagent explorer for AIHawk
- subagent explorer for resume-ai
- subagent explorer for harness design

Files touched:

- `docs/plan.md`
- `docs/reference-borrow-notes.md`
- `docs/implementation-notes.md`

Decision:

- Borrow concepts only from AIHawk because AGPL-3.0 creates license risk for copied code.
- Use resume-ai prompt/export ideas, but not its app architecture.
- Add privacy, prompt injection, and license risks to plan.

Reason:

- The target tool is file-first and local, not a multi-service app.
- The safest fast path is to reuse ideas and rewrite small focused modules.

Tradeoffs:

- Slightly slower than copying code directly.
- Lower legal/architecture risk.

Spec changes:

- Added explicit no raw PII prompt logging rule.
- Added JD prompt-injection sanitation rule.
- Added safe Pandoc subprocess guidance.

Verification:

- Documentation-only change. No code tests.

Follow-up:

- Sprint 1 should create schemas/loaders and CLI skeleton.
