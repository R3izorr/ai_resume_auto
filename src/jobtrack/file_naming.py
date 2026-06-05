from __future__ import annotations

from pathlib import Path
import re
import unicodedata


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^A-Za-z0-9]+", "_", ascii_value).strip("_")
    return slug or "unknown"


def build_output_basename(
    company: str,
    role: str,
    template: str = "CV_{company}_{role}",
) -> str:
    return template.format(company=slugify(company), role=slugify(role))


def planned_output_paths(
    output_dir: str | Path,
    company: str,
    role: str,
    formats: list[str] | tuple[str, ...] = ("md", "docx", "pdf"),
    template: str = "CV_{company}_{role}",
) -> dict[str, Path]:
    output_root = Path(output_dir)
    company_slug = slugify(company)
    role_slug = slugify(role)
    basename = build_output_basename(company_slug, role_slug, template=template)

    plans: dict[str, Path] = {
        "jd_analysis": output_root / f"{company_slug}_{role_slug}_jd_analysis.json",
        "gap_report": output_root / f"{company_slug}_{role_slug}_gap_report.md",
    }
    for file_format in formats:
        plans[file_format] = output_root / f"{basename}.{file_format}"
    return plans
