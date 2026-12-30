from django.core.management.base import BaseCommand

from apps.orders.services import expire_stale


class Command(BaseCommand):
    help = "Release stock held by unpaid checkouts. Run every few minutes from cron."

    def handle(self, *args, **options):
        expire_stale()
