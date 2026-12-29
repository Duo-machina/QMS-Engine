from __future__ import annotations

from django.db import transaction

from audits.models import Audit, AuditAssignment, AuditorDeclaration
from core.services import IndependenceViolation, record_event


def declare_independence(
    *,
    assignment: AuditAssignment,
    no_conflict_confirmed: bool,
    conflict_details: str = "",
    compensating_arrangement: str = "",
    actor=None,
) -> AuditorDeclaration:
    """Record an auditor's independence declaration with optional compensating arrangement."""
    if not no_conflict_confirmed and not compensating_arrangement.strip():
        raise IndependenceViolation(
            "When a conflict of interest exists, a compensating arrangement must be documented."
        )

    with transaction.atomic():
        declaration, _ = AuditorDeclaration.objects.update_or_create(
            assignment=assignment,
            defaults={
                "no_conflict_confirmed": no_conflict_confirmed,
                "conflict_details": conflict_details,
                "compensating_arrangement": compensating_arrangement,
            },
        )
        record_event(
            action="audits.independence_declared",
            object_type="audits.AuditorDeclaration",
            object_id=declaration.id,
            actor=actor or assignment.user,
            after_state={
                "audit_id": str(assignment.audit_id),
                "user": assignment.user.email,
                "no_conflict_confirmed": no_conflict_confirmed,
                "has_compensating_arrangement": bool(compensating_arrangement.strip()),
            },
        )
    return declaration


def check_audit_independence(audit: Audit) -> None:
    """Validate all auditors have declared independence and do not audit their own processes."""
    auditor_assignments = audit.assignments.filter(
        role__in=[AuditAssignment.Role.LEAD_AUDITOR, AuditAssignment.Role.AUDITOR]
    ).select_related("user")

    if not auditor_assignments.exists():
        raise IndependenceViolation(
            "Audit must have at least one assigned auditor before starting."
        )

    scope = getattr(audit, "scope", None)
    scoped_owner_ids = set()
    if scope is not None:
        scoped_owner_ids = set(scope.processes.values_list("owner_id", flat=True))

    for assignment in auditor_assignments:
        declaration = AuditorDeclaration.objects.filter(assignment=assignment).first()
        if declaration is None:
            raise IndependenceViolation(
                f"Auditor {assignment.user.email} has not completed an independence declaration.",
                details={"auditor": assignment.user.email},
            )
        if (
            assignment.user_id in scoped_owner_ids
            and not declaration.compensating_arrangement.strip()
        ):
            raise IndependenceViolation(
                f"Auditor {assignment.user.email} owns a process in scope and cannot audit "
                "their own work without a documented compensating arrangement.",
                details={"auditor": assignment.user.email},
            )
        if (
            not declaration.no_conflict_confirmed
            and not declaration.compensating_arrangement.strip()
        ):
            raise IndependenceViolation(
                f"Auditor {assignment.user.email} declared a conflict without a "
                "compensating arrangement.",
                details={"auditor": assignment.user.email},
            )
