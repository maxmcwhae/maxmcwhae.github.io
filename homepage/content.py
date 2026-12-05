"""Page content: content/site.toml → validated, frozen dataclasses.

Inline markup is the only markup content may use (spec Decision 2):
  [label](https://url)  link, parsed from the raw text; https with a host, no quotes,
                        angle brackets, backslashes, backticks, whitespace or controls
  **bold**              paired within the escaped text; an unpaired ** stays literal
  newline               <br>
Everything else is escaped text. Labels are literal: markup inside them is not parsed.
"""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from django.conf import settings
from django.utils.html import escape, format_html
from django.utils.safestring import SafeString, mark_safe

_LINK = re.compile(r"\[([^\[\]\n]*)\]\(([^()\n]*)\)")
_BOLD = re.compile(r"\*\*(.+?)\*\*")
_TOKEN = re.compile(r"\x00(\d+)\x00")
_URL_FORBIDDEN = re.compile(r"[\s\"'<>\\`\x00-\x1f\x7f]")
_SECTION_ID = re.compile(r"^[a-z][a-z0-9-]*$")


def validate_url(url: str) -> str:
    """Return url if it is a safe https link, else raise ValueError."""
    if not url or _URL_FORBIDDEN.search(url):
        raise ValueError(f"link URL is empty or has a forbidden character: {url!r}")
    parts = urlsplit(url)
    if parts.scheme != "https" or not parts.hostname:
        raise ValueError(f"link URL must be https:// with a host: {url!r}")
    return url


def render_inline(text: str) -> SafeString:
    """Render the inline markup grammar to safe HTML (see the module docstring)."""
    if "\x00" in text:
        raise ValueError("content may not contain NUL characters")
    anchors: list[str] = []

    def stash(match: re.Match[str]) -> str:
        label, url = match.group(1), match.group(2)
        if not label.strip():
            raise ValueError(f"link has an empty label: {match.group(0)!r}")
        anchors.append(format_html('<a href="{}">{}</a>', validate_url(url), label))
        return f"\x00{len(anchors) - 1}\x00"

    # Links become opaque tokens before escaping, so a URL never meets the bold regex
    # and bold may still wrap a whole link.
    staged = _LINK.sub(stash, text)
    if "](" in staged:
        raise ValueError(f"malformed link in: {text!r}")
    html = escape(staged)
    html = _BOLD.sub(r"<strong>\1</strong>", html)
    html = html.replace("\n", "<br>")
    html = _TOKEN.sub(lambda m: anchors[int(m.group(1))], html)
    # Safe: every byte came from escape(), format_html() or the three literal tags above.
    return mark_safe(html)


@dataclass(frozen=True)
class Details:
    summary: str
    paragraphs: tuple[SafeString, ...]


@dataclass(frozen=True)
class Row:
    cells: tuple[SafeString, ...]
    badge: str = ""
    details: Details | None = None

    @property
    def width(self) -> int:
        return len(self.cells) + (1 if self.details else 0)


@dataclass(frozen=True)
class Section:
    id: str
    title: str
    columns: tuple[str, ...]
    rows: tuple[Row, ...]


@dataclass(frozen=True)
class Person:
    name: str
    intro: str
    description: str
    ask: str
    contact_text: str
    contact_url: str
    github_url: str


@dataclass(frozen=True)
class Site:
    person: Person
    sections: tuple[Section, ...]


_PERSON_KEYS = {"name", "intro", "description", "ask", "contact_text", "contact_url", "github_url"}


def _table(value: object, where: str, required: set[str], optional: frozenset = frozenset()):
    if not isinstance(value, dict):
        raise ValueError(f"{where}: expected a table")
    unknown = set(value) - required - optional
    if unknown:
        raise ValueError(f"{where}: unknown key(s) {sorted(unknown)}")
    missing = required - set(value)
    if missing:
        raise ValueError(f"{where}: missing key(s) {sorted(missing)}")
    return value


def _text(value: object, where: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{where}: expected non-empty text")
    return value


def _texts(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{where}: expected a non-empty list")
    return [_text(item, f"{where}[{i}]") for i, item in enumerate(value)]


def _row(raw: object, where: str, width: int) -> Row:
    raw = _table(raw, where, {"cells"}, frozenset({"badge", "details"}))
    details = None
    if "details" in raw:
        d = _table(raw["details"], f"{where}.details", {"summary", "paragraphs"})
        details = Details(
            summary=_text(d["summary"], f"{where}.details.summary"),
            paragraphs=tuple(
                render_inline(p) for p in _texts(d["paragraphs"], f"{where}.details.paragraphs")
            ),
        )
    row = Row(
        cells=tuple(render_inline(c) for c in _texts(raw["cells"], f"{where}.cells")),
        badge=_text(raw["badge"], f"{where}.badge") if "badge" in raw else "",
        details=details,
    )
    if row.width != width:
        raise ValueError(f"{where}: width {row.width} does not match {width} columns")
    return row


def _section(raw: object, where: str) -> Section:
    raw = _table(raw, where, {"id", "title", "columns", "rows"})
    section_id = raw["id"]
    if not isinstance(section_id, str) or not _SECTION_ID.match(section_id):
        raise ValueError(f"{where}: id {section_id!r} must match {_SECTION_ID.pattern}")
    columns = tuple(_texts(raw["columns"], f"{section_id}.columns"))
    rows = raw["rows"]
    if not isinstance(rows, list) or not rows:
        raise ValueError(f"{section_id}: rows must be a non-empty list")
    return Section(
        id=section_id,
        title=_text(raw["title"], f"{section_id}.title"),
        columns=columns,
        rows=tuple(_row(r, f"{section_id}.rows[{i}]", len(columns)) for i, r in enumerate(rows)),
    )


def load_site(path: Path) -> Site:
    """Load and validate the content file; raise ValueError on any defect."""
    with open(path, "rb") as fh:
        data = _table(tomllib.load(fh), "file", {"person", "sections"})
    raw_person = _table(data["person"], "person", _PERSON_KEYS)
    person = Person(**{key: _text(raw_person[key], f"person.{key}") for key in _PERSON_KEYS})
    validate_url(person.contact_url)
    validate_url(person.github_url)
    raw_sections = data["sections"]
    if not isinstance(raw_sections, list) or not raw_sections:
        raise ValueError("sections: expected at least one section")
    sections = tuple(_section(s, f"sections[{i}]") for i, s in enumerate(raw_sections))
    seen: set[str] = set()
    for section in sections:
        if section.id in seen:
            raise ValueError(f"duplicate section id {section.id!r}")
        seen.add(section.id)
    return Site(person=person, sections=sections)


def get_site() -> Site:
    return load_site(settings.SITE_CONTENT)
