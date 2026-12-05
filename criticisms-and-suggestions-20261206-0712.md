<!-- provenance: counterpart=codex ts=2026-12-06T07:12:04+1100 project=maxmcwhae.github.io commit=a202396 prompt-sha256=9ec0031401b2 -->
# Criticisms and Suggestions

## Criticisms

1. The decision treats Django as a requirement, but the handoff says the user chose static hosting, not Django. For a one-page site with no server-side feature, Astro already builds static files and the current workflow deploys them to Pages. Rebuilding in Django adds Python, a custom export command, and a second gate without a runtime capability the spec currently needs. I could not verify the user’s original request beyond the supplied review material.

2. The release gate leaves browser checks out of CI and relies on “locally before every push.” That is a process promise the workflow cannot enforce: pushes may come from other machines or automation. The workflow at `.github/workflows/deploy.yml` deploys from `main`, so it can publish an export even if browser behavior was never checked for that revision.

3. The proposed custom `freeze` command has a broad responsibility surface: strict hashed static files, HTML rendering, 404 generation, copying public files, output-directory safety, and debug-mode refusal. The spec identifies expected outputs but does not establish why a custom exporter is preferable to Django’s existing static-generation options or a simpler build script. This increases maintenance burden on a site whose hosting is static.

4. `DATABASES = {}` and “no forms or CSRF” are coherent only while the site remains static and read-only. The stated upgrade trigger is the first server-side feature, but that trigger does not itself force reassessment of the hosting decision; the architecture could accumulate server-side expectations while still producing a frozen export.

5. The inline markup design is security-sensitive. “Escape first” is not a sufficient specification for a parser: link destinations must be parsed and validated independently of escaped display text, malformed or nested syntax needs defined behavior, and tests must cover attribute-breaking and script-like input. The proposed HTTPS-only check also does not establish that URLs cannot contain characters that alter HTML attributes.

6. The claimed browser evidence in the handoff is for the current Astro version, while acceptance criteria describe a future Django export. It supports the content/design baseline, but does not reduce uncertainty about the new template rendering, static asset references, or static-server behavior.

## Suggestions

1. [leverage: high] [cost: low] Reconsider whether Django is necessary before approving the spec, and compare the Django rebuild against keeping Astro with the requested content and presentation changes. The current repository already has an Astro build and Pages workflow, while the stated requirements are static and have no server-side feature.

2. [leverage: high] [cost: medium] Run the full browser gate in CI against the frozen export before deployment, or make deployment depend on a separate required full-gate job. A local-only browser gate cannot guarantee that the exact revision being published passed browser checks.

3. [leverage: medium] [cost: low] Define and test the inline-markup parser’s allowed grammar and adversarial cases before adopting it. Include malformed links, quotes and angle brackets in labels/URLs, and script-like text; require rendered output to contain no executable markup from content.

4. [leverage: medium] [cost: medium] Prefer the smallest export mechanism that satisfies the acceptance criteria, and document a concrete limitation of Django’s existing static-generation options if retaining a custom `freeze` command. The command’s output guards and asset-manifest behavior deserve tests, but do not by themselves justify owning an exporter.

## Verdict

I would keep Astro for this static one-page profile unless Django is an explicit user requirement beyond the supplied materials; it already matches the deployment model and avoids a custom export stack. The biggest risk in that choice is missing an unstated requirement that specifically needs Django.
