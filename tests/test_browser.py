"""Browser behaviour and layout on the frozen export, served statically (F4, F5)."""

import re
import urllib.request

import pytest
from playwright.sync_api import expect

pytestmark = pytest.mark.browser

DESKTOP = {"width": 1100, "height": 900}
PHONE = {"width": 390, "height": 844}


@pytest.fixture
def open_page(site_url, browser):
    """Open a page of the frozen site; returns (page, errors) where errors collects
    console errors and uncaught page errors."""
    contexts = []

    def _open(viewport, path="/", javascript=True):
        context = browser.new_context(viewport=viewport, java_script_enabled=javascript)
        contexts.append(context)
        page = context.new_page()
        errors: list[str] = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(site_url + path)
        return page, errors

    yield _open
    for context in contexts:
        context.close()


@pytest.mark.parametrize("viewport", [DESKTOP, PHONE], ids=["desktop", "phone"])
def test_no_console_errors(open_page, viewport):
    page, errors = open_page(viewport)
    page.wait_for_load_state("load")
    expect(page.locator("#expand-all")).to_be_visible()
    assert errors == []


def test_expand_all_opens_and_closes(open_page):
    page, _ = open_page(DESKTOP)
    button = page.locator("#expand-all")
    opened = page.locator("main details[open]")
    expect(page.locator("main details")).to_have_count(6)
    expect(button).to_have_text("Expand all")
    expect(opened).to_have_count(0)
    button.click()
    expect(opened).to_have_count(6)
    expect(button).to_have_text("Collapse all")
    button.click()
    expect(opened).to_have_count(0)
    expect(button).to_have_text("Expand all")


def test_expand_all_label_follows_manual_toggles(open_page):
    page, _ = open_page(DESKTOP)
    summaries = page.locator("main details > summary")
    for summary in summaries.all():
        summary.click()
    expect(page.locator("#expand-all")).to_have_text("Collapse all")
    summaries.first.click()
    expect(page.locator("#expand-all")).to_have_text("Expand all")


def test_expand_all_hidden_nojs(open_page):
    page, _ = open_page(DESKTOP, javascript=False)
    expect(page.locator("#expand-all")).to_be_hidden()
    first = page.locator("main details").first
    first.locator("summary").click()
    expect(first).to_have_attribute("open", "")


def test_hashed_asset_served(site_url, frozen_site):
    html = (frozen_site / "index.html").read_text()
    (href,) = re.findall(r'href="(/static/homepage/site\.[0-9a-f]{12}\.css)"', html)
    with urllib.request.urlopen(site_url + href) as response:
        assert response.status == 200
        assert "text/css" in response.headers["Content-Type"]


def test_404_page_renders_styled(open_page):
    page, errors = open_page(DESKTOP, path="/404.html")
    expect(page.locator("#not-found")).to_have_text("404")
    background = page.evaluate(
        "getComputedStyle(document.documentElement).getPropertyValue('--bg').trim()"
    )
    assert background in {"#fdfdfb", "#121212"}
    assert errors == []
