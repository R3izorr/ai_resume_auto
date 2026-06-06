from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path
import shutil
import subprocess


SUPPORTED_EXPORT_FORMATS = ("md", "docx", "pdf")


@dataclass(frozen=True)
class ExportResult:
    format: str
    path: Path
    status: str
    message: str = ""


@dataclass(frozen=True)
class ExportSummary:
    results: dict[str, ExportResult]
    warnings: list[str] = field(default_factory=list)


def write_markdown(markdown: str, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(markdown, encoding="utf-8")
    return path


def pandoc_available() -> bool:
    return shutil.which("pandoc") is not None


def export_with_pandoc(markdown_path: Path, output_path: Path) -> ExportResult:
    file_format = output_path.suffix.lower().lstrip(".")
    if file_format not in {"docx", "pdf"}:
        return ExportResult(
            format=file_format or "unknown",
            path=output_path,
            status="failed",
            message=f"unsupported export format: {output_path.suffix or output_path.name}",
        )

    if not pandoc_available():
        return ExportResult(
            format=file_format,
            path=output_path,
            status="skipped",
            message="Pandoc is not available; DOCX/PDF export skipped.",
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    command = ["pandoc", str(markdown_path), "--output", str(output_path)]
    try:
        subprocess.run(command, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as error:
        details = (error.stderr or error.stdout or "").strip()
        message = "Pandoc export failed."
        if details:
            message = f"{message} {details}"
        return ExportResult(
            format=file_format,
            path=output_path,
            status="failed",
            message=message,
        )

    return ExportResult(format=file_format, path=output_path, status="written")


def export_cv(
    markdown: str,
    output_paths: Mapping[str, Path],
    formats: Sequence[str],
) -> ExportSummary:
    normalized_formats = _normalized_formats(formats)
    markdown_path = output_paths["md"]
    results: dict[str, ExportResult] = {}
    warnings: list[str] = []

    write_markdown(markdown, markdown_path)
    results["md"] = ExportResult(format="md", path=markdown_path, status="written")

    requested_pandoc_formats = [fmt for fmt in normalized_formats if fmt in {"docx", "pdf"}]
    if requested_pandoc_formats and not pandoc_available():
        warning = "Pandoc is not available; DOCX/PDF export skipped."
        warnings.append(warning)
        for file_format in requested_pandoc_formats:
            results[file_format] = ExportResult(
                format=file_format,
                path=output_paths[file_format],
                status="skipped",
                message=warning,
            )
        return ExportSummary(results=results, warnings=warnings)

    for file_format in requested_pandoc_formats:
        result = export_with_pandoc(markdown_path, output_paths[file_format])
        results[file_format] = result
        if result.status != "written" and result.message:
            warnings.append(result.message)

    return ExportSummary(results=results, warnings=_ordered_unique(warnings))


def _normalized_formats(formats: Sequence[str]) -> list[str]:
    normalized: list[str] = ["md"]
    for raw_format in formats:
        file_format = raw_format.strip().lower()
        if not file_format or file_format == "md":
            continue
        if file_format not in SUPPORTED_EXPORT_FORMATS:
            raise ValueError(f"unsupported export format: {raw_format}")
        if file_format not in normalized:
            normalized.append(file_format)
    return normalized


def _ordered_unique(values: Sequence[str]) -> list[str]:
    seen: set[str] = set()
    ordered: list[str] = []
    for value in values:
        if value in seen:
            continue
        seen.add(value)
        ordered.append(value)
    return ordered
