from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import re

from jobtrack.schemas import (
    CandidateFacts,
    FactMatchResult,
    JDAnalysis,
    RankedFact,
    RequirementMatch,
)


@dataclass(frozen=True)
class _EvidenceFact:
    fact_id: str
    source_type: str
    text: str
    skills: tuple[str, ...]
    search_text: str


def match_candidate_facts(
    analysis: JDAnalysis,
    candidate_facts: CandidateFacts,
) -> FactMatchResult:
    facts = _collect_evidence_facts(candidate_facts)
    requirement_matches: list[RequirementMatch] = []
    fact_scores: dict[str, int] = defaultdict(int)
    fact_requirements: dict[str, list[str]] = defaultdict(list)
    fact_texts = {fact.fact_id: fact.text for fact in facts}
    fact_source_types = {fact.fact_id: fact.source_type for fact in facts}

    requirements = (
        [("required_skill", skill) for skill in analysis.required_skills]
        + [("preferred_skill", skill) for skill in analysis.preferred_skills]
        + [("responsibility", item) for item in analysis.responsibilities]
    )

    for category, requirement in requirements:
        matches = _match_requirement(requirement, category, facts)
        requirement_matches.append(
            RequirementMatch.model_validate(
                {
                    "requirement": requirement,
                    "category": category,
                    "matched_fact_ids": [fact_id for fact_id, _ in matches],
                    "score": matches[0][1] if matches else 0,
                }
            )
        )
        for fact_id, score in matches:
            fact_scores[fact_id] += score
            fact_requirements[fact_id].append(requirement)

    ranked_facts = [
        RankedFact.model_validate(
            {
                "fact_id": fact_id,
                "score": score,
                "matched_requirements": fact_requirements[fact_id],
                "text": fact_texts.get(fact_id, ""),
            }
        )
        for fact_id, score in sorted(
            fact_scores.items(),
            key=lambda item: (
                -(item[1] + _source_rank_bonus(fact_source_types.get(item[0], ""))),
                -item[1],
                item[0],
            ),
        )
    ]
    matched_fact_ids = [ranked.fact_id for ranked in ranked_facts]

    return FactMatchResult.model_validate(
        {
            "title": analysis.title,
            "company": analysis.company,
            "matched_fact_ids": matched_fact_ids,
            "requirement_matches": requirement_matches,
            "ranked_facts": ranked_facts,
        }
    )


def _collect_evidence_facts(candidate_facts: CandidateFacts) -> list[_EvidenceFact]:
    evidence: list[_EvidenceFact] = []

    for fact in candidate_facts.summary_facts:
        evidence.append(
                _EvidenceFact(
                    fact_id=fact.id,
                    source_type="summary",
                    text=fact.text,
                    skills=tuple(fact.skills),
                    search_text=_build_search_text(fact.text, fact.skills, []),
                )
        )

    for entry in candidate_facts.experience:
        for fact in entry.facts:
            evidence.append(
                _EvidenceFact(
                    fact_id=fact.id,
                    source_type="experience",
                    text=fact.text,
                    skills=tuple(fact.skills),
                    search_text=_build_search_text(
                        fact.text,
                        fact.skills,
                        fact.metrics + [fact.business_context],
                    ),
                )
            )

    for project in candidate_facts.projects:
        for fact in project.facts:
            evidence.append(
                _EvidenceFact(
                    fact_id=fact.id,
                    source_type="project",
                    text=fact.text,
                    skills=tuple(fact.skills),
                    search_text=_build_search_text(fact.text, fact.skills, fact.metrics),
                )
            )

    return evidence


def _build_search_text(text: str, skills: list[str] | tuple[str, ...], extras: list[str]) -> str:
    joined = " ".join([text, *skills, *extras]).lower()
    return re.sub(r"\s+", " ", joined)


def _match_requirement(
    requirement: str,
    category: str,
    facts: list[_EvidenceFact],
) -> list[tuple[str, int]]:
    scored: list[tuple[str, int]] = []
    requirement_tokens = _normalized_tokens(requirement)
    requirement_text = " ".join(requirement_tokens)

    for fact in facts:
        score = 0
        if category.endswith("skill") and _fact_has_skill(fact, requirement):
            score += 10
        if requirement_text and requirement_text in _normalize_text(fact.search_text):
            score += 6

        overlap = len(requirement_tokens & _normalized_tokens(fact.search_text))
        score += overlap * 2

        threshold = 6 if category.endswith("skill") else 4
        if score >= threshold:
            scored.append((fact.fact_id, score))

    scored.sort(key=lambda item: (-item[1], item[0]))
    return scored


def _fact_has_skill(fact: _EvidenceFact, requirement: str) -> bool:
    normalized_requirement = _normalize_text(requirement)
    return any(
        _normalize_text(skill) == normalized_requirement for skill in fact.skills
    )


def _normalized_tokens(text: str) -> set[str]:
    return {
        _stem(token)
        for token in re.findall(r"[A-Za-z0-9\+\#]+", text.lower())
        if len(token) > 2
    }


def _normalize_text(text: str) -> str:
    return " ".join(sorted(_normalized_tokens(text)))


def _stem(token: str) -> str:
    for suffix in ("ing", "ed", "es", "s"):
        if token.endswith(suffix) and len(token) > len(suffix) + 2:
            return token[: -len(suffix)]
    return token


def _source_rank_bonus(source_type: str) -> int:
    if source_type == "experience":
        return 5
    if source_type == "project":
        return 2
    return 0
