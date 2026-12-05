"""Blog: posts from writing/, index, post pages, and their place in the export."""

from pathlib import Path

import pytest
from django.conf import settings
from django.core.management import call_command
from htmltree import norm, parse

from homepage.blog import load_post, load_posts

POSTS = sorted(Path(settings.WRITING_DIR).glob("*.md"))


def test_eleven_posts_load():
    assert len(POSTS) == 11
    assert len(load_posts(Path(settings.WRITING_DIR))) == 11


@pytest.mark.parametrize("path", POSTS, ids=lambda p: p.stem)
def test_post_sections_in_order(path):
    body = path.read_text().split("\n---\n", 1)[1]
    human = body.index("\n## Human-Written-For-Humans\n")
    llm = body.index("\n## LLM-Written-For-Humans\n")
    assert human < llm
    assert body[human:llm].strip() == "## Human-Written-For-Humans"  # left blank
    main = body[llm : body.find("\n## LLM-to-read") if "## LLM-to-read" in body else None]
    assert main.count("\n## ") == 1, "main-section headings are nested under the LLM heading"


def test_front_matter_rejects_unknown_key(tmp_path):
    bad = tmp_path / "x.md"
    bad.write_text('---\ntitle: "T"\ndate: 2026-01-01\ndescription: "D"\nauthor: me\n---\nbody\n')
    with pytest.raises(ValueError, match="unknown keys"):
        load_post(bad)


def test_index_lists_every_post(client):
    response = client.get("/blog/")
    assert response.status_code == 200
    tree = parse(response.content.decode())
    links = [a.attrs["href"] for a in tree.by_id("posts").iter("a")]
    assert sorted(links) == sorted(f"/blog/{p.stem}/" for p in POSTS)


@pytest.mark.parametrize("path", POSTS, ids=lambda p: p.stem)
def test_post_page_renders(client, path):
    response = client.get(f"/blog/{path.stem}/")
    assert response.status_code == 200
    body = response.content.decode()
    assert b"@@INVALID" not in response.content
    tree = parse(body)
    article = tree.by_id("post")
    headings = [norm(h.text()) for h in article.iter("h2")]
    assert headings[:2] == ["Human-Written-For-Humans", "LLM-Written-For-Humans"]
    post = load_post(path)
    assert norm(next(article.iter("h1")).text()) == post.title


def test_unknown_post_is_404(client):
    assert client.get("/blog/no-such-post/").status_code == 404


def test_home_links_to_blog(client):
    tree = parse(client.get("/").content.decode())
    assert [a.attrs["href"] for a in tree.by_id("blog-link").iter("a")] == ["/blog/"]


def test_freeze_writes_blog(tmp_path):
    out = tmp_path / "site"
    call_command("freeze", out=str(out), verbosity=0)
    assert (out / "blog" / "index.html").is_file()
    for p in POSTS:
        assert (out / "blog" / p.stem / "index.html").is_file(), p.stem
