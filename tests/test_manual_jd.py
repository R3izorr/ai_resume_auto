from pathlib import Path

import pytest

from jobtrack.manual_jd import load_manual_jd, parse_manual_jd


FIXTURES = Path(__file__).parent / "fixtures"


def test_manual_jd_fixture_loads_normalized_job() -> None:
    job = load_manual_jd(FIXTURES / "target-job.md")

    assert job.source == "manual_markdown"
    assert str(job.url) == "https://www.linkedin.com/jobs/view/1234567890/"
    assert job.company == "Acme FinTech"
    assert job.title == "Senior Data Analyst"
    assert job.location == "Singapore"
    assert job.work_arrangement == "Hybrid"
    assert job.employment_type == "Full-time"
    assert job.seniority == "Senior"
    assert job.salary == "SGD 6,500 - 8,500"
    assert job.collected_date == "2026-06-06"
    assert "Own dashboard development" in job.description
    assert "metrics-driven storytelling" in job.user_notes


def test_manual_jd_requires_raw_job_description_block() -> None:
    with pytest.raises(ValueError) as error:
        parse_manual_jd(
            """# Target Job Input

## Job Identity

- Source: LinkedIn
- URL: https://www.linkedin.com/jobs/view/1234567890/
- Company: Acme FinTech
- Role title: Senior Data Analyst
"""
        )

    assert "missing raw job description fenced block" in str(error.value)
