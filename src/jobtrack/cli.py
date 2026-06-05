from __future__ import annotations

from pathlib import Path

import click
from pydantic import ValidationError

from jobtrack.file_naming import planned_output_paths
from jobtrack.loaders import (
    format_validation_error,
    load_candidate_facts,
    load_job_input,
)
from jobtrack.schemas import LinkedInJobInput, NormalizedJob


@click.group()
def cli() -> None:
    """JobTrack file-first CLI."""


@cli.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--candidate",
    "candidate_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def generate(input_path: Path, candidate_path: Path) -> None:
    """Load validated inputs and print planned output paths."""
    try:
        candidate = load_candidate_facts(candidate_path)
        job_input = load_job_input(input_path)
    except ValidationError as error:
        raise click.ClickException(format_validation_error(error)) from error
    except (OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    company, role, output_dir, template, formats = _resolve_generation_plan(job_input)
    plans = planned_output_paths(
        output_dir=output_dir,
        company=company,
        role=role,
        formats=formats,
        template=template,
    )

    click.echo(f"candidate_profile={candidate.profile.name or 'unknown'}")
    click.echo(f"company={company}")
    click.echo(f"role={role}")
    click.echo("planned_outputs:")
    for key, path in plans.items():
        click.echo(f"{key}={path}")


def _resolve_generation_plan(
    job_input: LinkedInJobInput | NormalizedJob,
) -> tuple[str, str, str, str, list[str]]:
    if isinstance(job_input, LinkedInJobInput):
        if not job_input.company or not job_input.role_title:
            raise click.ClickException(
                "Sprint 01 planning needs company and role_title in the LinkedIn input "
                "or a markdown fallback input with job metadata."
            )
        return (
            job_input.company,
            job_input.role_title,
            job_input.output_dir,
            job_input.output_basename_template,
            list(job_input.formats),
        )

    return (
        job_input.company,
        job_input.title,
        "outputs",
        "CV_{company}_{role}",
        ["md", "docx", "pdf"],
    )


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
