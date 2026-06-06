from pathlib import Path

from click.testing import CliRunner

from jobtrack.cli import cli
from jobtrack.exporters import ExportResult


FIXTURES = Path(__file__).parent / "fixtures"


def test_compose_command_writes_markdown_analysis_and_gap_report(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr("jobtrack.exporters.pandoc_available", lambda: False)
    monkeypatch.setattr(
        "jobtrack.exporters.export_with_pandoc",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("should not run pandoc")),
    )

    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "compose",
            "--job",
            str(FIXTURES / "target-job.md"),
            "--candidate",
            str(FIXTURES / "candidate-facts.json"),
            "--output-dir",
            str(tmp_path),
            "--formats",
            "md,docx,pdf",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "wrote_analysis=" in result.output
    assert "wrote_gap_report=" in result.output
    assert "written_md=" in result.output
    assert "skipped_docx=" in result.output
    assert "skipped_pdf=" in result.output

    markdown_path = tmp_path / "CV_Acme_FinTech_Senior_Data_Analyst.md"
    analysis_path = tmp_path / "Acme_FinTech_Senior_Data_Analyst_jd_analysis.json"
    gap_report_path = tmp_path / "Acme_FinTech_Senior_Data_Analyst_gap_report.md"

    assert markdown_path.exists()
    assert analysis_path.exists()
    assert gap_report_path.exists()

    markdown = markdown_path.read_text(encoding="utf-8")
    assert "# Alex Tan" in markdown
    assert "## Experience" in markdown
    assert "Automated KPI reporting for weekly operations reviews." in markdown
    assert "Airflow" not in markdown
    assert "People management" not in markdown
    assert "AWS certifications" not in markdown

    analysis_json = analysis_path.read_text(encoding="utf-8")
    assert '"title": "Senior Data Analyst"' in analysis_json

    gap_report = gap_report_path.read_text(encoding="utf-8")
    assert "# Gap Report: Acme FinTech - Senior Data Analyst" in gap_report


def test_compose_command_can_write_docx_and_pdf_when_pandoc_is_available(monkeypatch, tmp_path: Path) -> None:
    def fake_export(markdown_path: Path, output_path: Path) -> ExportResult:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(f"rendered {output_path.suffix}", encoding="utf-8")
        return ExportResult(
            format=output_path.suffix.lstrip("."),
            path=output_path,
            status="written",
        )

    monkeypatch.setattr("jobtrack.exporters.pandoc_available", lambda: True)
    monkeypatch.setattr("jobtrack.exporters.export_with_pandoc", fake_export)

    runner = CliRunner()
    result = runner.invoke(
        cli,
        [
            "compose",
            "--job",
            str(FIXTURES / "target-job.md"),
            "--candidate",
            str(FIXTURES / "candidate-facts.json"),
            "--output-dir",
            str(tmp_path),
            "--formats",
            "md,docx,pdf",
        ],
    )

    assert result.exit_code == 0, result.output
    assert "written_docx=" in result.output
    assert "written_pdf=" in result.output
    assert (tmp_path / "CV_Acme_FinTech_Senior_Data_Analyst.md").exists()
    assert (tmp_path / "CV_Acme_FinTech_Senior_Data_Analyst.docx").exists()
    assert (tmp_path / "CV_Acme_FinTech_Senior_Data_Analyst.pdf").exists()
