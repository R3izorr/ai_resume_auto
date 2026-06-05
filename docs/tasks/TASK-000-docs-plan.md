# TASK-000: Development Docs and Harness

Status: in-progress

Sprint: 00

Owner role: architect

## Objective

Create planning docs, sprint split, subagent harness, and implementation notes protocol.

## Inputs

- `research/jd-cv-framework-research.md`
- `research/templates/*.template.*`
- user requirement: no full app, LinkedIn URL input, generate `CV_<company>_<role>`.
- reference repos:
  - `/tmp/Jobs_Applier_AI_Agent_AIHawk`
  - `/tmp/resume-ai`

## Owned Files

- `docs/**`

## Forbidden Files

- `src/**`
- `tests/**`
- unrelated deleted files in current worktree.

## Steps

1. Define source-of-truth plan.
2. Define sprint sequence.
3. Define subagent roles and handoff protocol.
4. Define reusable task harness.
5. Add implementation notes protocol and first entry.

## Verification

```bash
rtk rg --files docs
rtk rg -n "CV_<company>_<role>|implementation-notes|subagent|Sprint" docs
```

## Done When

- `docs/plan.md` exists.
- `docs/agent-harness.md` exists.
- `docs/implementation-notes.md` exists.
- sprint files exist.
- task harness files exist.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.

