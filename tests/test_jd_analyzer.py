from jobtrack.jd_analyzer import analyze_job_description
from jobtrack.manual_jd import load_manual_jd
from jobtrack.schemas import NormalizedJob


def test_jd_analyzer_extracts_expected_fields_from_manual_fixture() -> None:
    job = load_manual_jd("tests/fixtures/target-job.md")

    analysis = analyze_job_description(job)

    assert analysis.title == "Senior Data Analyst"
    assert analysis.company == "Acme FinTech"
    assert analysis.location == "Singapore"
    assert analysis.seniority == "Senior"
    assert analysis.work_arrangement == "Hybrid"
    assert analysis.salary == "SGD 6,500 - 8,500"
    assert "Own dashboard development for operations and commercial stakeholders." in analysis.responsibilities
    assert "Build SQL datasets, automate recurring reporting, and surface KPI trends." in analysis.responsibilities
    assert {"Tableau", "Python", "Stakeholder Communication", "SQL"} <= set(
        analysis.required_skills
    )
    assert "dashboard" in analysis.keywords
    assert "KPI" in analysis.keywords


def test_jd_analyzer_uses_section_heading_heuristics() -> None:
    job = NormalizedJob.model_validate(
        {
            "source": "manual_markdown",
            "title": "Analytics Engineer",
            "company": "Example Co",
            "description": """
Responsibilities:
- Build governed datasets for finance stakeholders.

Requirements:
- Strong SQL and dbt experience required.

Preferred:
- Airflow is a plus.
""",
        }
    )

    analysis = analyze_job_description(job)

    assert analysis.responsibilities == ["Build governed datasets for finance stakeholders."]
    assert {"dbt", "SQL"} <= set(analysis.required_skills)
    assert analysis.preferred_skills == ["Airflow"]
