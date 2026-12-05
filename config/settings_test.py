"""Test settings: production settings plus a visible marker for undefined template variables."""

import copy

from .settings import *  # noqa: F403
from .settings import TEMPLATES as _TEMPLATES

TEMPLATES = copy.deepcopy(_TEMPLATES)
TEMPLATES[0]["OPTIONS"]["string_if_invalid"] = "@@INVALID:%s@@"
