"""The rendered page (spec, Behaviour): header, order, tables, disclosures, links, 404."""

import re

import pytest
from htmltree import norm, parse

ORDER = [
    "me",
    "community-builder",
    "workshops",
    "pedigree",
    "conferences",
    "student",
    "technical-skills",
    "education",
    "experience",
    "links",
    "key-terms",
]
LINKEDIN = "https://www.linkedin.com/in/max-mcwhae-1bb983102"
GITHUB = "https://github.com/maxmcwhae"
PROOF_LINKS = [
    ("Kairos Pathfinder", "https://pathfinder.kairos-project.org/"),
    ("Technical AI Safety", "https://bluedot.org/courses/technical-ai-safety"),
    (
        "Technical AI Safety Project Sprint",
        "https://bluedot.org/courses/technical-ai-safety-project",
    ),
    ("ARENA Curriculum", "https://www.arena.education/"),
    ("NeurIPS", "https://neurips.cc/Conferences/2026"),
    (
        "AI Safety Forum",
        "https://mathematical-research-institute.sydney.edu.au/event/ai-safety-forum-2026/",
    ),
    (
        "EAGx Australasia",
        "https://www.effectivealtruism.org/ea-global/events/eagxaustralasia-2026",
    ),
    ("AJCAI", "https://easychair.org/cfp/AJCAI2025"),
    ("AI Safety Unconference", "https://aisum25.pages.dev/"),
]
APPROVED_ROWS = [
    "Age 33",
    "Gender Male (he/him)",
    "Role Community Builder & Student",
    "University University of Western Australia (UWA)",
    "Founder AI Safety UWA",
    "Mentee Kairos Pathfinder",
    "Executive team member Effective Altruism UWA",
    "Founder and organiser (2026–) Perth AI Safety Meetup",
    "Organiser (2025–) Perth Astral Codex Ten Meetup",
    "2026 NeurIPS, Sydney",
    "2026 AI Safety Forum, Sydney",
    "2023–2026 EAGx Australasia, every year",
    "2025 AJCAI, Canberra",
    "2024, 2025 AI Safety Unconference",
    "Mathematics UWA",
    "ARENA Curriculum Python, AI, AI Safety",
    "Chinese Mandarin Language",
    "Software I write software in Parseltongue (Python), train it with machine learning, "
    "and tell it what to do in English through LLMs and agents.",
    "Code github.com/maxmcwhae",
    "2026– Bachelor of Mathematics (in progress) UWA",
    "2025 Diploma of IT (Advanced Programming — Python, AI & Data Analysis) "
    "North Metropolitan TAFE",
    "2022 Certificate IV in IT (Advanced Programming) North Metropolitan TAFE",
    "2012–2016 BEng Mining Engineering Curtin University",
    "2018–2024 Warehousing, logistics and retail roles",
    "2011–2020 High school mathematics tutor",
    "LinkedIn linkedin.com/in/max-mcwhae-1bb983102",
    "Website maxmcwhae.com",
]
APPROVED_PARAGRAPHS = [
    "Pathfinder is a selective fellowship for students organizing technical AI safety "
    "university groups around the world.",
    "Technical AI Safety Project Sprint · BlueDot Impact A mentored 5-week sprint where I "
    "shipped an original safety research project: github.com/maxmcwhae.",
    "ARENA · Alignment Research Engineer Accelerator A hands-on ML engineering curriculum "
    "for AI safety. I built and trained transformers from scratch, did mechanistic "
    "interpretability, applied RLHF, built LLM benchmarks and agent evals, and explored "
    "alignment science topics like emergent misalignment.",
    "Using evidence and reason to figure out how to benefit others as much as possible, "
    "and taking action on that basis.",
]


@pytest.fixture
def home(client):
    response = client.get("/")
    assert response.status_code == 200
    return response


@pytest.fixture
def tree(home):
    return parse(home.content.decode())


def body_rows(table):
    tbody = table.elements("tbody")[0]
    return tbody.elements("tr")


def row_text(tr):
    return " ".join(norm(td.text()) for td in tr.elements("td"))


def test_home_ok(home):
    assert home["Content-Type"].startswith("text/html")
    assert home.templates[0].name == "homepage/home.html"


def test_meta(tree):
    html = tree.elements("html")[0]
    assert html.attrs["lang"] == "en-AU"
    assert norm(next(tree.iter("title")).text()) == "Max McWhae"
    metas = {m.attrs.get("name"): m.attrs.get("content") for m in tree.iter("meta")}
    assert metas["description"] == (
        "AI safety community builder and mathematics student in Perth, Western Australia."
    )
    assert metas["viewport"] == "width=device-width, initial-scale=1"


def test_header(tree):
    assert norm(tree.by_id("name").text()) == "Max McWhae"
    assert norm(tree.by_id("intro").text()) == (
        "AI safety community builder and mathematics student in Perth, Western Australia."
    )
    ask = tree.by_id("ask")
    assert norm(ask.text()) == (
        "Open to collaboration, workshop facilitation, meetup speakers, and connecting with "
        "the Australian AI safety community. Get in touch on LinkedIn."
    )
    contact = tree.by_id("contact")
    assert contact.tag == "a"
    assert contact.attrs["href"] == LINKEDIN
    assert contact.has_ancestor(ask)
    button = tree.by_id("expand-all")
    assert button.tag == "button"
    assert button.attrs["type"] == "button"
    assert "hidden" in button.attrs


def test_section_order(tree):
    assert [s.attrs["id"] for s in tree.iter("section")] == ORDER


def test_tables_have_roles_and_column_counts(tree):
    for section in tree.iter("section"):
        (table,) = list(section.iter("table"))
        headers = list(table.iter("th"))
        assert table.attrs["class"] == f"cols-{len(headers)}"
        assert table.attrs["role"] == "table"
        assert all(th.attrs == {"scope": "col", "role": "columnheader"} for th in headers)
        rows = body_rows(table)
        assert rows, section.attrs["id"]
        for tr in rows:
            cells = tr.elements("td")
            assert tr.attrs["role"] == "row"
            assert len(cells) == len(headers), (section.attrs["id"], row_text(tr))
            assert all(td.attrs["role"] == "cell" for td in cells)


def test_details_counts(tree):
    assert len(list(tree.by_id("key-terms").iter("details"))) == 3
    assert len(list(tree.by_id("pedigree").iter("details"))) == 3
    assert len(list(tree.iter("details"))) == 6
    badges = [s for s in tree.iter("span") if s.attrs.get("class") == "badge"]
    assert [norm(b.text()) for b in badges] == ["In progress"]
    assert badges[0].has_ancestor(tree.by_id("pedigree"))
    assert [norm(s.text()) for s in tree.iter("summary")] == ["Details"] * 3 + ["Definition"] * 3


def test_proof_links(tree):
    anchors = {(norm(a.text()), a.attrs.get("href")) for a in tree.iter("a")}
    for name, url in PROOF_LINKS:
        assert (name, url) in anchors, name


def test_github_link_and_no_mcawezome(home, tree):
    hrefs = [a.attrs.get("href") for a in tree.iter("a")]
    assert hrefs.count(GITHUB) == 4  # sprint, technical skills, links table, footer
    assert "mcawezome" not in home.content.decode()


def test_forum_is_sydney(tree):
    rows = [row_text(tr) for tr in body_rows(next(tree.by_id("conferences").iter("table")))]
    assert "2026 AI Safety Forum, Sydney" in rows
    assert not any("Melbourne" in r for r in rows)


def test_approved_text_present(tree):
    rows = {row_text(tr) for table in tree.iter("table") for tr in body_rows(table)}
    for expected in APPROVED_ROWS:
        assert expected in rows, expected
    paragraphs = {norm(p.text()) for p in tree.iter("p")}
    for expected in APPROVED_PARAGRAPHS:
        assert expected in paragraphs, expected


@pytest.mark.parametrize(("url", "status"), [("/", 200), ("/no-such-page/", 404)])
def test_no_invalid_marker(client, url, status):
    response = client.get(url)
    assert response.status_code == status
    assert b"@@INVALID" not in response.content


@pytest.mark.parametrize("url", ["/", "/no-such-page/"])
def test_no_htmx(client, url):
    body = client.get(url).content.decode()
    assert not re.search(r"\shx-[a-z-]+=", body)
    assert "htmx" not in body.lower()


def test_static_references_are_hashed(tree):
    css = [n.attrs["href"] for n in tree.iter("link") if n.attrs.get("rel") == "stylesheet"]
    icons = [n.attrs["href"] for n in tree.iter("link") if n.attrs.get("rel") == "icon"]
    scripts = [n.attrs["src"] for n in tree.iter("script")]
    assert len(css) == len(icons) == len(scripts) == 1
    assert re.fullmatch(r"/static/homepage/site\.[0-9a-f]{12}\.css", css[0])
    assert re.fullmatch(r"/static/homepage/favicon\.[0-9a-f]{12}\.svg", icons[0])
    assert re.fullmatch(r"/static/homepage/site\.[0-9a-f]{12}\.js", scripts[0])


def test_404_styled(client):
    response = client.get("/no-such-page/")
    assert response.status_code == 404
    tree = parse(response.content.decode())
    css = [n.attrs["href"] for n in tree.iter("link") if n.attrs.get("rel") == "stylesheet"]
    assert len(css) == 1
    assert re.fullmatch(r"/static/homepage/site\.[0-9a-f]{12}\.css", css[0])
    assert norm(tree.by_id("not-found").text()) == "404"
    link = tree.by_id("home-link")
    assert link.attrs["href"] == "/"
    assert norm(link.text()) == "Back home"


def test_headshot_near_top(tree):
    img = tree.by_id("headshot")
    assert img.has_ancestor(tree.by_id("top"))
    assert re.fullmatch(r"/static/homepage/max-mcwhae\.[0-9a-f]{12}\.jpg", img.attrs["src"])
    assert img.attrs["alt"].startswith("Anime-style portrait of Max McWhae")
