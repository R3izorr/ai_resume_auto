from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re

from jobtrack.schemas import LinkedInJobInput, NormalizedJob


_TITLE_PATTERNS = (
    re.compile(
        r'(?is)<h1[^>]*class="[^"]*(?:top-card-layout__title|jobs-unified-top-card__job-title)[^"]*"[^>]*>(.*?)</h1>'
    ),
    re.compile(r'(?is)<h1[^>]*data-job-title[^>]*>(.*?)</h1>'),
)
_COMPANY_PATTERNS = (
    re.compile(
        r'(?is)<(?:a|span|div)[^>]*class="[^"]*(?:topcard__org-name-link|jobs-unified-top-card__company-name)[^"]*"[^>]*>(.*?)</(?:a|span|div)>'
    ),
    re.compile(r'(?is)<(?:a|span|div)[^>]*data-company-name[^>]*>(.*?)</(?:a|span|div)>'),
)
_LOCATION_PATTERNS = (
    re.compile(
        r'(?is)<(?:span|div)[^>]*class="[^"]*(?:topcard__flavor--bullet|jobs-unified-top-card__bullet)[^"]*"[^>]*>(.*?)</(?:span|div)>'
    ),
    re.compile(r'(?is)<(?:span|div)[^>]*data-job-location[^>]*>(.*?)</(?:span|div)>'),
)
_DESCRIPTION_PATTERNS = (
    re.compile(
        r'(?is)<(?:div|section)[^>]*class="[^"]*(?:show-more-less-html__markup|jobs-description-content__text|jobs-box__html-content)[^"]*"[^>]*>(.*?)</(?:div|section)>'
    ),
    re.compile(r'(?is)<(?:div|section)[^>]*data-job-description[^>]*>(.*?)</(?:div|section)>'),
)
_DESCRIPTION_CLASS_NAMES = {
    "show-more-less-html__markup",
    "jobs-description-content__text",
    "jobs-box__html-content",
}


class LinkedInExtractionError(RuntimeError):
    """Raised when LinkedIn extraction cannot return a usable normalized job."""


def extract_linkedin_job(
    job_input: LinkedInJobInput,
    *,
    html_path: str | Path | None = None,
) -> NormalizedJob:
    if html_path is not None:
        html = Path(html_path).read_text(encoding="utf-8")
        return extract_linkedin_job_from_html(html, job_input=job_input)

    return extract_linkedin_job_from_url(job_input)


def extract_linkedin_job_from_html(
    html: str,
    *,
    job_input: LinkedInJobInput,
) -> NormalizedJob:
    title = _extract_first_matching_text(html, _TITLE_PATTERNS) or (
        job_input.role_title or ""
    )
    company = _extract_first_matching_text(html, _COMPANY_PATTERNS) or (
        job_input.company or ""
    )
    location = _extract_first_matching_text(html, _LOCATION_PATTERNS) or (
        job_input.location or ""
    )
    description = _extract_description_text(html) or _html_to_visible_text(html)

    if not title:
        raise LinkedInExtractionError(
            _fallback_message(job_input, "could not extract a LinkedIn job title")
        )
    if not company:
        raise LinkedInExtractionError(
            _fallback_message(job_input, "could not extract a LinkedIn company name")
        )
    if not description:
        raise LinkedInExtractionError(
            _fallback_message(job_input, "could not extract LinkedIn job description text")
        )

    return NormalizedJob.model_validate(
        {
            "source": "linkedin",
            "title": title,
            "company": company,
            "location": location,
            "url": str(job_input.url),
            "description": description,
            "user_notes": "",
        }
    )


def extract_linkedin_job_from_url(job_input: LinkedInJobInput) -> NormalizedJob:
    if job_input.browser.store_credentials:
        raise LinkedInExtractionError(
            _fallback_message(
                job_input,
                "browser.store_credentials must stay false; credentials are never stored",
            )
        )

    profile_path = job_input.browser.profile_path.strip()
    if not profile_path:
        raise LinkedInExtractionError(
            _fallback_message(
                job_input,
                "browser.profile_path is required for real LinkedIn extraction",
            )
        )

    sync_playwright = _load_playwright_sync(job_input)

    try:
        with sync_playwright() as playwright:
            context = playwright.chromium.launch_persistent_context(
                user_data_dir=profile_path,
                headless=False,
            )
            try:
                page = context.pages[0] if context.pages else context.new_page()
                page.goto(str(job_input.url), wait_until="domcontentloaded", timeout=60000)
                page.wait_for_timeout(1500)

                current_url = page.url.lower()
                if "login" in current_url or "checkpoint" in current_url:
                    raise LinkedInExtractionError(
                        _fallback_message(
                            job_input,
                            "LinkedIn redirected to login or checkpoint flow",
                        )
                    )

                html = page.content()
            finally:
                context.close()
    except LinkedInExtractionError:
        raise
    except Exception as error:
        raise LinkedInExtractionError(
            _fallback_message(job_input, f"browser extraction failed: {error}")
        ) from error

    return extract_linkedin_job_from_html(html, job_input=job_input)


def _load_playwright_sync(job_input: LinkedInJobInput):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as error:
        raise LinkedInExtractionError(
            _fallback_message(
                job_input,
                "Playwright is not installed in this environment",
            )
        ) from error
    return sync_playwright


def _extract_first_matching_text(
    html: str,
    patterns: tuple[re.Pattern[str], ...],
) -> str:
    fragment = _extract_first_matching_fragment(html, patterns)
    if not fragment:
        return ""
    return _html_to_visible_text(fragment)


def _extract_first_matching_fragment(
    html: str,
    patterns: tuple[re.Pattern[str], ...],
) -> str:
    for pattern in patterns:
        match = pattern.search(html)
        if match:
            return match.group(1)
    return ""


def _fallback_message(job_input: LinkedInJobInput, reason: str) -> str:
    fallback_path = job_input.fallback.manual_jd_file
    return (
        f"LinkedIn extraction failed: {reason}. "
        f"Use manual JD fallback: {fallback_path}"
    )


def _html_to_visible_text(html: str) -> str:
    parser = _VisibleTextParser()
    parser.feed(html)
    parser.close()
    return _normalize_block_text("".join(parser.parts))


def _extract_description_text(html: str) -> str:
    parser = _DescriptionTextParser()
    parser.feed(html)
    parser.close()
    return _normalize_block_text("".join(parser.parts))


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


class _VisibleTextParser(HTMLParser):
    _IGNORED_TAGS = {"head", "script", "style", "noscript", "template"}
    _BLOCK_TAGS = {
        "article",
        "br",
        "div",
        "h1",
        "h2",
        "h3",
        "li",
        "p",
        "section",
        "span",
        "ul",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._ignored_stack: list[str] = []
        self._hidden_stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered_tag = tag.lower()

        if self._ignored_stack:
            if lowered_tag in self._IGNORED_TAGS:
                self._ignored_stack.append(lowered_tag)
            return
        if self._hidden_stack:
            if _is_hidden(attrs):
                self._hidden_stack.append(lowered_tag)
            return
        if lowered_tag in self._IGNORED_TAGS:
            self._ignored_stack.append(lowered_tag)
            return
        if _is_hidden(attrs):
            self._hidden_stack.append(lowered_tag)
            return
        if lowered_tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        lowered_tag = tag.lower()

        if self._ignored_stack:
            if lowered_tag == self._ignored_stack[-1]:
                self._ignored_stack.pop()
            return
        if self._hidden_stack:
            if lowered_tag == self._hidden_stack[-1]:
                self._hidden_stack.pop()
            return
        if lowered_tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def handle_startendtag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._ignored_stack or self._hidden_stack:
            return
        self.parts.append(data)


class _DescriptionTextParser(_VisibleTextParser):
    def __init__(self) -> None:
        super().__init__()
        self._capture_depth = 0
        self._capture_started = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        lowered_tag = tag.lower()

        if not self._capture_started and _is_description_container(attrs):
            self._capture_started = True
            self._capture_depth = 1
        elif self._capture_depth > 0:
            self._capture_depth += 1
        else:
            return

        self._handle_visible_starttag(lowered_tag, attrs)

    def handle_endtag(self, tag: str) -> None:
        lowered_tag = tag.lower()
        if self._capture_depth == 0:
            return

        self._handle_visible_endtag(lowered_tag)
        self._capture_depth -= 1

    def handle_startendtag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._capture_depth == 0:
            return
        super().handle_data(data)

    def _handle_visible_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        if self._ignored_stack:
            if tag in self._IGNORED_TAGS:
                self._ignored_stack.append(tag)
            return
        if self._hidden_stack:
            if _is_hidden(attrs):
                self._hidden_stack.append(tag)
            return
        if tag in self._IGNORED_TAGS:
            self._ignored_stack.append(tag)
            return
        if _is_hidden(attrs):
            self._hidden_stack.append(tag)
            return
        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")

    def _handle_visible_endtag(self, tag: str) -> None:
        if self._ignored_stack:
            if tag == self._ignored_stack[-1]:
                self._ignored_stack.pop()
            return
        if self._hidden_stack:
            if tag == self._hidden_stack[-1]:
                self._hidden_stack.pop()
            return
        if tag in self._BLOCK_TAGS:
            self.parts.append("\n")


def _is_hidden(attrs: list[tuple[str, str | None]]) -> bool:
    attr_map = {key.lower(): (value or "") for key, value in attrs}
    style = attr_map.get("style", "").lower().replace(" ", "")
    class_names = attr_map.get("class", "").lower().split()
    aria_hidden = attr_map.get("aria-hidden", "").lower()

    return bool(
        "hidden" in attr_map
        or aria_hidden == "true"
        or "display:none" in style
        or "visibility:hidden" in style
        or any("hidden" in class_name for class_name in class_names)
    )


def _is_description_container(attrs: list[tuple[str, str | None]]) -> bool:
    attr_map = {key.lower(): (value or "") for key, value in attrs}
    class_names = set(attr_map.get("class", "").split())

    return bool(
        class_names.intersection(_DESCRIPTION_CLASS_NAMES)
        or "data-job-description" in attr_map
    )
