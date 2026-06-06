from __future__ import annotations

from collections import Counter
import re

from jobtrack.schemas import JDAnalysis, NormalizedJob


_SECTION_HEADINGS = {
    "responsibilities": "responsibility",
    "what you'll do": "responsibility",
    "what you will do": "responsibility",
    "duties": "responsibility",
    "the role": "responsibility",
    "requirements": "required",
    "qualifications": "required",
    "must have": "required",
    "what we're looking for": "required",
    "what we are looking for": "required",
    "preferred": "preferred",
    "nice to have": "preferred",
    "bonus": "preferred",
    "good to have": "preferred",
    "preferred qualifications": "preferred",
}
_REQUIRED_MARKERS = (
    "required",
    "must have",
    "need to",
    "experience with",
    "experience in",
    "proficient in",
    "strong ",
)
_PREFERRED_MARKERS = (
    "preferred",
    "nice to have",
    "bonus",
    "plus",
    "good to have",
)
_RESPONSIBILITY_VERBS = {
    "analyze",
    "build",
    "collaborate",
    "define",
    "deliver",
    "design",
    "develop",
    "drive",
    "lead",
    "manage",
    "monitor",
    "own",
    "partner",
    "support",
    "surface",
    "work",
}
_SENIORITY_LEVELS = (
    "intern",
    "junior",
    "mid",
    "senior",
    "lead",
    "principal",
    "staff",
    "manager",
    "director",
    "head",
)
_WORK_ARRANGEMENTS = ("remote", "hybrid", "on-site", "onsite")
_SKILL_ALIASES = {
    "Airflow": ("airflow",),
    "AWS": ("aws", "amazon web services"),
    "dbt": ("dbt",),
    "Excel": ("excel",),
    "Git": ("git",),
    "Looker": ("looker",),
    "Power BI": ("power bi", "powerbi"),
    "Python": ("python",),
    "SQL": ("sql",),
    "Snowflake": ("snowflake",),
    "Stakeholder Communication": (
        "stakeholder communication",
        "stakeholder management",
    ),
    "Tableau": ("tableau",),
}
_KEYWORD_ALIASES = (
    ("dashboard", ("dashboard", "dashboards")),
    ("reporting", ("reporting", "report", "reports")),
    ("automation", ("automation", "automate", "automated")),
    ("operations", ("operations", "operation")),
    ("commercial", ("commercial",)),
    ("stakeholder", ("stakeholder", "stakeholders")),
    ("KPI", ("kpi", "kpis")),
    ("measurement", ("measurement", "measurements")),
    ("product", ("product",)),
    ("business", ("business",)),
    ("analytics", ("analytics", "analytic")),
)
_STOPWORDS = {
    "a",
    "an",
    "and",
    "for",
    "from",
    "in",
    "is",
    "of",
    "or",
    "the",
    "to",
    "with",
    "you",
    "your",
}


def analyze_job_description(job: NormalizedJob) -> JDAnalysis:
    lines = _split_lines(job.description)
    classified = _classify_lines(lines)
    all_line_skills = _extract_skills(lines)
    required_skills = _ordered_unique(
        _extract_skills(classified["required"])
        + _extract_skills(_lines_with_markers(lines, _REQUIRED_MARKERS))
        + [skill for skill in all_line_skills if skill not in _extract_skills(classified["preferred"])]
    )
    preferred_skills = _ordered_unique(
        _extract_skills(classified["preferred"])
        + _extract_skills(_lines_with_markers(lines, _PREFERRED_MARKERS))
    )
    responsibilities = _ordered_unique(
        classified["responsibility"] or _infer_responsibilities(lines)
    )
    keywords = _extract_keywords(
        lines,
        required_skills=required_skills,
        preferred_skills=preferred_skills,
        responsibilities=responsibilities,
    )

    return JDAnalysis.model_validate(
        {
            "title": job.title,
            "company": job.company,
            "location": job.location or _detect_location(job),
            "responsibilities": responsibilities,
            "required_skills": required_skills,
            "preferred_skills": preferred_skills,
            "keywords": keywords,
            "seniority": job.seniority or _detect_seniority(job),
            "work_arrangement": job.work_arrangement or _detect_work_arrangement(job),
            "salary": job.salary or _detect_salary(job.description),
        }
    )


def _split_lines(text: str) -> list[str]:
    chunks: list[str] = []
    for raw_line in text.splitlines():
        line = _clean_line(raw_line)
        if not line:
            continue
        parts = re.split(r"(?<=[.!?])\s+", line)
        for part in parts:
            cleaned = _clean_line(part)
            if cleaned:
                chunks.append(cleaned)
    return chunks


def _clean_line(value: str) -> str:
    stripped = re.sub(r"^[\-\*\u2022]+\s*", "", value.strip())
    return re.sub(r"\s+", " ", stripped)


def _classify_lines(lines: list[str]) -> dict[str, list[str]]:
    buckets = {"responsibility": [], "required": [], "preferred": []}
    current_section = ""

    for line in lines:
        heading = _normalize_heading(line)
        if heading in _SECTION_HEADINGS:
            current_section = _SECTION_HEADINGS[heading]
            continue

        explicit = _classify_line(line)
        category = explicit or current_section
        if category in buckets:
            buckets[category].append(line)

    return buckets


def _normalize_heading(line: str) -> str:
    return line.strip().strip(":").lower()


def _classify_line(line: str) -> str:
    lowered = line.lower()
    if any(marker in lowered for marker in _PREFERRED_MARKERS):
        return "preferred"
    if any(marker in lowered for marker in _REQUIRED_MARKERS):
        return "required"
    first_word = re.split(r"\W+", lowered, maxsplit=1)[0]
    if first_word in _RESPONSIBILITY_VERBS:
        return "responsibility"
    return ""


def _lines_with_markers(lines: list[str], markers: tuple[str, ...]) -> list[str]:
    selected: list[str] = []
    for line in lines:
        lowered = line.lower()
        if any(marker in lowered for marker in markers):
            selected.append(line)
    return selected


def _infer_responsibilities(lines: list[str]) -> list[str]:
    responsibilities: list[str] = []
    for line in lines:
        lowered = line.lower()
        first_word = re.split(r"\W+", lowered, maxsplit=1)[0]
        if first_word in _RESPONSIBILITY_VERBS:
            responsibilities.append(line)
    return responsibilities[:6]


def _extract_skills(lines: list[str]) -> list[str]:
    skills: list[str] = []
    for line in lines:
        for phrase in _extract_list_phrases(line):
            canonical = _canonicalize_phrase(phrase)
            if canonical:
                skills.append(canonical)
        lowered = line.lower()
        for skill, aliases in _SKILL_ALIASES.items():
            if any(alias in lowered for alias in aliases):
                skills.append(skill)
    return _ordered_unique(skills)


def _extract_list_phrases(line: str) -> list[str]:
    matches = re.findall(
        r"(?i)(?:experience with|experience in|required|preferred|proficient in|strong)\s+([^.;]+)",
        line,
    )
    phrases: list[str] = []
    for match in matches:
        cleaned = re.sub(
            r"(?i)\b(is required|required|preferred|is preferred|is a plus|plus)\b",
            "",
            match,
        )
        for chunk in re.split(r",|/| and ", cleaned):
            phrase = _clean_phrase(chunk)
            if phrase:
                phrases.append(phrase)
    return phrases


def _clean_phrase(value: str) -> str:
    phrase = re.sub(r"[^A-Za-z0-9\+\#\-\s]", " ", value)
    phrase = re.sub(r"\s+", " ", phrase).strip()
    phrase = re.sub(
        r"(?i)\b(experience|skills|skill|knowledge|background|expertise)\b$",
        "",
        phrase,
    ).strip()
    if not phrase:
        return ""
    words = phrase.split()
    if len(words) > 4:
        return ""
    if all(word.lower() in _STOPWORDS for word in words):
        return ""
    return phrase


def _canonicalize_phrase(phrase: str) -> str:
    lowered = phrase.lower()
    for skill, aliases in _SKILL_ALIASES.items():
        if lowered == skill.lower() or lowered in aliases:
            return skill
    if lowered == "stakeholder communication":
        return "Stakeholder Communication"
    if len(phrase) <= 2:
        return phrase.upper()
    if phrase.isupper():
        return phrase
    return phrase.title()


def _extract_keywords(
    lines: list[str],
    *,
    required_skills: list[str],
    preferred_skills: list[str],
    responsibilities: list[str],
) -> list[str]:
    keywords = list(required_skills) + [skill for skill in preferred_skills if skill not in required_skills]

    joined = "\n".join(lines).lower()
    for label, aliases in _KEYWORD_ALIASES:
        if any(alias in joined for alias in aliases):
            keywords.append(label)

    token_counts = Counter(_keyword_tokens(lines + responsibilities))
    for token, _ in token_counts.most_common(8):
        if token.upper() == token and len(token) > 1:
            keywords.append(token)
        else:
            keywords.append(token.lower())

    return _ordered_unique(keywords)[:12]


def _keyword_tokens(lines: list[str]) -> list[str]:
    tokens: list[str] = []
    for line in lines:
        for token in re.findall(r"[A-Za-z][A-Za-z\-]{2,}|[A-Z]{2,}", line):
            lowered = token.lower()
            if lowered in _STOPWORDS:
                continue
            tokens.append(token if token.isupper() else lowered)
    return tokens


def _detect_seniority(job: NormalizedJob) -> str:
    text = f"{job.title} {job.description}".lower()
    for level in _SENIORITY_LEVELS:
        if re.search(rf"\b{re.escape(level)}\b", text):
            return level.title()
    return ""


def _detect_work_arrangement(job: NormalizedJob) -> str:
    text = f"{job.title} {job.description}".lower()
    for arrangement in _WORK_ARRANGEMENTS:
        if arrangement in text:
            if arrangement == "onsite":
                return "On-site"
            return arrangement.title()
    return ""


def _detect_salary(text: str) -> str:
    match = re.search(
        r"\b(?:SGD|USD|EUR|\$)\s?\d[\d,]*(?:\s*-\s*(?:SGD|USD|EUR|\$)?\s?\d[\d,]*)?",
        text,
        re.IGNORECASE,
    )
    return match.group(0) if match else ""


def _detect_location(job: NormalizedJob) -> str:
    return ""


def _ordered_unique(values: list[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if not value:
            continue
        key = value.casefold()
        if key in seen:
            continue
        seen.add(key)
        ordered.append(value)
    return ordered
