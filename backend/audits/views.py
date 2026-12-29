from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from audits.models import (
    Audit,
    AuditAssignment,
    AuditCriteria,
    AuditFinding,
    AuditProgramme,
    AuditQuestion,
    AuditResponse,
)
from audits.services.execution import record_observation, record_response, start_audit
from audits.services.independence import declare_independence
from audits.services.planning import (
    approve_plan,
    begin_preparation,
    ensure_scope,
    generate_checklist_from_criteria,
)
from audits.services.review import (
    approve_and_issue_report,
    close_audit,
    generate_report_draft,
    submit_results,
    validate_findings,
)
from core.services import DomainError
from evidence.models import EvidenceVersion
from frameworks.models import Requirement
from identity.models import User
from organization.models import Organization


@login_required
def audits_list_view(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        org = Organization.objects.first() or Organization.objects.create(
            name="Default Organization"
        )
        kind = request.POST.get("kind", "audit")
        if kind == "programme":
            prog = AuditProgramme.objects.create(
                organization=org,
                name=request.POST["name"].strip(),
                period_start=request.POST["period_start"],
                period_end=request.POST["period_end"],
                objectives=request.POST.get("objectives", ""),
                owner=request.user,
            )
            messages.success(request, f"Created audit programme '{prog.name}'.")
        else:
            prog = get_object_or_404(AuditProgramme, pk=request.POST["programme_id"])
            audit = Audit.objects.create(
                organization=org,
                programme=prog,
                audit_code=request.POST["audit_code"].strip(),
                title=request.POST["title"].strip(),
                scope_summary=request.POST.get("scope_summary", ""),
                lead_auditor_id=request.POST.get("lead_auditor_id") or request.user.id,
                planned_start=request.POST["planned_start"],
                planned_end=request.POST["planned_end"],
            )
            ensure_scope(audit)
            messages.success(request, f"Created audit {audit.audit_code}.")
            return redirect("audit-workspace", pk=audit.pk)
        return redirect("audits-list")

    programmes = AuditProgramme.objects.prefetch_related("audits__lead_auditor").all()
    users = User.objects.filter(is_active=True)
    return render(
        request,
        "modules/audits/list.html",
        {"programmes": programmes, "users": users},
    )


@login_required
def audit_workspace_view(request: HttpRequest, pk) -> HttpResponse:
    audit = get_object_or_404(
        Audit.objects.select_related(
            "programme", "lead_auditor", "plan_approved_by"
        ).prefetch_related(
            "criteria__requirement__edition__framework",
            "assignments__user",
            "assignments__declaration",
            "checklists__questions__requirement",
            "checklists__questions__responses__auditor",
            "observations__recorded_by",
            "findings__requirement",
            "findings__owner",
            "evidence_links__evidence_version__evidence",
            "reports__approved_by",
        ),
        pk=pk,
    )
    active_tab = request.GET.get("tab", "overview")

    if request.method == "POST":
        action = request.POST.get("action", "")
        try:
            if action == "add_criterion":
                req = get_object_or_404(Requirement, pk=request.POST["requirement_id"])
                AuditCriteria.objects.get_or_create(audit=audit, requirement=req)
                messages.success(request, f"Added criterion {req.requirement_code}.")
                active_tab = "scope"
            elif action == "add_assignment":
                user = get_object_or_404(User, pk=request.POST["user_id"])
                AuditAssignment.objects.get_or_create(
                    audit=audit,
                    user=user,
                    defaults={"role": request.POST.get("role", AuditAssignment.Role.AUDITOR)},
                )
                messages.success(request, f"Assigned {user.email}.")
                active_tab = "team"
            elif action == "declare_independence":
                assignment = get_object_or_404(
                    AuditAssignment, pk=request.POST["assignment_id"], audit=audit
                )
                declare_independence(
                    assignment=assignment,
                    no_conflict_confirmed=request.POST.get("no_conflict_confirmed") == "on",
                    conflict_details=request.POST.get("conflict_details", ""),
                    compensating_arrangement=request.POST.get("compensating_arrangement", ""),
                    actor=request.user,
                )
                messages.success(request, "Independence declaration recorded.")
                active_tab = "team"
            elif action == "approve_plan":
                approve_plan(
                    audit=audit, actor=request.user, comment=request.POST.get("comments", "")
                )
                messages.success(request, "Audit plan approved.")
            elif action == "begin_preparation":
                begin_preparation(audit=audit, actor=request.user)
                messages.info(request, "Audit preparation started.")
            elif action == "generate_checklist":
                generate_checklist_from_criteria(audit=audit, actor=request.user)
                messages.success(request, "Checklist generated from criteria templates.")
                active_tab = "checklist"
            elif action == "start_audit":
                start_audit(audit=audit, actor=request.user)
                messages.success(request, "Audit execution started.")
            elif action == "record_response":
                question = get_object_or_404(AuditQuestion, pk=request.POST["question_id"])
                ev_id = request.POST.get("evidence_version_id")
                record_response(
                    audit=audit,
                    question=question,
                    result=request.POST["result"],
                    response_notes=request.POST.get("response_notes", ""),
                    auditor=request.user,
                    evidence_version_ids=[ev_id] if ev_id else [],
                )
                messages.success(request, "Audit response recorded.")
                active_tab = "checklist"
            elif action == "record_observation":
                record_observation(
                    audit=audit,
                    description=request.POST["description"],
                    classification=request.POST.get("classification", "observation"),
                    evidence_reference=request.POST.get("evidence_reference", ""),
                    actor=request.user,
                )
                messages.success(request, "Observation recorded.")
                active_tab = "observations"
            elif action == "create_finding":
                AuditFinding.objects.create(
                    organization=audit.organization,
                    audit=audit,
                    finding_code=request.POST["finding_code"].strip(),
                    requirement_id=request.POST.get("requirement_id") or None,
                    classification=request.POST.get(
                        "classification", AuditFinding.Classification.MINOR_NC
                    ),
                    title=request.POST["title"].strip(),
                    description=request.POST["description"],
                    objective_evidence=request.POST.get("objective_evidence", ""),
                    owner=request.user,
                )
                messages.success(request, "Audit finding created.")
                active_tab = "findings"
            elif action == "submit_results":
                submit_results(audit=audit, actor=request.user)
                messages.info(request, "Submitted for findings review.")
            elif action == "validate_findings":
                validate_findings(audit=audit, actor=request.user)
                messages.success(request, "Findings validated.")
            elif action == "generate_report":
                generate_report_draft(
                    audit=audit,
                    actor=request.user,
                    executive_summary=request.POST.get("executive_summary", ""),
                    conclusion=request.POST.get("conclusion", ""),
                )
                messages.success(request, "Report draft submitted for review.")
                active_tab = "report"
            elif action == "approve_report":
                approve_and_issue_report(audit=audit, actor=request.user)
                messages.success(request, "Audit report issued (immutable).")
                active_tab = "report"
            elif action == "close_audit":
                close_audit(audit=audit, actor=request.user)
                messages.success(
                    request, "Audit closed. Open findings remain tracked independently."
                )
        except DomainError as exc:
            messages.error(request, exc.message)
        return redirect(f"{request.path}?tab={active_tab}")

    checklist = audit.checklists.first()
    return render(
        request,
        "modules/audits/workspace.html",
        {
            "audit": audit,
            "active_tab": active_tab,
            "checklist": checklist,
            "requirements": Requirement.objects.select_related("edition__framework").all()[:200],
            "users": User.objects.filter(is_active=True),
            "evidence_versions": EvidenceVersion.objects.select_related("evidence").all()[:100],
            "response_choices": AuditResponse.Result.choices,
            "finding_classes": AuditFinding.Classification.choices,
            "now": timezone.now(),
        },
    )
