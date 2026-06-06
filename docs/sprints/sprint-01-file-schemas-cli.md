# Sprint 01: File Schemas and CLI Skeleton

Status: planned

## Objective

Create the minimum CLI and file contracts for URL-in/CV-out.

## Deliverables

- Python package scaffold.
- candidate facts schema.
- LinkedIn URL input schema.
- output naming helper.
- CLI command skeleton.
- fixture-based smoke tests.

## Tasks

- `TASK-001-project-scaffold.md`
- `TASK-002-schemas-loaders.md`
- `TASK-003-file-naming-cli.md`

## Acceptance Criteria

- `jobtrack generate --input ... --candidate ...` parses inputs.
- invalid input gives clear validation errors.
- output basename becomes `CV_<company>_<role>` after job metadata exists.
- tests run with `rtk proxy env PYTHONPATH=src PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 pytest -q`.
