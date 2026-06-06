from __future__ import annotations

import json
from pathlib import Path

from pydantic import ValidationError

from jobtrack.manual_jd import load_manual_jd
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
    return load_manual_jd(path)


def load_job_input(path: str | Path) -> LinkedInJobInput | NormalizedJob:
    input_path = Path(path)
    suffix = input_path.suffix.lower()
    if suffix == ".json":
        return load_linkedin_job_input(input_path)
    if suffix == ".md":
        return load_target_job_markdown(input_path)
    raise ValueError(f"unsupported input file type: {input_path.suffix}")

def format_validation_error(error: ValidationError) -> str:
    return error.json(indent=2, include_url=False)
