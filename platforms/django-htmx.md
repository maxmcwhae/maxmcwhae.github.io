# platforms/django-htmx.md — Django + HTMX

For the agent. Load when the user's prompt names Django (or Django+HTMX) as the
platform, or — if the prompt names no platform — when the repo has `manage.py`. Load at
most one platform file per project; the prompt outranks the repo marker. Where this
file and the project's `core.md` §1 disagree, §1 wins. §3–§4 are `unverified` on a new
machine until the first app's gate confirms or replaces them. Model, migration, URL,
permission or settings changes are never mechanical edits — each gets the full TDD
cycle; another app's `migrations/` is always do-not-touch.

## 1. Machine and shell

- Probe, don't remember: `python3 --version`, `uv --version`, `pg_isready` if Postgres,
  `ss -ltn`, `df -h /home`, and a headless Chromium launch before relying on any of
  them. No sudo: missing system libraries are a stop, not a workaround.
- Every Bash call touching Python starts `cd <project> && source .venv/bin/activate`
  (or uses `.venv/bin/python` absolute); the tool shell forgets env between calls.
  Long: first `uv sync`, browser install, the full gate — run in background and poll
  for the log *changing*, not existing.
- Current Django LTS unless `core.md` §1 says otherwise; read an API's signature in
  `.venv/lib/python*/site-packages/django/` before using it. `uv add`, never
  hand-pins. HTMX vendored at `static/js/htmx.min.js` with a sha256 pin, never a CDN.
- SQLite per worktree is the dev/test database unless §1 names Postgres; `runserver`
  spawns a reloader child — match ports, not process names, and use `--noreload` in
  the gate. The prod-serve gate step runs gunicorn, not `runserver`.
- NixOS machines (observed 2026-09-21, perth-ai-safety): manylinux wheels fail three
  ways, each with a mechanical fix that belongs in `init.sh`/`gate.sh`, not in prose —
  (a) ruff's binary hits stub-ld → fall back to `nix shell nixpkgs#ruff --command
  ruff`; (b) playwright's bundled `driver/node` hits stub-ld → `ln -sf "$(nix build
  --print-out-paths nixpkgs#nodejs)/bin/node"` over it (the driver JS is
  platform-independent); (c) greenlet needs libstdc++ →
  `LD_LIBRARY_PATH=$(nix build --print-out-paths 'nixpkgs#stdenv.cc.cc.lib')/lib` for
  the browser step. Browsers: `PLAYWRIGHT_BROWSERS_PATH=$(nix build --print-out-paths
  nixpkgs#playwright-driver.browsers)` + `PLAYWRIGHT_SKIP_VALIDATE_HOST_REQUIREMENTS=
  true`; match the browser *revision* in the pip package's browsers.json, not the
  version string. `nix build` drops a `result` symlink — gitignore it at project start.

## 2. Gate and scaffold requirements

- `--fast`, stop at first red: `ruff format --check` · `ruff check` · `manage.py
  check` · `makemigrations --check --dry-run` · `pytest -x -q --tb=line --reuse-db`.
- `--full` adds: `migrate --check` · `check --deploy` with `DEBUG=False` ·
  `collectstatic` to an ignored dir · server started as prod runs it (gunicorn +
  WhiteNoise; `runserver` serves no static with `DEBUG=False`) · one hashed static
  asset returns 200 · the styled 404 renders · Playwright browser tests against that
  running server, `--create-db`, screenshots to `artifacts/`.
- Every asserted element has a stable `id` (HTMX needs it for `hx-target` anyway).
- A console error or `pageerror` on page load fails a browser test. Test settings set
  `string_if_invalid` to a marker; one test asserts the marker is absent from every
  rendered page (admin excluded). Changing `TEMPLATES` at runtime does nothing —
  engines are cached; use `override_settings`, which resets them.
- `pytest` only, never `manage.py test`; settings from `os.environ`; prod settings,
  `.env`, `secrets/` never imported and never read (floor).
- Prose assertions against rendered HTML: normalise first
  (`" ".join(html.lower().split())`) — templates wrap lines and Django autoescapes
  apostrophes (`'` → `&#x27;`), so a raw-copy substring check fails while the page is
  correct. Scope "no X near Y" assertions to the element's own boundaries (slice to
  its closing tag), never to a fixed character window.

## 3. HTMX + Django traps — each with its failure case tested

1. Every hx view also serves a full page on plain `GET`; test both
   (`headers={"HX-Request": "true"}`); `Vary: HX-Request` on any view that branches.
2. One `hx-headers='{"X-CSRFToken": "{{ csrf_token }}"}'` on `<body>` as soon as the
   first POST exists; keep a test that an `hx-post` without it gets 403. A site with
   no POST endpoints records "CSRF wiring deferred until the first form" in the
   handoff decisions instead.
3. A 302 inside an hx request swaps the redirected page into the target: `HX-Redirect`
   for navigation, 200 + re-rendered form (`hx-swap="outerHTML"`) for validation errors.
4. `contrib.messages` set during a partial are lost: render them `hx-swap-oob` in
   partials or trigger a client event.
5. `hx-boost`/`hx-push-url` restore a DOM snapshot on Back: `hx-history="false"` on
   anything stale-sensitive, and a test that presses Back. A site that uses neither
   asserts `hx-push-url` absent from every response.
6. Playwright waits on the swapped element (`expect(locator).to_have_text`), never on
   network idle.
7. `live_server` tests need `django_db(transaction=True)`; it binds a random port —
   that is your port.
8. Migrations are only ever added by `makemigrations` for the item's own app; a wrong
   migration gets a new migration. Data migrations carry a reverse and a two-way test.
9. List views assert query counts; `select_related`/`prefetch_related` is the fix,
   not a larger number.
10. `OperationalError` on a column the model has = stale `--reuse-db`; rerun
    `--create-db` before debugging the model.
11. Progressive enhancement: an interactive control whose only behaviour is `hx-get`
    is an `<a href="...">` styled as a control, so it works with JavaScript disabled;
    `aria-controls`/`aria-expanded` carried and tested. Buttons are for actions that
    have no meaningful no-JS URL.

## 4. Context, loops, stops

- Never read `migrations/` (`showmigrations`/`sqlmigrate` instead) or paste a debug
  page into the session.
- Evaluator depth stated in the brief: `static` (diff vs contract) · `runtime` (gate +
  test-client probes with `HX-Request` set by hand) · `browser` (opens
  `artifacts/*.png`; required for any item with a page; no screenshot path =
  `REJECT`). Own `GATE_PORT`, own database, own worktree.
- Deferred, never run unattended: `migrate`/`flush`/`loaddata` against any database
  but the worktree's own; any `--settings` naming production. One worker per app;
  parallel workers on one app collide on migrations.
- Stop and hand off: Django major-version change · needs sudo, a Postgres
  superuser/extension, email/payment credentials or a real domain · a migration must
  be reversed on shared data · the same flow fails 3× (attach screenshot, response
  body, server log path).
