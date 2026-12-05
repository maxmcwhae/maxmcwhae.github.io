"""Shared fixtures. Rendering uses the production static storage (hashed names), so the
session collects static files into a temporary STATIC_ROOT before any test renders.
Browser tests run against the frozen export, served as plain files the way GitHub Pages
serves it: no Django process in the loop."""

import os
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest
from django.core.management import call_command
from django.test import override_settings


@pytest.fixture(scope="session", autouse=True)
def collected_static(tmp_path_factory, django_test_environment):
    root = tmp_path_factory.mktemp("static")
    with override_settings(STATIC_ROOT=root):
        call_command("collectstatic", interactive=False, verbosity=0)
        yield root


@pytest.fixture(scope="session")
def frozen_site(tmp_path_factory, collected_static) -> Path:
    """The export under test. `./gate.sh --full` sets FROZEN_SITE_DIR to the _site/ it
    just froze, so the browser tests check the exact files CI uploads. Without it, the
    session freezes into a temporary directory."""
    given = os.environ.get("FROZEN_SITE_DIR")
    if given:
        site = Path(given).resolve()
        if not ((site / ".freeze").is_file() and (site / "index.html").is_file()):
            pytest.fail(f"FROZEN_SITE_DIR={given} is not a freeze output; run manage.py freeze")
        return site
    site = tmp_path_factory.mktemp("frozen") / "site"
    call_command("freeze", out=str(site), verbosity=0)
    return site


class _QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


@pytest.fixture(scope="session")
def site_url(frozen_site):
    """Base URL of a static file server on a free local port, serving the export."""
    handler = partial(_QuietHandler, directory=str(frozen_site))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_address[1]}"
    server.shutdown()
    server.server_close()
    thread.join(timeout=5)
