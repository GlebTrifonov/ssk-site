from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from leads.models import Lead

RETENTION_DAYS = 365


class Command(BaseCommand):
    help = "Удаляет заявки старше срока хранения из политики (365 дней)."

    def handle(self, *args, **options):
        cutoff = timezone.now() - timedelta(days=RETENTION_DAYS)
        deleted, _ = Lead.objects.filter(created_at__lt=cutoff).delete()
        self.stdout.write(f"Удалено заявок: {deleted}")
