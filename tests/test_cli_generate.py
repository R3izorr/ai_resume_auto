from pathlib import Path

from click.testing import CliRunner

from jobtrack.cli import cli


FIXTURES = Path(__file__).parent / "fixtures"


def test_generate_prints_planned_outputs() -> None:
    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "generate",
            "--input",
            str(FIXTURES / "linkedin-job.json"),
            "--candidate",
            str(FIXTURES / "candidate-facts.json"),
        ],
    )

    assert result.exit_code == 0
    assert "candidate_profile=Alex Tan" in result.output
    assert "company=Acme FinTech" in result.output
    assert "role=Senior Data Analyst" in result.output
    assert "md=outputs/CV_Acme_FinTech_Senior_Data_Analyst.md" in result.output
    assert "docx=outputs/CV_Acme_FinTech_Senior_Data_Analyst.docx" in result.output
    assert "pdf=outputs/CV_Acme_FinTech_Senior_Data_Analyst.pdf" in result.output
    assert (
        "jd_analysis=outputs/Acme_FinTech_Senior_Data_Analyst_jd_analysis.json"
        in result.output
    )
    assert (
        "gap_report=outputs/Acme_FinTech_Senior_Data_Analyst_gap_report.md"
        in result.output
    )


def test_generate_requires_job_metadata_for_linkedin_input(tmp_path: Path) -> None:
    runner = CliRunner()
    temp_input = tmp_path / "linkedin-missing-metadata.json"
    temp_input.write_text(
        (
            '{"source":"linkedin","url":"https://www.linkedin.com/jobs/view/1234567890/"}'
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        cli,
        [
            "generate",
            "--input",
            str(temp_input),
            "--candidate",
            str(FIXTURES / "candidate-facts.json"),
        ],
    )

    assert result.exit_code != 0
    assert "company and role_title" in result.output
