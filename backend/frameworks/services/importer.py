from __future__ import annotations

import hashlib
import json
from datetime import date
from pathlib import Path
from typing import Any

import jsonschema
import yaml
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from core.services import DomainValidationError, ResourceLockedError, record_event
from frameworks.models import (
    AuditQuestionTemplate,
    Clause,
    Framework,
    FrameworkEdition,
    FrameworkImportLog,
    FrameworkInstallation,
    FrameworkRelationship,
    GuidanceReference,
    Requirement,
)
from organization.models import Organization

SCHEMA_PATH = settings.REPO_ROOT / "framework_packs" / "schema.json"


def load_and_validate_pack(pack_path: Path) -> tuple[dict[str, Any], str]:
    """Load YAML pack and validate strictly against framework_packs/schema.json."""
    raw = pack_path.read_bytes()
    checksum = hashlib.sha256(raw).hexdigest()
    data = yaml.safe_load(raw.decode("utf-8"))
    if not isinstance(data, dict):
        raise DomainValidationError("Framework pack YAML must decode to an object.")

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        raise DomainValidationError(
            f"Framework pack schema validation failed: {exc.message}",
            details={"path": list(exc.absolute_path)},
        )

    _validate_unique_codes(data["clauses"])
    return data, checksum


def _validate_unique_codes(clauses: list[dict[str, Any]]) -> None:
    seen_clauses: set[str] = set()
    seen_reqs: set[str] = set()

    def walk(nodes: list[dict[str, Any]]) -> None:
        for node in nodes:
            cnum = str(node["number"])
            if cnum in seen_clauses:
                raise DomainValidationError(f"Duplicate clause number '{cnum}' in framework pack.")
            seen_clauses.add(cnum)
            for req in node.get("requirements", []):
                rcode = str(req["code"])
                if rcode in seen_reqs:
                    raise DomainValidationError(
                        f"Duplicate requirement code '{rcode}' in framework pack."
                    )
                seen_reqs.add(rcode)
            walk(node.get("children", []))

    walk(clauses)


def _count_pack(clauses: list[dict[str, Any]]) -> dict[str, int]:
    counts = {"clauses": 0, "requirements": 0, "guidance": 0, "questions": 0}

    def walk(nodes: list[dict[str, Any]]) -> None:
        for node in nodes:
            counts["clauses"] += 1
            for req in node.get("requirements", []):
                counts["requirements"] += 1
                counts["guidance"] += len(req.get("guidance", []))
                counts["questions"] += len(req.get("audit_questions", []))
            walk(node.get("children", []))

    walk(clauses)
    return counts


def import_framework_pack(
    pack_path: str | Path,
    *,
    dry_run: bool = False,
    install: bool = False,
    actor=None,
    organization: Organization | None = None,
) -> dict[str, Any]:
    """Validate and transactionally import a YAML framework pack."""
    path = Path(pack_path)
    data, checksum = load_and_validate_pack(path)
    pack_meta = data["pack"]
    fw_meta = data["framework"]
    counts = _count_pack(data["clauses"])

    report: dict[str, Any] = {
        "pack_code": pack_meta["code"],
        "edition": str(pack_meta["edition"]),
        "pack_version": str(pack_meta["pack_version"]),
        "checksum_sha256": checksum,
        "counts": counts,
        "dry_run": dry_run,
    }

    if dry_run:
        return report

    with transaction.atomic():
        framework, _ = Framework.objects.update_or_create(
            code=pack_meta["code"],
            defaults={
                "name": fw_meta["name"],
                "publisher": pack_meta.get("publisher", ""),
                "description": fw_meta.get("description", ""),
            },
        )

        existing = FrameworkEdition.objects.filter(
            framework=framework,
            edition=str(pack_meta["edition"]),
        ).first()
        if existing and existing.is_immutable:
            raise ResourceLockedError(
                f"Framework edition '{framework.code} {existing.edition}' "
                "is immutable and already imported."
            )

        published_on = None
        if pack_meta.get("published_on"):
            published_on = date.fromisoformat(str(pack_meta["published_on"]))

        edition, _ = FrameworkEdition.objects.update_or_create(
            framework=framework,
            edition=str(pack_meta["edition"]),
            defaults={
                "pack_version": str(pack_meta["pack_version"]),
                "language": pack_meta.get("language", "en"),
                "published_on": published_on,
                "amendment_metadata": {"amendments": pack_meta.get("amendments", [])},
                "status": FrameworkEdition.Status.PUBLISHED,
                "is_immutable": True,
            },
        )

        seq_counter = 0

        def import_nodes(nodes: list[dict[str, Any]], parent: Clause | None) -> None:
            nonlocal seq_counter
            for node in nodes:
                seq_counter += 1
                clause = Clause.objects.create(
                    edition=edition,
                    parent=parent,
                    clause_number=str(node["number"]),
                    title=node["title"],
                    sequence=seq_counter,
                )
                for req_data in node.get("requirements", []):
                    req = Requirement.objects.create(
                        clause=clause,
                        edition=edition,
                        requirement_code=str(req_data["code"]),
                        title=req_data["title"],
                        interpretation=req_data.get("interpretation", ""),
                        requirement_type=req_data["type"],
                    )
                    for g in req_data.get("guidance", []):
                        GuidanceReference.objects.create(
                            requirement=req,
                            reference_type=g["type"],
                            content=g["content"],
                            source_reference=g.get("source_reference", ""),
                        )
                    for q in req_data.get("audit_questions", []):
                        AuditQuestionTemplate.objects.create(
                            requirement=req,
                            question=q["question"],
                            question_type=q.get("question_type", "requirement_verification"),
                            audit_objective=q.get("audit_objective", ""),
                            expected_evidence=q.get("expected_evidence", ""),
                        )
                import_nodes(node.get("children", []), clause)

        import_nodes(data["clauses"], None)

        if install:
            org = organization or Organization.objects.first()
            if org is None:
                org = Organization.objects.create(name="Default Organization", timezone="UTC")
            FrameworkInstallation.objects.get_or_create(
                organization=org,
                framework_edition=edition,
                defaults={
                    "adopted_on": timezone.localdate(),
                    "status": FrameworkInstallation.Status.ACTIVE,
                },
            )
            report["installed_for"] = org.name

        FrameworkImportLog.objects.create(
            pack_path=str(path),
            pack_checksum=checksum,
            edition=edition,
            status=FrameworkImportLog.Status.COMMITTED,
            report=report,
            imported_by=actor,
        )
        record_event(
            action="frameworks.pack_imported",
            object_type="frameworks.FrameworkEdition",
            object_id=edition.id,
            actor=actor,
            after_state=report,
        )

    return report


def import_ims_mappings(mapping_path: str | Path, *, actor=None) -> int:
    """Import cross-framework requirement relationships from YAML."""
    data = yaml.safe_load(Path(mapping_path).read_text(encoding="utf-8"))
    created = 0
    with transaction.atomic():
        for entry in data.get("mappings", []):
            src = Requirement.objects.filter(
                edition__framework__code=entry["source_framework"],
                edition__edition=str(entry["source_edition"]),
                requirement_code=str(entry["source_code"]),
            ).first()
            tgt = Requirement.objects.filter(
                edition__framework__code=entry["target_framework"],
                edition__edition=str(entry["target_edition"]),
                requirement_code=str(entry["target_code"]),
            ).first()
            if not src or not tgt:
                continue
            _, was_created = FrameworkRelationship.objects.get_or_create(
                source_requirement=src,
                target_requirement=tgt,
                relationship_type=entry.get(
                    "relationship_type", FrameworkRelationship.RelationshipType.EQUIVALENT
                ),
                defaults={"rationale": entry.get("rationale", "")},
            )
            if was_created:
                created += 1
        if created:
            record_event(
                action="frameworks.ims_mappings_imported",
                object_type="frameworks.FrameworkRelationship",
                actor=actor,
                after_state={"created": created, "path": str(mapping_path)},
            )
    return created
