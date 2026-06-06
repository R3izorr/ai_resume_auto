from pathlib import Path
import subprocess

from jobtrack.exporters import ExportResult, export_cv, export_with_pandoc, write_markdown


def test_write_markdown_creates_file_and_preserves_content(tmp_path: Path) -> None:
    markdown_path = tmp_path / "CV_Test.md"
    markdown = "# Example CV\n\n- Fact-backed bullet\n"

    written_path = write_markdown(markdown, markdown_path)

    assert written_path == markdown_path
    assert markdown_path.read_text(encoding="utf-8") == markdown


def test_export_cv_skips_pandoc_formats_when_missing(monkeypatch, tmp_path: Path) -> None:
    plans = {
        "md": tmp_path / "CV_Test.md",
        "docx": tmp_path / "CV_Test.docx",
        "pdf": tmp_path / "CV_Test.pdf",
    }
    markdown = "# Example CV\n\n- Fact-backed bullet\n"

    monkeypatch.setattr("jobtrack.exporters.pandoc_available", lambda: False)
    monkeypatch.setattr(
        "jobtrack.exporters.export_with_pandoc",
        lambda *_args, **_kwargs: (_ for _ in ()).throw(AssertionError("should not run pandoc")),
    )

    summary = export_cv(markdown, plans, formats=["md", "docx", "pdf"])

    assert plans["md"].read_text(encoding="utf-8") == markdown
    assert summary.results["md"].status == "written"
    assert summary.results["docx"].status == "skipped"
    assert summary.results["pdf"].status == "skipped"
    assert "Pandoc is not available" in summary.results["docx"].message
    assert summary.warnings == ["Pandoc is not available; DOCX/PDF export skipped."]
    assert not plans["docx"].exists()
    assert not plans["pdf"].exists()


def test_export_with_pandoc_uses_safe_argv(monkeypatch, tmp_path: Path) -> None:
    markdown_path = write_markdown("# Example CV\n", tmp_path / "CV_Test.md")
    output_path = tmp_path / "CV_Test.docx"
    observed: dict[str, object] = {}

    def fake_run(argv: list[str], check: bool, capture_output: bool, text: bool) -> subprocess.CompletedProcess[str]:
        observed["argv"] = argv
        observed["check"] = check
        observed["capture_output"] = capture_output
        observed["text"] = text
        output_path.write_text("fake docx", encoding="utf-8")
        return subprocess.CompletedProcess(argv, 0, "", "")

    monkeypatch.setattr("jobtrack.exporters.pandoc_available", lambda: True)
    monkeypatch.setattr("jobtrack.exporters.subprocess.run", fake_run)

    result = export_with_pandoc(markdown_path, output_path)

    assert observed["argv"] == ["pandoc", str(markdown_path), "--output", str(output_path)]
    assert observed["check"] is True
    assert observed["capture_output"] is True
    assert observed["text"] is True
    assert result == ExportResult(format="docx", path=output_path, status="written")
    assert output_path.read_text(encoding="utf-8") == "fake docx"
