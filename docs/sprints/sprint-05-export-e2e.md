# Sprint 05: Export and E2E

Status: planned

## Objective

Export Markdown CV to DOCX/PDF and verify full flow.

## Deliverables

- Pandoc exporter.
- E2E fixture.
- stable output directory layout.
- verification commands.

## Tasks

- `TASK-010-exporters.md`
- `TASK-011-e2e-harness.md`

## Acceptance Criteria

- Markdown output always generated.
- DOCX/PDF generated when Pandoc is available.
- Pandoc absence is a clear warning, not a silent failure.
- E2E fixture proves URL/manual input to CV output.

