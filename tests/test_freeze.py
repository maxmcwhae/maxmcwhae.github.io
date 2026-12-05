"""Static export (spec Decision 4): `manage.py freeze --out DIR`."""

import re

import pytest
from django.conf import settings
from django.core.management import CommandError, call_command
from django.test import override_settings

HASHED_CSS = re.compile(r'href="(/static/homepage/site\.[0-9a-f]{12}\.css)"')


@pytest.fixture
def out(tmp_path):
    target = tmp_path / "site"
    call_command("freeze", out=str(target), verbosity=0)
    return target


def test_writes_expected_files(out):
    for name in ["index.html", "404.html", "CNAME", "robots.txt", ".freeze"]:
        assert (out / name).is_file(), name
    assert (out / "CNAME").read_text().strip() == "maxmcwhae.com"
    names = [p.name for p in (out / "static" / "homepage").iterdir()]
    assert any(re.fullmatch(r"site\.[0-9a-f]{12}\.css", n) for n in names), names


def test_index_references_existing_hashed_css(out):
    (href,) = HASHED_CSS.findall((out / "index.html").read_text())
    assert (out / href.lstrip("/")).is_file()


def test_no_unhashed_css_reference(out):
    assert 'href="/static/homepage/site.css"' not in (out / "index.html").read_text()


def test_404_html_is_styled(out):
    page = (out / "404.html").read_text()
    (href,) = HASHED_CSS.findall(page)
    assert (out / href.lstrip("/")).is_file()
    assert 'href="/">Back home</a>' in page


def test_index_matches_live_render(out, client):
    assert (out / "index.html").read_bytes() == client.get("/").content


def test_refuses_non_freeze_dir(tmp_path):
    target = tmp_path / "precious"
    target.mkdir()
    (target / "keep").write_text("do not delete")
    with pytest.raises(CommandError, match="not a previous freeze"):
        call_command("freeze", out=str(target), verbosity=0)
    assert (target / "keep").read_text() == "do not delete"


def test_refuses_debug(tmp_path):
    with override_settings(DEBUG=True), pytest.raises(CommandError, match="DEBUG"):
        call_command("freeze", out=str(tmp_path / "site"), verbosity=0)
    assert not (tmp_path / "site").exists()


@pytest.mark.parametrize("which", ["project", "parent"])
def test_refuses_project_dir_or_its_parent(which):
    target = settings.BASE_DIR if which == "project" else settings.BASE_DIR.parent
    with pytest.raises(CommandError, match="contains the project"):
        call_command("freeze", out=str(target), verbosity=0)


def test_rerun_replaces_previous_freeze(out):
    (out / "stale.txt").write_text("old")
    call_command("freeze", out=str(out), verbosity=0)
    assert not (out / "stale.txt").exists()
    assert (out / "index.html").is_file()
