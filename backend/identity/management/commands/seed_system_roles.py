from django.core.management.base import BaseCommand

from identity.services import seed_system_roles


class Command(BaseCommand):
    help = "Seed the 12 system-managed QMS Engine roles."

    def handle(self, *args, **options):
        roles = seed_system_roles()
        self.stdout.write(self.style.SUCCESS(f"Ensured {len(roles)} system roles exist."))
