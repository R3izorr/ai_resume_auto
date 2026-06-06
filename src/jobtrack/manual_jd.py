from __future__ import annotations

from pathlib import Path
import re

from jobtrack.schemas import NormalizedJob


_JOB_IDENTITY_KEYS = {
    "Source": "source_label",
    "URL": "url",
    "Company": "company",
    "Role title": "title",
    "Location": "location",
    "Work arrangement": "work_arrangement",
    "Employment type": "employment_type",
    "Seniority": "seniority",
    "Salary/range": "salary",
    "Collected date": "collected_date",
}


def load_manual_jd(path: str | Path) -> NormalizedJob:
    markdown_path = Path(path)
    return parse_manual_jd(markdown_path.read_text(encoding="utf-8"))


def parse_manual_jd(markdown: str) -> NormalizedJob:
    metadata = _parse_job_identity(markdown)
    raw_jd = _extract_required_fenced_block(markdown, "## Raw Job Description")
    user_notes = _extract_optional_fenced_block(markdown, "## User Notes")

    missing_fields = [
        label
        for label, key in (("Company", "company"), ("Role title", "title"))
        if not metadata.get(key)
    ]
    if missing_fields:
        joined = ", ".join(missing_fields)
        raise ValueError(f"manual JD file missing required job identity fields: {joined}")

    return NormalizedJob.model_validate(
        {
            "source": "manual_markdown",
            "title": metadata["title"],
            "company": metadata["company"],
            "location": metadata.get("location", ""),
            "url": metadata.get("url") or None,
            "description": raw_jd,
            "work_arrangement": metadata.get("work_arrangement", ""),
            "employment_type": metadata.get("employment_type", ""),
            "seniority": metadata.get("seniority", ""),
            "salary": metadata.get("salary", ""),
            "collected_date": metadata.get("collected_date", ""),
            "user_notes": user_notes,
        }
    )


def _parse_job_identity(markdown: str) -> dict[str, str]:
    metadata: dict[str, str] = {}

    for line in markdown.splitlines():
        match = re.match(r"^- ([^:]+):\s*(.*)$", line)
        if not match:
            continue
        raw_key, raw_value = match.groups()
        key = _JOB_IDENTITY_KEYS.get(raw_key)
        if not key:
            continue
        metadata[key] = _normalize_inline_whitespace(raw_value)

    return metadata


def _extract_required_fenced_block(markdown: str, heading: str) -> str:
    value = _extract_optional_fenced_block(markdown, heading)
    if value:
        return value
    raise ValueError(
        "manual JD file missing raw job description fenced block under "
        f"{heading!r}"
    )


def _extract_optional_fenced_block(markdown: str, heading: str) -> str:
    pattern = re.compile(
        rf"(?ms)^{re.escape(heading)}\s*```[^\n]*\n(.*?)\n```"
    )
    match = pattern.search(markdown)
    if not match:
        return ""
    return _normalize_block_text(match.group(1))


def _normalize_inline_whitespace(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _normalize_block_text(value: str) -> str:
    normalized_lines: list[str] = []
    previous_blank = False

    for line in value.splitlines():
        cleaned = _normalize_inline_whitespace(line)
        if not cleaned:
            if normalized_lines and not previous_blank:
                normalized_lines.append("")
            previous_blank = True
            continue
        normalized_lines.append(cleaned)
        previous_blank = False

    return "\n".join(normalized_lines).strip()
