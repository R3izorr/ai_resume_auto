from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
import re

import click
from pydantic import ValidationError

from jobtrack import exporters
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
from jobtrack.schemas import CandidateFacts, FactMatchResult, LinkedInJobInput, NormalizedJob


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
@click.option(
    "--output-dir",
    "output_dir",
    type=click.Path(file_okay=False, dir_okay=True, path_type=Path),
)
@click.option(
    "--formats",
    "formats_csv",
    help="Comma-separated export formats. Markdown is always written.",
)
def compose(
    job_path: Path,
    candidate_path: Path,
    html_path: Path | None,
    output_dir: Path | None,
    formats_csv: str | None,
) -> None:
    """Compose a fact-backed CV markdown file and optional exports."""
    try:
        candidate = load_candidate_facts(candidate_path)
        normalized_job, default_output_dir, default_formats = _load_compose_context(
            job_path,
            html_path,
        )
        analysis = analyze_job_description(normalized_job)
        match_result = match_candidate_facts(analysis, candidate)
        gap_report = build_gap_report(analysis, match_result)
        formats = _resolve_requested_formats(formats_csv, default_formats)
        plans = planned_output_paths(
            output_dir=output_dir or default_output_dir,
            company=analysis.company,
            role=analysis.title,
            formats=formats,
        )
        markdown = _compose_cv_markdown(candidate, match_result)
        _validate_generated_markdown(markdown, candidate)
    except ValidationError as error:
        raise click.ClickException(format_validation_error(error)) from error
    except (LinkedInExtractionError, OSError, ValueError) as error:
        raise click.ClickException(str(error)) from error

    analysis_path = plans["jd_analysis"]
    gap_report_path = plans["gap_report"]
    analysis_path.parent.mkdir(parents=True, exist_ok=True)
    analysis_path.write_text(analysis.model_dump_json(indent=2) + "\n", encoding="utf-8")
    gap_report_path.write_text(render_gap_report_markdown(gap_report), encoding="utf-8")

    export_summary = exporters.export_cv(markdown, plans, formats=formats)

    click.echo(f"wrote_analysis={analysis_path}")
    click.echo(f"wrote_gap_report={gap_report_path}")
    for file_format in _ordered_output_formats(formats):
        result = export_summary.results.get(file_format)
        if result is None:
            continue
        click.echo(f"{result.status}_{file_format}={result.path}")
        if result.message:
            click.echo(f"{file_format}_message={result.message}")
    for warning in export_summary.warnings:
        click.echo(f"warning={warning}")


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


def _load_compose_context(
    job_path: Path,
    html_path: Path | None,
) -> tuple[NormalizedJob, str, list[str]]:
    if job_path.suffix.lower() == ".md":
        if html_path is not None:
            raise click.ClickException("--html cannot be used with markdown manual fallback input")
        loaded = load_job_input(job_path)
        assert isinstance(loaded, NormalizedJob)
        return loaded, "outputs", ["md", "docx", "pdf"]

    job_input = load_linkedin_job_input(job_path)
    normalized_job = extract_linkedin_job(job_input, html_path=html_path)
    return normalized_job, job_input.output_dir, list(job_input.formats)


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


def _resolve_requested_formats(
    formats_csv: str | None,
    default_formats: Sequence[str],
) -> list[str]:
    requested = list(default_formats)
    if formats_csv is not None:
        requested = [item.strip().lower() for item in formats_csv.split(",") if item.strip()]
    normalized = ["md"]
    for file_format in requested:
        if file_format == "md" or file_format in normalized:
            continue
        normalized.append(file_format)
    return normalized


def _ordered_output_formats(formats: Sequence[str]) -> list[str]:
    ordered = ["md"]
    for file_format in formats:
        if file_format == "md" or file_format in ordered:
            continue
        ordered.append(file_format)
    return ordered


def _compose_cv_markdown(
    candidate: CandidateFacts,
    match_result: FactMatchResult,
) -> str:
    selected_fact_ids = _selected_fact_ids(candidate, match_result)
    summary_bullets = _summary_bullets(candidate, selected_fact_ids)
    evidenced_skills = _evidenced_skills(candidate, selected_fact_ids)

    lines = [f"# {candidate.profile.name}"]

    contact_line = " | ".join(
        part
        for part in [
            candidate.profile.location,
            candidate.profile.email,
            candidate.profile.phone,
            candidate.profile.linkedin,
            candidate.profile.github,
            candidate.profile.portfolio,
        ]
        if part
    )
    if contact_line:
        lines.extend(["", contact_line])
    if candidate.profile.work_authorization:
        lines.append(f"Work authorization: {candidate.profile.work_authorization}")

    if summary_bullets:
        lines.extend(["", "## Summary", ""])
        lines.extend(f"- {bullet}" for bullet in summary_bullets)

    if evidenced_skills:
        lines.extend(["", "## Skills", "", ", ".join(evidenced_skills)])

    lines.extend(_experience_section(candidate, selected_fact_ids))
    lines.extend(_project_section(candidate, selected_fact_ids))
    lines.extend(_education_section(candidate))
    lines.extend(_certification_section(candidate))

    return "\n".join(lines).strip() + "\n"


def _selected_fact_ids(
    candidate: CandidateFacts,
    match_result: FactMatchResult,
) -> set[str]:
    selected = set(match_result.matched_fact_ids)
    if selected:
        return selected
    return {
        fact_id
        for fact_id in (
            [fact.id for fact in candidate.summary_facts]
            + [fact.id for entry in candidate.experience for fact in entry.facts]
            + [fact.id for project in candidate.projects for fact in project.facts]
        )
    }


def _summary_bullets(candidate: CandidateFacts, selected_fact_ids: set[str]) -> list[str]:
    bullets = [
        _sentence(fact.text)
        for fact in candidate.summary_facts
        if fact.id in selected_fact_ids
    ]
    if bullets:
        return bullets[:3]

    experience_bullets = [
        _fact_bullet_text(fact.text, fact.metrics)
        for entry in candidate.experience
        for fact in entry.facts
        if fact.id in selected_fact_ids
    ]
    return experience_bullets[:2]


def _evidenced_skills(candidate: CandidateFacts, selected_fact_ids: set[str]) -> list[str]:
    skills: list[str] = []

    for fact in candidate.summary_facts:
        if fact.id in selected_fact_ids:
            skills.extend(fact.skills)
    for entry in candidate.experience:
        for fact in entry.facts:
            if fact.id in selected_fact_ids:
                skills.extend(fact.skills)
    for project in candidate.projects:
        for fact in project.facts:
            if fact.id in selected_fact_ids:
                skills.extend(fact.skills)

    return _ordered_unique(skills)


def _experience_section(candidate: CandidateFacts, selected_fact_ids: set[str]) -> list[str]:
    lines: list[str] = []
    wrote_heading = False

    for entry in candidate.experience:
        bullets = [
            _fact_bullet_text(fact.text, fact.metrics)
            for fact in entry.facts
            if fact.id in selected_fact_ids
        ]
        if not bullets:
            continue
        if not wrote_heading:
            lines.extend(["", "## Experience", ""])
            wrote_heading = True
        lines.append(f"### {entry.title} | {entry.company}")
        meta_parts = [entry.location, _date_range(entry.start, entry.end)]
        meta_line = " | ".join(part for part in meta_parts if part)
        if meta_line:
            lines.append(meta_line)
        lines.append("")
        lines.extend(f"- {bullet}" for bullet in bullets)
        lines.append("")

    return _trim_trailing_blank_lines(lines)


def _project_section(candidate: CandidateFacts, selected_fact_ids: set[str]) -> list[str]:
    lines: list[str] = []
    wrote_heading = False

    for project in candidate.projects:
        bullets = [
            _fact_bullet_text(fact.text, fact.metrics)
            for fact in project.facts
            if fact.id in selected_fact_ids
        ]
        if not bullets:
            continue
        if not wrote_heading:
            lines.extend(["", "## Projects", ""])
            wrote_heading = True
        heading = project.name
        if project.role:
            heading = f"{heading} | {project.role}"
        lines.append(f"### {heading}")
        if project.url:
            lines.append(project.url)
        lines.append("")
        lines.extend(f"- {bullet}" for bullet in bullets)
        lines.append("")

    return _trim_trailing_blank_lines(lines)


def _education_section(candidate: CandidateFacts) -> list[str]:
    if not candidate.education:
        return []

    lines = ["", "## Education", ""]
    for entry in candidate.education:
        heading_parts = [entry.degree, entry.field_of_study, entry.institution]
        heading = ", ".join(part for part in heading_parts if part)
        if not heading:
            heading = entry.institution
        lines.append(f"- {heading}")
        date_range = _date_range(entry.start, entry.end)
        if date_range:
            lines.append(f"  - {date_range}")
        for note in entry.notes:
            lines.append(f"  - {note}")
    return lines


def _certification_section(candidate: CandidateFacts) -> list[str]:
    if not candidate.certifications:
        return []

    lines = ["", "## Certifications", ""]
    for entry in candidate.certifications:
        parts = [entry.name]
        if entry.issuer:
            parts.append(entry.issuer)
        if entry.issued:
            parts.append(entry.issued)
        lines.append(f"- {' | '.join(parts)}")
    return lines


def _validate_generated_markdown(markdown: str, candidate: CandidateFacts) -> None:
    lowered = markdown.lower()
    disallowed = [
        phrase
        for phrase in candidate.constraints.do_not_claim
        if phrase and phrase.lower() in lowered
    ]
    if disallowed:
        raise ValueError(
            "generated markdown contains disallowed claims: " + ", ".join(disallowed)
        )


def _fact_bullet_text(text: str, metrics: Sequence[str]) -> str:
    parts = [_sentence(text)]
    if metrics:
        parts.extend(_sentence(metric) for metric in metrics if metric)
    return " ".join(part for part in parts if part).strip()


def _sentence(value: str) -> str:
    cleaned = re.sub(r"\s+", " ", value).strip()
    if not cleaned:
        return ""
    if cleaned[-1] in ".!?":
        return cleaned
    return cleaned + "."


def _date_range(start: str, end: str) -> str:
    if start and end:
        return f"{start} - {end}"
    return start or end


def _ordered_unique(values: Sequence[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        ordered.append(value)
    return ordered


def _trim_trailing_blank_lines(lines: Sequence[str]) -> list[str]:
    trimmed = list(lines)
    while trimmed and not trimmed[-1]:
        trimmed.pop()
    return trimmed


def main() -> None:
    cli()


if __name__ == "__main__":
    main()
