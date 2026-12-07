from django.db import models


class Boot(models.Model):
    """One row per start of the extension. Reading the count shows the database survived reboots."""

    started_at = models.DateTimeField()
