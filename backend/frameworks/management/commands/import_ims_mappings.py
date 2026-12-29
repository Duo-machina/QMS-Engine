from django.core.management.base import BaseCommand

from frameworks.services.importer import import_ims_mappings


class Command(BaseCommand):
    help = "Import cross-framework IMS requirement relationships from YAML."

    def add_arguments(self, parser):
        parser.add_argument("mapping_path", type=str)

    def handle(self, *args, **options):
        created = import_ims_mappings(options["mapping_path"])
        self.stdout.write(self.style.SUCCESS(f"Created {created} cross-framework relationship(s)."))
