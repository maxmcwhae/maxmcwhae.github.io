"""Inline markup grammar (spec Decision 2): links parsed from the raw text, https only,
label and URL escaped separately; **bold**; newline → <br>; everything else is text."""

from html.parser import HTMLParser

import pytest
from django.utils.safestring import SafeString

from homepage.content import render_inline, validate_url


def test_plain_text_is_escaped():
    assert render_inline('<script>alert(1)</script> & "q"') == (
        "&lt;script&gt;alert(1)&lt;/script&gt; &amp; &quot;q&quot;"
    )


def test_link_renders_anchor():
    assert render_inline("see [ARENA](https://www.arena.education/) now") == (
        'see <a href="https://www.arena.education/">ARENA</a> now'
    )


def test_bold():
    assert render_inline("**ARENA** · x") == "<strong>ARENA</strong> · x"


def test_bold_link():
    assert render_inline("**[T](https://e.org/)** · y") == (
        '<strong><a href="https://e.org/">T</a></strong> · y'
    )


def test_newline_becomes_br():
    assert render_inline("a\nb") == "a<br>b"


def test_unpaired_bold_stays_literal():
    assert render_inline("2 ** 3") == "2 ** 3"


@pytest.mark.parametrize(
    "url",
    [
        "http://e.org/",
        "javascript:alert(1)",
        "data:text/html,x",
        "//e.org/",
        "https:///x",
        "ftp://e.org/",
    ],
)
def test_rejects_non_https(url):
    with pytest.raises(ValueError):
        render_inline(f"[x]({url})")


@pytest.mark.parametrize(
    "url",
    [
        'https://e.org/" onmouseover="x',
        "https://e.org/<x>",
        "https://e.org/a'b",
        "https://e.org/a\\b",
        "https://e.org/a`b",
        "https://e.org/a b",
    ],
)
def test_rejects_attribute_breaking_url(url):
    with pytest.raises(ValueError):
        render_inline(f"[x]({url})")


def test_rejects_malformed_link():
    with pytest.raises(ValueError, match="malformed"):
        render_inline("[x](https://e.org/a_(b))")


def test_label_is_escaped():
    assert render_inline("[<b>x</b>](https://e.org/)") == (
        '<a href="https://e.org/">&lt;b&gt;x&lt;/b&gt;</a>'
    )


def test_url_ampersand_is_escaped_in_href():
    assert render_inline("[x](https://e.org/?a=1&b=2)") == (
        '<a href="https://e.org/?a=1&amp;b=2">x</a>'
    )


def test_unclosed_bracket_stays_literal():
    assert render_inline("[oops (https://e.org/)") == "[oops (https://e.org/)"


def test_rejects_empty_label():
    with pytest.raises(ValueError, match="empty"):
        render_inline("[ ](https://e.org/)")


def test_rejects_nul():
    with pytest.raises(ValueError):
        render_inline("a\x00b")


class _TagCollector(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags: list[tuple[str, dict]] = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


ADVERSARIAL = [
    "<img src=x onerror=alert(1)>",
    '"><script>alert(1)</script>',
    "[a](https://e.org/)[b](https://f.org/)<svg onload=1>",
    "**<i>x</i>**",
    "[**x**](https://e.org/)",
    "[a [b](https://e.org/)",
    "**[a](https://e.org/)",
    "x\n<br onclick=1>",
    "&lt;script&gt;",
    "[a](https://e.org/)**b**[c](https://e.org/?q=é)",
]


@pytest.mark.parametrize("text", ADVERSARIAL)
def test_adversarial_inputs_yield_only_allowed_tags(text):
    parser = _TagCollector()
    parser.feed(render_inline(text))
    for tag, attrs in parser.tags:
        assert tag in {"a", "strong", "br"}, (tag, text)
        if tag == "a":
            assert set(attrs) == {"href"}
            assert attrs["href"].startswith("https://")
        else:
            assert attrs == {}


def test_returns_safe_string():
    assert isinstance(render_inline("x"), SafeString)


def test_validate_url_returns_url():
    url = "https://neurips.cc/Conferences/2026"
    assert validate_url(url) == url
