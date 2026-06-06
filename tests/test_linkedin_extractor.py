from pathlib import Path

from click.testing import CliRunner
import pytest

from jobtrack.cli import cli
from jobtrack.linkedin_extractor import (
    LinkedInExtractionError,
    extract_linkedin_job,
    extract_linkedin_job_from_url,
)
from jobtrack.loaders import load_linkedin_job_input


FIXTURES = Path(__file__).parent / "fixtures"


def test_linkedin_fixture_html_extracts_normalized_job() -> None:
    job_input = load_linkedin_job_input(FIXTURES / "linkedin-job.json")

    job = extract_linkedin_job(
        job_input,
        html_path=FIXTURES / "linkedin_job_page.html",
    )

    assert job.source == "linkedin"
    assert str(job.url) == "https://www.linkedin.com/jobs/view/1234567890/"
    assert job.company == "Acme FinTech"
    assert job.title == "Senior Data Analyst"
    assert job.location == "Singapore"
    assert "Own dashboard development" in job.description
    assert "Work with product and business teams to define measurement plans." in job.description
    assert (
        "Experience with Tableau, Python, and stakeholder communication is required."
        in job.description
    )
    assert "Ignore hidden bait text" not in job.description
    assert "console.log" not in job.description


def test_live_linkedin_extraction_points_to_manual_fallback_without_profile() -> None:
    job_input = load_linkedin_job_input(FIXTURES / "linkedin-job.json")
    job_input.browser.profile_path = ""

    with pytest.raises(LinkedInExtractionError) as error:
        extract_linkedin_job_from_url(job_input)

    assert "browser.profile_path is required" in str(error.value)
    assert "Use manual JD fallback: tests/fixtures/target-job.md" in str(error.value)


def test_extract_command_prints_normalized_job_summary() -> None:
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "extract",
            "--input",
            str(FIXTURES / "linkedin-job.json"),
            "--html",
            str(FIXTURES / "linkedin_job_page.html"),
        ],
    )

    assert result.exit_code == 0
    assert "source=linkedin" in result.output
    assert "company=Acme FinTech" in result.output
    assert "role=Senior Data Analyst" in result.output
    assert "location=Singapore" in result.output
    assert "jd_length=" in result.output
    assert "jd_preview=Own dashboard development" in result.output
