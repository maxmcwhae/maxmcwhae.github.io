"""Blog posts: Markdown files in writing/ with a small front-matter block.

Front matter is `key: value` lines (values optionally double-quoted) between `---`
fences; title, date and description are required. The files are the site owner's own
writing, rendered with Python-Markdown (tables, fenced code).
"""

import datetime
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import markdown
from django.conf import settings
from django.utils.safestring import SafeString, mark_safe

REQUIRED = ("title", "date", "description")
OPTIONAL = ("series",)


@dataclass(frozen=True)
class Post:
    slug: str
    title: str
    date: datetime.date
    description: str
    series: str
    html: SafeString


def _front_matter(text: str, name: str) -> tuple[dict[str, str], str]:
    if not text.startswith("---\n"):
        raise ValueError(f"{name}: missing front matter")
    end = text.index("\n---\n", 4)
    meta = {}
    for line in text[4:end].splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            raise ValueError(f"{name}: bad front-matter line {line!r}")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] == '"':
            value = value[1:-1].replace('\\"', '"')
        meta[key.strip()] = value
    unknown = set(meta) - set(REQUIRED) - set(OPTIONAL)
    missing = set(REQUIRED) - set(meta)
    if unknown or missing:
        raise ValueError(f"{name}: unknown keys {sorted(unknown)}, missing {sorted(missing)}")
    return meta, text[end + 5 :]


def load_post(path: Path) -> Post:
    meta, body = _front_matter(path.read_text(encoding="utf-8"), path.name)
    html = markdown.markdown(body, extensions=["tables", "fenced_code"], output_format="html")
    return Post(
        slug=path.stem,
        title=meta["title"],
        date=datetime.date.fromisoformat(meta["date"]),
        description=meta["description"],
        series=meta.get("series", ""),
        html=mark_safe(html),
    )


def load_posts(directory: Path) -> list[Post]:
    posts = [load_post(p) for p in directory.glob("*.md")]
    return sorted(posts, key=lambda p: (-p.date.toordinal(), p.title))


@cache
def get_posts() -> tuple[Post, ...]:
    return tuple(load_posts(Path(settings.WRITING_DIR)))
