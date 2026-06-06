# Task Harness Template

Copy this for new task files.

## Task

ID:

Title:

Sprint:

Owner role:

## Objective

## Inputs

- `docs/plan.md`
- `docs/agent-harness.md`
- `docs/implementation-notes.md`

## Owned Files

- 

## Forbidden Files

- unrelated files.

## Steps

1. 

## Verification

```bash
rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q
```

## Done When

- 

## Implementation Notes

Keep `docs/implementation-notes.md` updated while implementing this task.

Required content:

- decisions made that were not in the spec.
- changes from the original plan.
- tradeoffs accepted.
- blockers.
- failed commands.
- passing verification commands.
- follow-up notes for the next agent.

Do not wait until the end to reconstruct notes.
