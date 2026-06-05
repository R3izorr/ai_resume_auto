from __future__ import annotations

import json
from pathlib import Path
import re

from pydantic import ValidationError

from jobtrack.schemas import CandidateFacts, LinkedInJobInput, NormalizedJob


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _read_json(path: Path) -> object:
    return json.loads(_read_text(path))


def load_candidate_facts(path: str | Path) -> CandidateFacts:
    candidate_path = Path(path)
    return CandidateFacts.model_validate(_read_json(candidate_path))


def load_linkedin_job_input(path: str | Path) -> LinkedInJobInput:
    input_path = Path(path)
    return LinkedInJobInput.model_validate(_read_json(input_path))


def load_target_job_markdown(path: str | Path) -> NormalizedJob:
    markdown_path = Path(path)
    text = _read_text(markdown_path)
    metadata = _parse_job_identity(text)
    raw_jd = _extract_fenced_block(text, "## Raw Job Description")
    user_notes = _extract_fenced_block(text, "## User Notes")

    return NormalizedJob.model_validate(
        {
            "source": "manual_markdown",
            "title": metadata["title"],
            "company": metadata["company"],
            "location": metadata.get("location", ""),
            "description": raw_jd,
            "work_arrangement": metadata.get("work_arrangement", ""),
            "employment_type": metadata.get("employment_type", ""),
            "seniority": metadata.get("seniority", ""),
            "salary": metadata.get("salary", ""),
            "collected_date": metadata.get("collected_date", ""),
            "user_notes": user_notes,
        }
    )


def load_job_input(path: str | Path) -> LinkedInJobInput | NormalizedJob:
    input_path = Path(path)
    suffix = input_path.suffix.lower()
    if suffix == ".json":
        return load_linkedin_job_input(input_path)
    if suffix == ".md":
        return load_target_job_markdown(input_path)
    raise ValueError(f"unsupported input file type: {input_path.suffix}")


def _parse_job_identity(markdown: str) -> dict[str, str]:
    mapping = {
        "Company": "company",
        "Role title": "title",
        "Location": "location",
        "Work arrangement": "work_arrangement",
        "Employment type": "employment_type",
        "Seniority": "seniority",
        "Salary/range": "salary",
        "Collected date": "collected_date",
    }
    metadata: dict[str, str] = {}

    for line in markdown.splitlines():
        match = re.match(r"^- ([^:]+):\s*(.*)$", line)
        if not match:
            continue
        raw_key, value = match.groups()
        key = mapping.get(raw_key)
        if key:
            metadata[key] = value.strip()

    return metadata


def _extract_fenced_block(markdown: str, heading: str) -> str:
    pattern = re.compile(
        rf"{re.escape(heading)}\s+```(?:text)?\n(.*?)\n```",
        re.DOTALL,
    )
    match = pattern.search(markdown)
    return match.group(1).strip() if match else ""


def format_validation_error(error: ValidationError) -> str:
    return error.json(indent=2, include_url=False)
