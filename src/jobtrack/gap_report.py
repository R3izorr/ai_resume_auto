from __future__ import annotations

from jobtrack.schemas import FactMatchResult, GapItem, GapReport, JDAnalysis


def build_gap_report(analysis: JDAnalysis, match_result: FactMatchResult) -> GapReport:
    items: list[GapItem] = []

    for requirement_match in match_result.requirement_matches:
        is_gap = not requirement_match.matched_fact_ids
        notes = ""
        if is_gap and requirement_match.category == "preferred_skill":
            notes = "Preferred qualification not evidenced by any candidate fact ID."
        elif is_gap:
            notes = "No supporting candidate fact ID matched this JD requirement."

        items.append(
            GapItem.model_validate(
                {
                    "requirement": requirement_match.requirement,
                    "category": requirement_match.category,
                    "status": "gap" if is_gap else "matched",
                    "matched_fact_ids": requirement_match.matched_fact_ids,
                    "notes": notes,
                }
            )
        )

    gap_count = sum(1 for item in items if item.status == "gap")
    matched_count = len(items) - gap_count
    summary = f"Matched {matched_count} of {len(items)} JD criteria; {gap_count} gaps remain."

    return GapReport.model_validate(
        {
            "title": analysis.title,
            "company": analysis.company,
            "summary": summary,
            "items": _sorted_items(items),
        }
    )


def render_gap_report_markdown(report: GapReport) -> str:
    lines = [
        f"# Gap Report: {report.company} - {report.title}",
        "",
        report.summary,
        "",
    ]

    gaps = [item for item in report.items if item.status == "gap"]
    matched = [item for item in report.items if item.status == "matched"]

    lines.append("## Gaps")
    lines.append("")
    if gaps:
        for item in gaps:
            lines.append(
                f"- [{item.category}] {item.requirement}: {item.notes or 'No supporting fact IDs.'}"
            )
    else:
        lines.append("- None.")

    lines.append("")
    lines.append("## Matched Evidence")
    lines.append("")
    if matched:
        for item in matched:
            lines.append(
                f"- [{item.category}] {item.requirement}: {', '.join(item.matched_fact_ids)}"
            )
    else:
        lines.append("- None.")

    return "\n".join(lines).strip() + "\n"


def _sorted_items(items: list[GapItem]) -> list[GapItem]:
    return sorted(items, key=lambda item: (item.status != "gap", item.category, item.requirement.lower()))
