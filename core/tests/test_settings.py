import os
import runpy
from unittest.mock import patch

from django.conf import settings
from django.test import SimpleTestCase


class SettingsTests(SimpleTestCase):
    """Tests for core/settings.py."""

    def test_missing_secret_key_raises_error(self):
        path = settings.BASE_DIR / "core" / "settings.py"
        with patch.dict(os.environ, {"SECRET_KEY": ""}):
            with self.assertRaises(ValueError):
                runpy.run_path(str(path))
