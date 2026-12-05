# Spec — maxmcwhae.com as a Django site, exported static to GitHub Pages

Date: 2026-12-06 · Path: **architectural** (new project on a new stack) · Platform:
`platforms/django-htmx.md` · Status: **approved by the user 2026-12-06** (after review `criticisms-and-suggestions-20261206-0712.md`)

## Purpose and audience

maxmcwhae.com is Max McWhae's one-page profile. Visitors are AI safety organisers,
fellowship reviewers, collaborators and meetup attendees, mostly arriving on a phone
from a shared link. They should learn who Max is in five seconds, be able to check his
credentials, and know how to get in touch.

## Approved inputs (from the user, 2026-12-06)

- Stack: **Django is the user's explicit instruction**: "use the-third-attractor
  harness and django tools section to redo this whole website as django webapp". Keeping
  Astro was weighed (review `criticisms-and-suggestions-20261206-0712.md` S1) and is
  out of scope unless the user reopens it.
- Content: the Task 1 rewrite now in `site/src/bio.md`. Every category is a table,
  with expandable definitions (Key Terms, Pedigree) and an expand-all control. Old
  "AI Safety & Community" table folded in. AI Safety Forum is **Sydney** 2026. The
  BlueDot sprint links to github.com/maxmcwhae. GitHub is github.com/maxmcwhae; mcawezome
  appears nowhere.
- Hosting: **static export to GitHub Pages**, same domain, nothing live until the user
  says push.
- Tip 1, five-second test: name → intro line "AI safety community builder and
  mathematics student in Perth, Western Australia." → ask + contact → expand-all → Me →
  Community Builder → Pedigree → Conferences Attended → Student → Technical Skills →
  Education → Experience → Links → Key Terms (glossary, last).
- Tip 2, clear ask + contact: "Open to collaboration, workshop facilitation, meetup
  speakers, and connecting with the Australian AI safety community." followed by
  "Get in touch on LinkedIn" linking to linkedin.com/in/max-mcwhae-1bb983102. No email.
- Tip 6, phones first: at ≤ 500px wide every table row stacks (label line, then the
  content full width); desktop keeps tables; two-column tables share one label width.
- Tip 3, proof links (each fetched 2026-12-06, HTTP 200, title checked):
  | Name | URL |
  |---|---|
  | Kairos Pathfinder | https://pathfinder.kairos-project.org/ |
  | BlueDot Technical AI Safety | https://bluedot.org/courses/technical-ai-safety |
  | BlueDot Technical AI Safety Project Sprint | https://bluedot.org/courses/technical-ai-safety-project |
  | ARENA | https://www.arena.education/ |
  | NeurIPS 2026 | https://neurips.cc/Conferences/2026 |
  | AI Safety Forum 2026 | https://mathematical-research-institute.sydney.edu.au/event/ai-safety-forum-2026/ |
  | EAGx Australasia | https://www.effectivealtruism.org/ea-global/events/eagxaustralasia-2026 |
  | AJCAI 2025 | https://easychair.org/cfp/AJCAI2025 (ajcai2025.org has expired; the CFP page is the surviving official listing) |
  | AI Safety Unconference | https://aisum25.pages.dev/ |

## Decisions

1. **Django 5.2 LTS** (5.2.20, Python 3.10–3.14) on uv-managed CPython 3.14.
2. **Content lives in `content/site.toml`** (stdlib `tomllib`), loaded into frozen
   dataclasses by `homepage/content.py`, which validates it: unique section ids, every
   row's cell count (+ 1 if it has details) equals its column count, links are
   `https://` only. One partial (`_table.html`) renders every section, so consistency
   is structural. Inline markup grammar, nothing else is markup:
   - `[label](url)`: the link is parsed from the **raw** text. `url` must parse
     (`urllib.parse`) with scheme `https`, a host, and no whitespace, `"`, `'`, `<`,
     `>`, `\` or backtick, otherwise `ValueError`. Label and URL are escaped
     separately; `label` may not contain `[`, `]` or a nested link.
   - `**bold**` pairs within the escaped non-link text; an unpaired `**` stays literal.
   - newline → `<br>`. Everything else, including `<script>`, quotes and stray brackets,
     is escaped text. Tests feed attribute-breaking and script-like input (labels and URLs
     with quotes and angle brackets, `javascript:` and `data:` URLs, unclosed `[`/`**`)
     and assert the output has no tag but `a`, `strong` and `br`, and no `on*=`
     attribute.
   Rejected: models + admin + fixtures (migrations, an
   admin login and a dumpdata round-trip for a site one person edits by hand);
   templates only (ten hand-written tables drift apart).
3. **No database, no HTMX, no forms.** `DATABASES = {}`; `INSTALLED_APPS` =
   staticfiles + `homepage`. Native `<details>` provides disclosure; ~20 lines of
   vanilla JS provide expand-all. No hx view exists, so platform traps 1–5 do not
   arise; a test asserts no `hx-` attribute is rendered. CSRF wiring deferred until the
   first form. Upgrade trigger: the first server-side feature (form, search, live data)
   reopens the **hosting** decision before it is built, since a static export cannot
   run it.
4. **Static export with `manage.py freeze --out DIR`.** `collectstatic` →
   `ManifestStaticFilesStorage` (hashed names, strict) → `django.test.Client` renders
   `/` to `index.html` and a missing path to `404.html` (status 404) → copies static
   files to `DIR/static/` and `public/` (CNAME, robots.txt) to `DIR/` → writes a
   `.freeze` marker. It refuses a non-empty `DIR` that lacks the marker, and refuses
   `DEBUG=True`. Existing exporters were checked on PyPI on 2026-12-06.
   django-distill 4.0.6 could do the job (404 via `distill_status_codes`), but it
   replaces `path()` with `distill_path()` in the URLconf and adds a dependency for two
   pages. django-bakery 0.14.0 pulls in boto3, botocore and fsspec for S3 publishing. The
   custom command uses only Django's own test client and `collectstatic`. Upgrade
   trigger: more than a handful of pages, or parameterised URLs → switch to
   django-distill.
5. **Settings from `os.environ`.** `DJANGO_DEBUG=1` for local dev only; `SECRET_KEY` from
   `DJANGO_SECRET_KEY`, else random per process (it signs nothing in a static export;
   no secret is ever committed).
6. **Deploy**: `.github/workflows/deploy.yml` → `actions/checkout@v7`,
   `astral-sh/setup-uv@v10`, `uv sync --frozen`, `./gate.sh --full` (browser tests
   included, against the same `_site/` it then uploads), `actions/upload-pages-artifact@v5`,
   `actions/deploy-pages@v5`. Deploy depends on the build job, so no revision reaches Pages
   without passing the browser tests (review S2).
7. **Gate deviations from the platform file**, all because production is static files
   on Pages and no Django process runs there:
   - `migrate --check`: dropped, because there is no database. `makemigrations --check`
     stays and fails if a model ever appears.
   - `check --deploy`: dropped. Its HSTS, SSL and cookie settings govern a running
     Django and have no effect on Pages.
   - gunicorn + WhiteNoise prod-serve: replaced by a static file server over the frozen
     export, the same thing Pages serves.
   Kept: ruff, `check`, `makemigrations --check`, pytest, a hashed static asset → 200,
   the styled 404, Playwright with console and `pageerror` failing, and the
   `string_if_invalid` marker test.
8. **The Astro `site/` is removed** in F8, only after the Django export reaches parity
   (F1–F7 pass). Git history keeps it.

## Behaviour (acceptance criteria)

- `/` renders, in order: the header (`#name`, `#intro`, `#ask` containing the `#contact`
  link, `#expand-all`), then sections with ids `me, community-builder, workshops, pedigree,
  conferences, student, technical-skills, education, experience, links, key-terms`.
- Every section is a `<table class="cols-N">` with `scope="col"` headers and explicit
  ARIA table roles, so semantics survive the phone layout's `display: block`.
- Disclosures: 6 `<details>`: 3 under Key Terms, 3 under Pedigree. ARENA shows an "In
  progress" badge while collapsed. Expand-all is hidden without JS. With JS it opens
  every disclosure, then reads "Collapse all", and its label follows manual toggles.
- Phone (390px): no horizontal overflow; in every table the second cell starts below
  the first. Desktop (1100px): cells share a row; the second column of every 2-column
  table starts at the same x.
- Each proof link above appears as an `<a>` on its name; github.com/maxmcwhae appears and
  "mcawezome" does not.
- `freeze` output has `index.html`, `404.html` (styled, links home), `CNAME`
  (`maxmcwhae.com`), `robots.txt`, `static/homepage/site.<hash>.css` referenced by
  `index.html`, and no unhashed CSS reference.
- No console errors or page errors on load. The `string_if_invalid` marker never renders.

## Out of scope

Photo, Open Graph card, JSON-LD, print stylesheet, analytics, blog, contact form, email
address, link-rot checker (tips not chosen; candidates for later).
