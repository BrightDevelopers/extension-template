import sqlite3
import sys
import time

from django.http import JsonResponse

from hello.models import Boot

STARTED_AT = time.monotonic()


def root(request):
    """Same shape as the Java example's endpoint, plus proof that SQLite is working."""
    return JsonResponse(
        {
            "message": "Hello from BrightSign!",
            "uptime_seconds": int(time.monotonic() - STARTED_AT),
            "boot_count": Boot.objects.count(),
            "python_version": sys.version.split()[0],
            "sqlite_version": sqlite3.sqlite_version,
        }
    )
