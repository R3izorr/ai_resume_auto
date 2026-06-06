from jobtrack.fact_matcher import match_candidate_facts
from jobtrack.jd_analyzer import analyze_job_description
from jobtrack.loaders import load_candidate_facts
from jobtrack.manual_jd import load_manual_jd
from jobtrack.schemas import JDAnalysis


def test_fact_matcher_returns_fact_ids_and_ranked_evidence() -> None:
    analysis = analyze_job_description(load_manual_jd("tests/fixtures/target-job.md"))
    candidate = load_candidate_facts("tests/fixtures/candidate-facts.json")

    match_result = match_candidate_facts(analysis, candidate)

    by_requirement = {
        item.requirement: item.matched_fact_ids for item in match_result.requirement_matches
    }

    assert "exp-1-fact-1" in by_requirement["Python"]
    assert "exp-1-fact-1" in by_requirement["SQL"]
    assert "summary-1" in match_result.matched_fact_ids
    assert match_result.ranked_facts[0].fact_id == "exp-1-fact-1"
    assert "Python" in match_result.ranked_facts[0].matched_requirements


def test_fact_matcher_does_not_match_skills_without_fact_ids() -> None:
    analysis = JDAnalysis.model_validate(
        {
            "title": "Analytics Engineer",
            "company": "Example Co",
            "required_skills": ["Airflow"],
            "responsibilities": [],
            "preferred_skills": [],
            "keywords": [],
        }
    )
    candidate = load_candidate_facts("tests/fixtures/candidate-facts.json")

    match_result = match_candidate_facts(analysis, candidate)

    assert match_result.matched_fact_ids == []
    assert match_result.requirement_matches[0].matched_fact_ids == []
