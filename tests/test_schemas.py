from pathlib import Path
import json

import pytest
from pydantic import ValidationError

from jobtrack.loaders import (
    load_candidate_facts,
    load_linkedin_job_input,
    load_target_job_markdown,
)


FIXTURES = Path(__file__).parent / "fixtures"


def test_candidate_facts_fixture_loads() -> None:
    candidate = load_candidate_facts(FIXTURES / "candidate-facts.json")

    assert candidate.profile.name == "Alex Tan"
    assert candidate.experience[0].facts[0].id == "exp-1-fact-1"


def test_linkedin_job_fixture_loads() -> None:
    job_input = load_linkedin_job_input(FIXTURES / "linkedin-job.json")

    assert str(job_input.url) == "https://www.linkedin.com/jobs/view/1234567890/"
    assert job_input.company == "Acme FinTech"
    assert job_input.role_title == "Senior Data Analyst"


def test_target_job_markdown_loads() -> None:
    normalized_job = load_target_job_markdown(FIXTURES / "target-job.md")

    assert normalized_job.company == "Acme FinTech"
    assert normalized_job.title == "Senior Data Analyst"
    assert "Own dashboard development" in normalized_job.description


def test_experience_fact_id_is_required(tmp_path: Path) -> None:
    invalid_payload = {
        "profile": {"name": "Alex"},
        "summary_facts": [],
        "skills": {},
        "experience": [
            {
                "company": "Acme",
                "title": "Analyst",
                "facts": [{"text": "Missing id"}],
            }
        ],
        "projects": [],
        "education": [],
        "certifications": [],
        "constraints": {},
    }

    with pytest.raises(ValidationError) as error:
        load_candidate_facts(_write_temp_fixture(tmp_path, invalid_payload))

    assert "experience.0.facts.0.id" in str(error.value)


def test_output_template_requires_company_and_role_tokens(tmp_path: Path) -> None:
    invalid_payload = {
        "source": "linkedin",
        "url": "https://www.linkedin.com/jobs/view/1234567890/",
        "output_basename_template": "CV_only_{company}",
    }

    with pytest.raises(ValidationError) as error:
        load_linkedin_job_input(_write_temp_fixture(tmp_path, invalid_payload))

    assert "output_basename_template" in str(error.value)


def _write_temp_fixture(tmp_path: Path, payload: dict) -> Path:
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path
