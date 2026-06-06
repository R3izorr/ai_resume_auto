from __future__ import annotations

from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class EvidenceLevel(str, Enum):
    USER_PROVIDED = "user_provided"


class CandidateProfile(StrictModel):
    name: str = ""
    location: str = ""
    email: str = ""
    phone: str = ""
    linkedin: str = ""
    github: str = ""
    portfolio: str = ""
    work_authorization: str = ""
    target_titles: list[str] = Field(default_factory=list)


class SummaryFact(StrictModel):
    id: str
    text: str
    skills: list[str] = Field(default_factory=list)
    evidence_level: EvidenceLevel = EvidenceLevel.USER_PROVIDED


class ExperienceFact(StrictModel):
    id: str
    text: str
    skills: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    business_context: str = ""
    evidence_level: EvidenceLevel = EvidenceLevel.USER_PROVIDED


class ProjectFact(StrictModel):
    id: str
    text: str
    skills: list[str] = Field(default_factory=list)
    metrics: list[str] = Field(default_factory=list)
    evidence_level: EvidenceLevel = EvidenceLevel.USER_PROVIDED


class ExperienceEntry(StrictModel):
    company: str
    title: str
    location: str = ""
    start: str = ""
    end: str = ""
    facts: list[ExperienceFact] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_fact_ids(self) -> "ExperienceEntry":
        if not self.facts:
            raise ValueError("experience entries must include at least one fact")
        return self


class ProjectEntry(StrictModel):
    name: str
    role: str = ""
    url: str = ""
    facts: list[ProjectFact] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_fact_ids(self) -> "ProjectEntry":
        if not self.facts:
            raise ValueError("project entries must include at least one fact")
        return self


class EducationEntry(StrictModel):
    institution: str
    degree: str = ""
    field_of_study: str = ""
    start: str = ""
    end: str = ""
    notes: list[str] = Field(default_factory=list)


class CertificationEntry(StrictModel):
    name: str
    issuer: str = ""
    issued: str = ""
    expires: str = ""
    credential_id: str = ""
    url: str = ""


class CandidateConstraints(StrictModel):
    do_not_claim: list[str] = Field(default_factory=list)
    preferred_cv_length: str = "1-2 pages"
    preferred_tone: str = "direct, ATS-friendly, Singapore market"
    notes: str = ""


class CandidateFacts(StrictModel):
    profile: CandidateProfile
    summary_facts: list[SummaryFact] = Field(default_factory=list)
    skills: dict[str, list[str]] = Field(default_factory=dict)
    experience: list[ExperienceEntry] = Field(default_factory=list)
    projects: list[ProjectEntry] = Field(default_factory=list)
    education: list[EducationEntry] = Field(default_factory=list)
    certifications: list[CertificationEntry] = Field(default_factory=list)
    constraints: CandidateConstraints = Field(default_factory=CandidateConstraints)


class BrowserConfig(StrictModel):
    mode: Literal["manual_login_profile"] = "manual_login_profile"
    profile_path: str = ""
    store_credentials: bool = False


class FallbackConfig(StrictModel):
    allow_manual_jd_paste: bool = True
    manual_jd_file: str = "inputs/target-job.md"


class TailoringConfig(StrictModel):
    cv_length: str = "1-2 pages"
    include_cover_letter: bool = False
    emphasize: list[str] = Field(default_factory=list)
    deemphasize: list[str] = Field(default_factory=list)
    must_not_mention: list[str] = Field(default_factory=list)


class LinkedInJobInput(StrictModel):
    source: Literal["linkedin"] = "linkedin"
    url: HttpUrl
    country_focus: str = "Singapore"
    candidate_facts_file: str = "inputs/candidate-facts.json"
    output_dir: str = "outputs"
    output_basename_template: str = "CV_{company}_{role}"
    formats: list[Literal["md", "docx", "pdf"]] = Field(
        default_factory=lambda: ["md", "docx", "pdf"]
    )
    browser: BrowserConfig = Field(default_factory=BrowserConfig)
    fallback: FallbackConfig = Field(default_factory=FallbackConfig)
    tailoring: TailoringConfig = Field(default_factory=TailoringConfig)
    company: str | None = None
    role_title: str | None = None
    location: str | None = None

    @model_validator(mode="after")
    def validate_output_template(self) -> "LinkedInJobInput":
        template = self.output_basename_template
        if "{company}" not in template or "{role}" not in template:
            raise ValueError(
                "output_basename_template must include both {company} and {role}"
            )
        return self


class NormalizedJob(StrictModel):
    source: Literal["linkedin", "manual_markdown"]
    title: str
    company: str
    location: str = ""
    url: HttpUrl | None = None
    description: str
    work_arrangement: str = ""
    employment_type: str = ""
    seniority: str = ""
    salary: str = ""
    collected_date: str = ""
    user_notes: str = ""


class JDAnalysis(StrictModel):
    title: str
    company: str
    location: str = ""
    responsibilities: list[str] = Field(default_factory=list)
    required_skills: list[str] = Field(default_factory=list)
    preferred_skills: list[str] = Field(default_factory=list)
    keywords: list[str] = Field(default_factory=list)
    seniority: str = ""
    work_arrangement: str = ""
    salary: str = ""
    gaps: list[str] = Field(default_factory=list)
    matched_fact_ids: list[str] = Field(default_factory=list)


class RequirementMatch(StrictModel):
    requirement: str
    category: Literal["responsibility", "required_skill", "preferred_skill", "keyword"]
    matched_fact_ids: list[str] = Field(default_factory=list)
    score: int = 0


class RankedFact(StrictModel):
    fact_id: str
    score: int = 0
    matched_requirements: list[str] = Field(default_factory=list)
    text: str = ""


class FactMatchResult(StrictModel):
    title: str
    company: str
    matched_fact_ids: list[str] = Field(default_factory=list)
    requirement_matches: list[RequirementMatch] = Field(default_factory=list)
    ranked_facts: list[RankedFact] = Field(default_factory=list)


class GapItem(StrictModel):
    requirement: str
    category: str = ""
    status: Literal["matched", "gap"]
    matched_fact_ids: list[str] = Field(default_factory=list)
    notes: str = ""


class GapReport(StrictModel):
    title: str
    company: str
    summary: str = ""
    items: list[GapItem] = Field(default_factory=list)
