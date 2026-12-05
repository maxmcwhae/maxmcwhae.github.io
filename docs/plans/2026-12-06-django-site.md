# Plan — maxmcwhae.com on Django, exported static to GitHub Pages

**Goal:** replace the Astro site with a Django 5.2 LTS site whose frozen export is
deployed to GitHub Pages, matching `docs/specs/2026-12-06-django-site.md` (approved).

**Architecture:** one Django app (`homepage`) renders one page from `content/site.toml`
through one table partial. A `freeze` management command collects hashed static files
and renders `/` and the 404 page with Django's test client into a directory that
GitHub Actions uploads to Pages after the full gate passes.

**Tech stack:** Python 3.14 (uv-managed) · Django 5.2 LTS · pytest + pytest-django ·
pytest-playwright (driving installed Google Chrome) · ruff · GitHub Actions.

**Spec:** `docs/specs/2026-12-06-django-site.md` · **Execution mode:** inline (the user
chose one evaluator at the end; no per-task subagents) · build starts right after this
plan (the user waived the plan-review pause).

## Global constraints (verbatim from the spec)
- Django 5.2 LTS on uv-managed CPython 3.14; `uv add`, never hand-pins.
- No database (`DATABASES = {}`), no HTMX, no forms; `INSTALLED_APPS` = staticfiles + homepage.
- Settings from `os.environ`; no secret is ever committed.
- Links in content are `https://` only; inline markup is `[label](url)`, `**bold**`, newline.
- Section order: me, community-builder, pedigree, conferences, student,
  technical-skills, education, experience, links, key-terms.
- Phone ≤ 500px stacks rows; desktop keeps tables; `cols-2` tables share a label width.
- Nothing is pushed; commits go to branch `django-site` only.

## Review focus: inputs the spec implies, which bite real users, each with an owning test
1. Content typos (a misspelt key, a missing cell, an `http://` link) → F2 strict loader
   tests (`unknown_key`, `width_mismatch`, `non_https`).
2. Hostile or odd text in cells (quotes, `<script>`, a stray `[` or `**`) → F2
   `test_inline.py` adversarial tests.
3. A phone narrower than 400px → F5 `test_phone_layout_stacks_rows` (no horizontal
   overflow).
4. A visitor with JavaScript off → F4 `test_expand_all_hidden_nojs`.
5. A stale or wrong export reaching Pages (an unhashed asset, a missing 404, a wrong
   CNAME) → F7 freeze tests, with CI running the full gate before deploy.

## File structure
| Path | Single responsibility |
|---|---|
| `pyproject.toml`, `uv.lock`, `.python-version` | dependencies, tool config, interpreter pin |
| `init.sh` | idempotent setup (uv sync; Chromium only if Chrome is absent) |
| `gate.sh` | `--fast` / `--full` checks, `ALL GREEN` / `FAILED:` contract |
| `manage.py`, `config/settings.py`, `config/urls.py`, `config/wsgi.py` | Django wiring |
| `config/settings_test.py` | test-only settings (`string_if_invalid` marker) |
| `content/site.toml` | every word on the page |
| `homepage/content.py` | `render_inline`, `validate_url`, dataclasses, `load_site`, `get_site` |
| `homepage/views.py` | `home`, `page_not_found` |
| `homepage/templates/homepage/{base,home,_table,404}.html` | markup |
| `homepage/static/homepage/{site.css,site.js,favicon.svg}` | style, expand-all, icon |
| `homepage/management/commands/freeze.py` | static export |
| `public/{CNAME,robots.txt}` | copied verbatim to the export root |
| `tests/conftest.py` | session collectstatic, frozen-site and static-server fixtures |
| `tests/test_{settings,inline,content,home,freeze,browser}.py` | one file per unit |
| `.github/workflows/deploy.yml` | init → full gate → upload `_site` → deploy |

## Interfaces (produced → consumed)
- `homepage.content.validate_url(url: str) -> str`: returns `url` or raises `ValueError`.
- `homepage.content.render_inline(text: str) -> SafeString`: grammar in the spec.
- Frozen dataclasses: `Details(summary: str, paragraphs: tuple[SafeString, ...])` ·
  `Row(cells: tuple[SafeString, ...], badge: str = "", details: Details | None = None)`
  with `Row.width` · `Section(id, title, columns: tuple[str, ...], rows: tuple[Row, ...])`
  · `Person(name, intro, description, ask, contact_text, contact_url, github_url)` ·
  `Site(person: Person, sections: tuple[Section, ...])`.
- `homepage.content.load_site(path: Path) -> Site` (raises `ValueError`) ·
  `get_site() -> Site` (reads `settings.SITE_CONTENT`).
- `homepage.views.home(request)` → `homepage/home.html` with `{"site": Site}` ·
  `page_not_found(request, exception)` → `homepage/404.html`, status 404.
- `manage.py freeze --out DIR` (default `_site`); settings `SITE_CONTENT`, `PUBLIC_DIR`,
  `STATIC_ROOT = BASE_DIR / ".staticfiles"`.
- Test fixtures: `collected_static` (session, autouse) · `frozen_site -> Path` (uses
  `$FROZEN_SITE_DIR` when set, else freezes to a tmp dir) · `site_url -> str` (a
  `ThreadingHTTPServer` on 127.0.0.1:0 serving `frozen_site`).

## Tasks

Execution order: F1, F2, F3, **F7**, F4, F5, F6, F8. This is a plan fix made
2026-12-06 after F3: the F4/F5 browser fixtures serve the frozen export, so they need
F7's `freeze` command first. `features.json` keeps its order, since items are never
reordered.

### F1 — scaffold
- [x] Install uv (`brew install uv`); `uv init --bare`, `uv python pin 3.14`,
  `uv add "django>=5.2,<5.3"`, `uv add --dev pytest pytest-django pytest-playwright ruff`.
- [x] Red: `tests/test_settings.py` with `test_no_database` (default ENGINE is
  `django.db.backends.dummy`), `test_installed_apps_minimal` (exactly
  `["django.contrib.staticfiles", "homepage"]`), `test_debug_off_by_default`,
  `test_manifest_static_storage`, `test_secret_key_not_committed` (two fresh processes
  print different keys; `"django-insecure"` absent from `config/`). Run → fails at import.
- [x] Green: `manage.py`, `config/*`, `homepage/{__init__,apps}.py`, `init.sh`, `gate.sh`,
  `.gitignore` (`.venv/ _site/ .staticfiles/ artifacts/ __pycache__/ .pytest_cache/
  .ruff_cache/`). `./gate.sh --fast` → `ALL GREEN`. Commit.

### F2 — content model
- [x] Red, `tests/test_inline.py`: `test_plain_text_is_escaped`
  (`<script>alert(1)</script> & "q"` → `&lt;script&gt;alert(1)&lt;/script&gt; &amp;
  &quot;q&quot;`) · `test_link_renders_anchor` · `test_bold` · `test_bold_link`
  (`**[T](https://e.org/)** · y` → `<strong><a href="https://e.org/">T</a></strong> · y`)
  · `test_newline_becomes_br` · `test_unpaired_bold_stays_literal` (`2 ** 3`) ·
  `test_rejects_non_https` (`http://e.org`, `javascript:alert(1)`, `data:text/html,x`,
  `//e.org`, `https:///x`) · `test_rejects_attribute_breaking_url`
  (`https://e.org/" onmouseover="x`, `https://e.org/<x>`) · `test_label_is_escaped` ·
  `test_unclosed_bracket_stays_literal` · `test_rejects_empty_label` ·
  `test_adversarial_inputs_yield_only_allowed_tags` (parse output with `html.parser`;
  tags ⊆ {a, strong, br}; `a` has only `href`; no `on*` attribute) · `test_returns_safe_string`.
- [x] Red, `tests/test_content.py`: `test_real_content_loads` (10 sections) ·
  `test_section_order` · `test_every_row_width_matches_columns` · `test_width_mismatch_raises`
  · `test_duplicate_section_ids_raise` · `test_unknown_key_raises` ·
  `test_bad_section_id_raises` · `test_non_https_contact_raises` (each bad case is a tmp TOML).
- [x] Green: `homepage/content.py`. Links are stashed as `\x00n\x00` tokens before
  escaping, so bold may wrap a link and a URL never meets the bold regex; `\x00` in input
  → `ValueError`. Write `content/site.toml` from `site/src/bio.md` plus the spec's order,
  intro, ask, contact and proof links. Gate fast → `ALL GREEN`. Commit.

### F3 — page
- [x] Red, `tests/test_home.py`: `test_home_ok` · `test_header` (`#name`, exact `#intro`,
  `#ask` sentence, `#contact` href = LinkedIn, `#expand-all` has `hidden`) ·
  `test_section_order` · `test_tables_have_roles_and_column_counts` · `test_details_counts`
  (3 in key-terms, 3 in pedigree; ARENA badge "In progress") · `test_proof_links` (the 9
  spec pairs as `<a>` with that href and text) · `test_github_link_and_no_mcawezome` ·
  `test_forum_is_sydney` · `test_approved_text_present` (normalised and unescaped) ·
  `test_no_invalid_marker` (home + 404) · `test_no_htmx` (no ` hx-` attribute, no
  `htmx` script) · `test_404_styled` (status 404, hashed CSS link, "Back home" → `/`).
- [x] Green: views, urls, templates, `site.css`, `site.js`, favicon. Gate fast → `ALL GREEN`. Commit.

### F4–F5 — browser behaviour and layout (`tests/test_browser.py`, marker `browser`)
- [x] Red: `test_no_console_errors` (desktop + phone) · `test_expand_all_opens_and_closes`
  · `test_expand_all_label_follows_manual_toggles` (`expect(...).to_have_text`, never a one-off read)
  · `test_expand_all_hidden_nojs` (context without JS: button hidden, a summary
  click still opens its details) · `test_phone_layout_stacks_rows` (390px: `scrollWidth ≤
  innerWidth`; in every table the second cell's top ≥ the first cell's bottom − 1) ·
  `test_desktop_keeps_rows_and_aligns` (1100px: first-row cells share a top; the second
  column's left x is equal across `cols-2` tables) · `test_desktop_and_phone_screenshots` (4 PNGs in
  `artifacts/`, each > 10 kB) · `test_hashed_asset_served` (200) ·
  `test_404_page_renders_styled` (`--bg` custom property resolves).
- [x] Test names are selected by the `features.json` F4/F5 `-k` steps (checked with
  `--collect-only`; renamed 2026-12-06 after the steps missed two tests).
- [x] Green: CSS/JS fixes until green; open the screenshots and look at them. Commit F4,
  then F5.

### F6 — proof links
- [x] Covered by F3's `test_proof_links` / `test_github_link_and_no_mcawezome`. Run the
  F6 steps from `features.json` against a fresh `_site`. Commit only if a fix was needed.

### F7 — freeze and deploy
- [x] Red, `tests/test_freeze.py`: `test_writes_expected_files` (index, 404, CNAME =
  `maxmcwhae.com`, robots, marker, hashed css) · `test_index_references_existing_hashed_css`
  · `test_no_unhashed_css_reference` · `test_404_html_is_styled` ·
  `test_refuses_non_freeze_dir` (sentinel file survives) · `test_refuses_debug` ·
  `test_refuses_repo_root` · `test_rerun_replaces_previous_freeze` (stale file gone).
- [x] Green: `freeze.py`, `public/`; rewrite `.github/workflows/deploy.yml` (checkout@v7,
  setup-uv@v10, `./init.sh`, `./gate.sh --full`, upload-pages-artifact@v5 with `_site`,
  deploy-pages@v5). Gate fast → `ALL GREEN` (full gate after F4/F5, per the execution
  order above). Commit.

### F8 — retire Astro
- [x] `git rm -r site`; README rewritten for the Django workflow (`manage.py freeze`).
  Gate full → `ALL GREEN`. Commit.
- [ ] Then the evaluator pass, the done-review (`ta-review`), final Pulse and
  `ta-pulse preflight`.

Note: F1 and F2 tests (settings, inline, content) are written before their code. F3's
template tests need the content model, so F3 starts after F2 is green.
