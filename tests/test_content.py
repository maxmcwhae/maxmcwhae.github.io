"""Content loader contract (spec Decision 2): strict keys, consistent widths, https links."""

import textwrap

import pytest
from django.conf import settings

from homepage.content import load_site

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

PERSON = """\
[person]
name = "N"
intro = "I"
description = "D"
ask = "A"
contact_text = "C"
contact_url = "https://e.org/c"
github_url = "https://github.com/x"
"""

GOOD_SECTION = """
[[sections]]
id = "me"
title = "Me"
columns = ["Field", "Detail"]
rows = [{ cells = ["Age", "33"] }]
"""


def write(tmp_path, body, person=PERSON):
    path = tmp_path / "site.toml"
    path.write_text(person + textwrap.dedent(body))
    return path


def test_real_content_loads():
    assert len(load_site(settings.SITE_CONTENT).sections) == 11


def test_section_order():
    assert [s.id for s in load_site(settings.SITE_CONTENT).sections] == ORDER


def test_every_row_width_matches_columns():
    for section in load_site(settings.SITE_CONTENT).sections:
        for row in section.rows:
            assert row.width == len(section.columns), (section.id, row)


def test_minimal_valid_file_loads(tmp_path):
    site = load_site(write(tmp_path, GOOD_SECTION))
    assert site.person.name == "N"
    assert site.sections[0].rows[0].cells == ("Age", "33")


def test_details_count_towards_width(tmp_path):
    body = """
    [[sections]]
    id = "terms"
    title = "Terms"
    columns = ["Term", "Definition"]

    [[sections.rows]]
    cells = ["AI"]
    [sections.rows.details]
    summary = "Definition"
    paragraphs = ["x"]
    """
    row = load_site(write(tmp_path, body)).sections[0].rows[0]
    assert row.width == 2
    assert row.details.summary == "Definition"


def test_width_mismatch_raises(tmp_path):
    body = GOOD_SECTION.replace('["Age", "33"]', '["Age"]')
    with pytest.raises(ValueError, match="width"):
        load_site(write(tmp_path, body))


def test_duplicate_section_ids_raise(tmp_path):
    with pytest.raises(ValueError, match="duplicate"):
        load_site(write(tmp_path, GOOD_SECTION + GOOD_SECTION))


def test_unknown_key_raises(tmp_path):
    body = GOOD_SECTION.replace('["Age", "33"] }', '["Age", "33"], detials = "x" }')
    with pytest.raises(ValueError, match="detials"):
        load_site(write(tmp_path, body))


def test_bad_section_id_raises(tmp_path):
    with pytest.raises(ValueError, match="id"):
        load_site(write(tmp_path, GOOD_SECTION.replace('id = "me"', 'id = "Me Section"')))


def test_non_https_contact_raises(tmp_path):
    person = PERSON.replace("https://e.org/c", "http://e.org/c")
    with pytest.raises(ValueError, match="https"):
        load_site(write(tmp_path, GOOD_SECTION, person=person))


def test_missing_person_key_raises(tmp_path):
    person = PERSON.replace('intro = "I"\n', "")
    with pytest.raises(ValueError, match="intro"):
        load_site(write(tmp_path, GOOD_SECTION, person=person))


def test_empty_rows_raise(tmp_path):
    body = GOOD_SECTION.replace('rows = [{ cells = ["Age", "33"] }]', "rows = []")
    with pytest.raises(ValueError, match="rows"):
        load_site(write(tmp_path, body))
