2ffdc919608f4118deeeb3283339b682d32c3f2e

# NEXT_FINDINGS — independent evaluation of 2ffdc91 (branch django-site)

Evaluator: a fresh-context agent working in its own worktree, with HEAD detached at the SHA above.
Every step was run from the worktree root exactly as written, in order from F1 to F8. Each mutation
experiment was reverted with `git checkout -- <path>`, and `git status --short` was empty afterwards.
After all experiments, `./gate.sh --fast` ended `ALL GREEN` on the clean tree.

## F1 — CONFIRMED
- `./init.sh` → `init: ok`. It created `.venv` from a uv-managed CPython 3.14.10 at
  ~/.local/share/uv/python. A second run also printed `init: ok`.
- `uv run --frozen python -c "import django, sys; ..."` → `5.2.20 (3, 14)`
- `uv run --frozen python manage.py check` → `System check identified no issues (0 silenced).`
- `./gate.sh --fast` → `ok format / ok lint / ok django-check / ok migrations / ok tests`, `ALL GREEN`
  (81 passed, 10 deselected). Separately: `DATABASES={}` and
  `INSTALLED_APPS=['django.contrib.staticfiles', 'homepage']`.
- Falsification: appended `import os` to homepage/views.py, then ran `./gate.sh --fast` →
  `ERROR format artifacts/gate/format.log`, `FAILED: format`. RED.

## F2 — CONFIRMED
- `pytest -q tests/test_inline.py tests/test_content.py` → `48 passed`
- `pytest -q tests/test_inline.py -k 'escape or rejects or adversarial'` → `28 passed, 8 deselected`.
  `--collect-only` shows the selection covers escaping (3 tests), non-https URLs rejected (6),
  attribute-breaking URLs rejected (6), malformed/empty/NUL input (3) and adversarial input (10).
- `pytest -q tests/test_content.py -k 'mismatch or duplicate'` → `2 passed, 10 deselected`
  (test_width_mismatch_raises, test_duplicate_section_ids_raise).
- Falsification:
  - Replaced `escape(staged)` with `staged` in content.py, then ran step 2 → `6 failed, 22 passed`. RED.
  - Allowed `http` and `javascript` schemes in validate_url, then ran step 2 → `1 failed, 27 passed`. RED.
    `javascript:` was still rejected because it has no host.
  - Disabled the duplicate-id check, then ran step 3 → `1 failed, 1 passed`. RED.

## F3 — PARTIAL (step 3's expected output does not match)
- `pytest -q tests/test_home.py` → `16 passed`
- `pytest -q tests/test_home.py -k 'order'` → `1 passed, 15 deselected` (test_section_order)
- `pytest -q tests/test_home.py -k 'invalid_marker or htmx'` → **`4 passed, 12 deselected`**. The step
  expects `2 passed`. `--collect-only` shows test_no_invalid_marker[/-200],
  test_no_invalid_marker[/no-such-page/-404], test_no_htmx[/] and test_no_htmx[/no-such-page/]. Both
  functions are parametrized over `/` and the 404 path. The F3 commit bd86a4c parametrized them,
  after the step was written in 8c7e321. The behaviour is correct, but the step as written does not
  reproduce. The step text needs a legal amendment citing this file (for example "→ 4 passed"),
  and then a re-evaluation.
- Falsification:
  - Swapped the `conferences` and `student` ids in content/site.toml, then ran step 2 → `1 failed`. RED.
  - Removed `hidden` from #expand-all in home.html, then ran step 1 → `1 failed, 15 passed`
    (test_header). RED.
  - Removed `role="cell"` from cells in _table.html, then ran step 1 → `1 failed, 15 passed`. RED.
  - Changed `site.person.name` to `site.person.nmae` in home.html, then ran step 3 → `1 failed, 3 passed`
    (the invalid-variable marker). RED.

## F4 — CONFIRMED
- `pytest -q -m browser tests/test_browser.py -k 'expand or console or nojs' --browser-channel chrome`
  → `5 passed, 5 deselected`. The selection is no_console_errors[desktop,phone],
  expand_all_opens_and_closes (which checks there are 6 details), label_follows_manual_toggles and
  hidden_nojs.
- Falsification, each followed by the same command:
  - In site.js, changed `d.open = open` to `d.open = true` →
    `FAILED test_expand_all_opens_and_closes`. RED.
  - Deleted the `toggle` listener in site.js → `FAILED test_expand_all_label_follows_manual_toggles`. RED.
  - Appended `console.error("boom")` to site.js → `FAILED test_no_console_errors[desktop]` and `[phone]`. RED.
  - Dropped `hidden` from the button in home.html → `FAILED test_expand_all_hidden_nojs`. RED.

## F5 — CONFIRMED
- `pytest -q -m browser tests/test_browser.py -k 'phone or desktop' --browser-channel chrome` →
  `5 passed, 5 deselected`. The selection is no_console_errors x2, phone_layout_stacks_rows,
  desktop_keeps_rows_and_aligns and desktop_and_phone_screenshots.
- `ls artifacts/desktop-collapsed.png ... phone-expanded.png` → all four are listed. They are new:
  artifacts/ did not exist before this run. I opened desktop-collapsed.png and phone-expanded.png.
  On desktop the rows stay intact and the second column is aligned. On the phone, labels stack
  above the content and nothing overflows. The images were regenerated from the clean tree after
  the experiments.
- Falsification:
  - Deleted the phone `display: block` rule from site.css → `FAILED test_phone_layout_stacks_rows`. RED.
  - Deleted the `.cols-2 th:first-child` width rule → `FAILED test_desktop_keeps_rows_and_aligns`. RED.

## F6 — CONFIRMED
- `pytest -q tests/test_home.py -k 'proof or github'` → `2 passed, 14 deselected`
- `manage.py freeze --out _site >/dev/null && grep -c -e ... _site/index.html` → `4`
- `grep -c mcawezome _site/index.html` → `0`

## F7 — CONFIRMED
- `pytest -q tests/test_freeze.py` → `10 passed`
- `manage.py freeze --out _site && cat _site/CNAME` → `froze 2 pages into .../_site`, `maxmcwhae.com`
- `ls _site/static/homepage/ | grep -E '^site\.[0-9a-f]{12}\.css$'` → `site.18143dd4e8df.css` (one line)
- `mkdir -p /tmp/ta-not-a-freeze && ... freeze --out /tmp/ta-not-a-freeze; echo exit=$?` →
  `CommandError: /private/tmp/ta-not-a-freeze is not empty and not a previous freeze (no .freeze
  marker); refusing to delete it`, `exit=1`. Afterwards `keep` still exists.
- `grep -E '...' .github/workflows/deploy.yml | wc -l` → `4`. `deploy` has `needs: build`, and
  `build` runs `./gate.sh --full` before upload-pages-artifact.
- Output-dir guards were judged by reading the code, not by mutating it. The guard refuses
  `target == project` or `target in project.parents`. It refuses a non-empty directory that has no
  `.freeze` marker before any `rmtree`. Their unmodified tests (`test_refuses_project_dir_or_its_parent`
  x2 and `test_refuses_non_freeze_dir`) pass.
- Falsification:
  - Disabled the DEBUG guard in freeze.py, then ran step 1 →
    `FAILED test_refuses_debug - DID NOT RAISE`. RED.
  - Switched STORAGES to StaticFilesStorage → the step 3 grep printed `0` lines, and test_freeze
    gave `4 failed, 6 passed`. RED. I re-froze `_site` from the clean tree afterwards.
  - Deleted the `gate.sh --full` line from deploy.yml → the step 5 count was `3`. RED.

## F8 — CONFIRMED
- `test ! -e site && echo gone` → `gone`
- `grep -c 'manage.py freeze' README.md` → `1`
- `./gate.sh --full` → `ok format, lint, django-check, migrations, tests, freeze, browser`, `ALL GREEN`

## Summary
The implementation holds up: every falsification experiment turned its step red. Only F3 step 3's
literal expected output fails ("2 passed" was expected, and it printed "4 passed"). That is a stale
step, not a code defect. The item needs a step amendment and a re-evaluation before the passes
flags can flip.

OVERALL: REJECT
