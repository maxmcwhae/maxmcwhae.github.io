# maxmcwhae.com

Personal homepage: a small Django site, frozen to static files and served by GitHub
Pages. Every push to `main` runs the full gate, then deploys.

- Page text: `content/site.toml` (every word on the page lives there)
- Templates: `homepage/templates/homepage/`
- Stylesheet, script and favicon: `homepage/static/homepage/`

## Set up and run

Needs [uv](https://docs.astral.sh/uv/), which installs Python 3.14 and the locked
dependencies.

```bash
./init.sh
DJANGO_DEBUG=1 uv run python manage.py runserver 127.0.0.1:8000   # http://localhost:8000
```

## Check

```bash
./gate.sh --fast   # format, lint, Django checks, unit tests
./gate.sh --full   # also freezes to _site/ and runs browser tests against it
```

## Build

```bash
uv run python manage.py freeze --out _site
```

This writes `index.html`, `404.html`, the hashed static files, `CNAME` and
`robots.txt` into `_site/`, which is exactly what Pages serves; no Django process runs
in production. `.github/workflows/deploy.yml` runs `./gate.sh --full` and uploads that
same `_site/`.

## Editing the text

Cells and paragraphs in `content/site.toml` accept `**bold**`, `[label](https://…)`
links (https only) and line breaks. Everything else is escaped. The loader rejects
unknown or missing keys, so a typo fails the tests instead of breaking the page.

`CLAUDE.md`, `AGENTS.md` and `core.md` hold the working rules for coding agents in
this repo.
