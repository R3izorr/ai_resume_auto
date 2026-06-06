from __future__ import annotations

from pathlib import Path

import click
from pydantic import ValidationError

from jobtrack.file_naming import planned_output_paths
from jobtrack.fact_matcher import match_candidate_facts
from jobtrack.gap_report import build_gap_report, render_gap_report_markdown
from jobtrack.jd_analyzer import analyze_job_description
from jobtrack.linkedin_extractor import LinkedInExtractionError, extract_linkedin_job
from jobtrack.loaders import (
    format_validation_error,
    load_candidate_facts,
    load_job_input,
    load_linkedin_job_input,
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


@cli.command()
@click.option(
    "--input",
    "input_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--html",
    "html_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
def extract(input_path: Path, html_path: Path | None) -> None:
    """Extract a normalized job from LinkedIn input JSON or manual markdown."""
    try:
        normalized_job = _load_extracted_job(input_path, html_path)
    except ValidationError as error:
        raise click.ClickException(format_validation_error(error)) from error
    except (LinkedInExtractionError, OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    _print_normalized_job(normalized_job)


@cli.command()
@click.option(
    "--job",
    "job_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--candidate",
    "candidate_path",
    required=True,
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option(
    "--html",
    "html_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
)
@click.option("--write/--no-write", default=False, show_default=True)
@click.option(
    "--output-dir",
    "output_dir",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
)
def analyze(
    job_path: Path,
    candidate_path: Path,
    html_path: Path | None,
    write: bool,
    output_dir: Path | None,
) -> None:
    """Analyze a normalized JD and map it to candidate fact IDs."""
    try:
        candidate = load_candidate_facts(candidate_path)
        normalized_job = _load_extracted_job(job_path, html_path)
        analysis = analyze_job_description(normalized_job)
        match_result = match_candidate_facts(analysis, candidate)
        gap_report = build_gap_report(analysis, match_result)
    except ValidationError as error:
        raise click.ClickException(format_validation_error(error)) from error
    except (LinkedInExtractionError, OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    click.echo("analysis=")
    click.echo(analysis.model_dump_json(indent=2))
    click.echo("fact_match=")
    click.echo(match_result.model_dump_json(indent=2))
    click.echo("gap_report=")
    click.echo(render_gap_report_markdown(gap_report).rstrip())

    if write:
        plans = planned_output_paths(
            output_dir=output_dir or "outputs",
            company=analysis.company,
            role=analysis.title,
        )
        analysis_path = plans["jd_analysis"]
        gap_report_path = plans["gap_report"]
        analysis_path.parent.mkdir(parents=True, exist_ok=True)
        analysis_path.write_text(analysis.model_dump_json(indent=2) + "\n", encoding="utf-8")
        gap_report_path.write_text(render_gap_report_markdown(gap_report), encoding="utf-8")
        click.echo(f"wrote_analysis={analysis_path}")
        click.echo(f"wrote_gap_report={gap_report_path}")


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


def _load_extracted_job(input_path: Path, html_path: Path | None) -> NormalizedJob:
    if input_path.suffix.lower() == ".md":
        if html_path is not None:
            raise click.ClickException("--html cannot be used with markdown manual fallback input")
        loaded = load_job_input(input_path)
        assert isinstance(loaded, NormalizedJob)
        return loaded

    job_input = load_linkedin_job_input(input_path)
    return extract_linkedin_job(job_input, html_path=html_path)


def _print_normalized_job(job: NormalizedJob) -> None:
    preview = _jd_preview(job.description)

    click.echo(f"source={job.source}")
    click.echo(f"url={job.url or ''}")
    click.echo(f"company={job.company}")
    click.echo(f"role={job.title}")
    click.echo(f"location={job.location}")
    click.echo(f"work_arrangement={job.work_arrangement}")
    click.echo(f"employment_type={job.employment_type}")
    click.echo(f"seniority={job.seniority}")
    click.echo(f"salary={job.salary}")
    click.echo(f"collected_date={job.collected_date}")
    click.echo(f"jd_length={len(job.description)}")
    click.echo(f"jd_preview={preview}")


def _jd_preview(description: str, limit: int = 120) -> str:
    collapsed = " ".join(description.split())
    if len(collapsed) <= limit:
        return collapsed
    return collapsed[: limit - 3].rstrip() + "..."


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
