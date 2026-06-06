from pathlib import Path

from click.testing import CliRunner

from jobtrack.cli import cli
from jobtrack.fact_matcher import match_candidate_facts
from jobtrack.gap_report import build_gap_report, render_gap_report_markdown
from jobtrack.loaders import load_candidate_facts
from jobtrack.schemas import JDAnalysis


def test_gap_report_lists_missing_requirements() -> None:
    analysis = JDAnalysis.model_validate(
        {
            "title": "Analytics Engineer",
            "company": "Example Co",
            "required_skills": ["Python", "Airflow"],
            "preferred_skills": ["dbt"],
            "responsibilities": ["Automate recurring reporting."],
            "keywords": ["Python", "Airflow", "dbt"],
        }
    )
    candidate = load_candidate_facts("tests/fixtures/candidate-facts.json")

    match_result = match_candidate_facts(analysis, candidate)
    report = build_gap_report(analysis, match_result)
    markdown = render_gap_report_markdown(report)

    statuses = {item.requirement: item.status for item in report.items}

    assert statuses["Python"] == "matched"
    assert statuses["Airflow"] == "gap"
    assert "No supporting candidate fact ID matched this JD requirement." in markdown
    assert "[required_skill] Airflow" in markdown


def test_analyze_command_prints_structured_output_and_can_write_files(tmp_path: Path) -> None:
    runner = CliRunner()

    result = runner.invoke(
        cli,
        [
            "analyze",
            "--job",
            "tests/fixtures/target-job.md",
            "--candidate",
            "tests/fixtures/candidate-facts.json",
            "--write",
            "--output-dir",
            str(tmp_path),
        ],
    )

    assert result.exit_code == 0
    assert "analysis=" in result.output
    assert '"required_skills"' in result.output
    assert "fact_match=" in result.output
    assert "gap_report=" in result.output
    assert "wrote_analysis=" in result.output
    assert "wrote_gap_report=" in result.output
    assert (
        tmp_path / "Acme_FinTech_Senior_Data_Analyst_jd_analysis.json"
    ).exists()
    assert (
        tmp_path / "Acme_FinTech_Senior_Data_Analyst_gap_report.md"
    ).exists()
