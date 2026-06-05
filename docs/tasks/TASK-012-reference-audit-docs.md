# TASK-012: Reference Audit and Usage Docs

Status: planned

Sprint: 06

Owner role: architect

## Objective

Document borrowed ideas/code and final usage flow.

## Inputs

- AIHawk reference clone.
- resume-ai reference clone.
- implemented code.
- `docs/implementation-notes.md`

## Owned Files

- `docs/reference-audit.md`
- `docs/usage.md`
- `README.md`

## Forbidden Files

- production modules unless explicitly assigned.

## Steps

1. List borrowed code, if any.
2. List borrowed concepts.
3. Check license compatibility.
4. Write setup and usage docs.
5. Include LinkedIn extraction fallback.

## Verification

```bash
rtk rg -n "AIHawk|resume-ai|license|LinkedIn|CV_" docs README.md
```

## Done When

- copied code is attributed or removed.
- usage docs explain URL-in/CV-out.
- limitations are explicit.

## Implementation Notes

Append entry to `docs/implementation-notes.md`.

