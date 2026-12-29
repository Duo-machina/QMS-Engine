from django.core.management.base import BaseCommand

from frameworks.services.importer import import_framework_pack


class Command(BaseCommand):
    help = "Validate and transactionally import a YAML framework pack."

    def add_arguments(self, parser):
        parser.add_argument("pack_path", type=str)
        parser.add_argument("--dry-run", action="store_true")
        parser.add_argument("--install", action="store_true")

    def handle(self, *args, **options):
        report = import_framework_pack(
            options["pack_path"],
            dry_run=options["dry_run"],
            install=options["install"],
        )
        mode = "DRY RUN" if report["dry_run"] else "IMPORTED"
        self.stdout.write(
            self.style.SUCCESS(
                f"[{mode}] {report['pack_code']} ({report['edition']}) — "
                f"{report['counts']['clauses']} clauses, "
                f"{report['counts']['requirements']} requirements, "
                f"{report['counts']['questions']} audit templates"
            )
        )
