from django.core.management.base import BaseCommand
from django.utils import timezone

from hello.models import Boot


class Command(BaseCommand):
    help = "Record that the extension has started. Called once by bsext_init, not once per request."

    def handle(self, *args, **options):
        boot = Boot.objects.create(started_at=timezone.now())
        self.stdout.write(f"boot {boot.pk} recorded at {boot.started_at.isoformat()}")
