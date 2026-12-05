"""manage.py freeze: render the site to static files for GitHub Pages (spec Decision 4).

collectstatic (hashed names) → render / and a 404 with Django's test client →
copy static files and public/ into the output directory → write a marker so the next
run knows the directory is safe to replace.
"""

import shutil
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.test import Client

MARKER = ".freeze"
PAGES = {"index.html": ("/", 200), "404.html": ("/__freeze-404-probe__/", 404)}


def pages():
    """Every file to write: the fixed pages, the blog index and one page per post."""
    from homepage.blog import get_posts

    yield from PAGES.items()
    yield "blog/index.html", ("/blog/", 200)
    for post in get_posts():
        yield f"blog/{post.slug}/index.html", (f"/blog/{post.slug}/", 200)


class Command(BaseCommand):
    help = "Render the site to static files: pages, blog posts, static/, public/."

    def add_arguments(self, parser):
        parser.add_argument("--out", default="_site", help="output directory (default: _site)")

    def handle(self, *args, out, **options):
        if settings.DEBUG:
            raise CommandError("freeze needs DEBUG=False: hashed static names exist only then")
        target = self._prepare(Path(out).resolve())

        call_command("collectstatic", interactive=False, clear=True, verbosity=0)
        client = Client()
        written = 0
        for filename, (url, status) in pages():
            response = client.get(url)
            if response.status_code != status:
                raise CommandError(f"GET {url} returned {response.status_code}, not {status}")
            (target / filename).parent.mkdir(parents=True, exist_ok=True)
            (target / filename).write_bytes(response.content)
            written += 1

        shutil.copytree(settings.STATIC_ROOT, target / "static")
        for item in sorted(Path(settings.PUBLIC_DIR).iterdir()):
            shutil.copy2(item, target / item.name)
        (target / MARKER).write_text("written by manage.py freeze; safe to replace\n")
        if options["verbosity"]:
            self.stdout.write(f"froze {written} pages into {target}")

    def _prepare(self, target: Path) -> Path:
        project = Path(settings.BASE_DIR).resolve()
        if target == project or target in project.parents:
            raise CommandError(f"refusing to freeze into {target}: it contains the project")
        if target.exists():
            if not target.is_dir():
                raise CommandError(f"{target} exists and is not a directory")
            if any(target.iterdir()) and not (target / MARKER).is_file():
                raise CommandError(
                    f"{target} is not empty and not a previous freeze (no {MARKER} marker); "
                    "refusing to delete it"
                )
            shutil.rmtree(target)
        target.mkdir(parents=True)
        return target
