"""Settings contract from the spec: no database, minimal apps, env-driven DEBUG and key."""

import os
import subprocess
import sys
from pathlib import Path

from django.conf import settings
from django.db import connections

BASE_DIR = Path(__file__).resolve().parent.parent


def _settings_value(name: str, env: dict[str, str]) -> str:
    """Read a value from config.settings in a fresh process with a controlled environment.

    pytest-django forces DEBUG=False inside the test process, so the module's own
    defaults can only be observed from outside it.
    """
    clean = {k: v for k, v in os.environ.items() if not k.startswith("DJANGO_")}
    result = subprocess.run(
        [sys.executable, "-c", f"import config.settings as s; print(s.{name})"],
        cwd=BASE_DIR,
        env=clean | env,
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def test_no_database():
    assert connections["default"].settings_dict["ENGINE"] == "django.db.backends.dummy"


def test_installed_apps_minimal():
    assert settings.INSTALLED_APPS == ["django.contrib.staticfiles", "homepage"]


def test_debug_off_by_default():
    assert _settings_value("DEBUG", env={}) == "False"


def test_debug_on_only_with_env_flag():
    assert _settings_value("DEBUG", env={"DJANGO_DEBUG": "1"}) == "True"


def test_manifest_static_storage():
    backend = settings.STORAGES["staticfiles"]["BACKEND"]
    assert backend == "django.contrib.staticfiles.storage.ManifestStaticFilesStorage"


def test_secret_key_not_committed():
    first = _settings_value("SECRET_KEY", env={})
    second = _settings_value("SECRET_KEY", env={})
    assert first != second
    assert len(first) >= 50
    assert "django-insecure" not in (BASE_DIR / "config" / "settings.py").read_text()


def test_secret_key_from_env():
    assert _settings_value("SECRET_KEY", env={"DJANGO_SECRET_KEY": "k" * 60}) == "k" * 60
