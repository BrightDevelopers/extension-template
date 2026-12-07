"""Smallest useful Django settings: one app, SQLite, no admin, no sessions, no templates."""

import os
from pathlib import Path

# The database lives on the player's persistent flash, never inside the read-only extension.
DB_DIR = Path(os.environ.get("HELLO_DB_DIR", "/tmp/hello_python"))

# Not a secret: this server has no sessions or signed data. Replace it before adding any.
SECRET_KEY = "hello-brightsign-not-a-secret"
DEBUG = False
ALLOWED_HOSTS = ["*"]

INSTALLED_APPS = ["hello"]
ROOT_URLCONF = "hello_site.urls"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": DB_DIR / "db.sqlite3",
    }
}

USE_TZ = True
