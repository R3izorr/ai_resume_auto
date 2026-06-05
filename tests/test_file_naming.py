from pathlib import Path

from jobtrack.file_naming import build_output_basename, planned_output_paths, slugify


def test_slugify_produces_filesystem_safe_tokens() -> None:
    assert slugify("Acme FinTech / APAC") == "Acme_FinTech_APAC"
    assert slugify("Sr. Data Analyst (BI)") == "Sr_Data_Analyst_BI"
    assert slugify("C++/ML") == "C_ML"


def test_output_basename_uses_template() -> None:
    assert (
        build_output_basename("Acme FinTech", "Senior Data Analyst")
        == "CV_Acme_FinTech_Senior_Data_Analyst"
    )


def test_planned_output_paths_cover_all_expected_files() -> None:
    planned = planned_output_paths(
        output_dir="outputs",
        company="Acme FinTech",
        role="Senior Data Analyst",
    )

    assert planned["md"] == Path("outputs/CV_Acme_FinTech_Senior_Data_Analyst.md")
    assert planned["docx"] == Path("outputs/CV_Acme_FinTech_Senior_Data_Analyst.docx")
    assert planned["pdf"] == Path("outputs/CV_Acme_FinTech_Senior_Data_Analyst.pdf")
    assert planned["jd_analysis"] == Path(
        "outputs/Acme_FinTech_Senior_Data_Analyst_jd_analysis.json"
    )
    assert planned["gap_report"] == Path(
        "outputs/Acme_FinTech_Senior_Data_Analyst_gap_report.md"
    )
