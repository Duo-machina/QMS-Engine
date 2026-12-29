from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any

from django.db import transaction

from core.middleware import get_request_context
from core.models.audit_event import AuditEvent


def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, sort_keys=True, default=str, separators=(",", ":"))


def compute_event_hash(
    *,
    event_id: str,
    actor_id: str,
    action: str,
    object_type: str,
    object_id: str,
    outcome: str,
    reason: str,
    before_state: dict[str, Any],
    after_state: dict[str, Any],
    previous_event_hash: str,
) -> str:
    material = "|".join(
        [
            previous_event_hash,
            event_id,
            actor_id,
            action,
            object_type,
            object_id,
            outcome,
            reason,
            _canonical_json(before_state),
            _canonical_json(after_state),
        ]
    )
    return hashlib.sha256(material.encode("utf-8")).hexdigest()


def record_event(
    *,
    action: str,
    object_type: str,
    object_id: Any = "",
    actor: Any = None,
    outcome: str = AuditEvent.Outcome.SUCCESS,
    reason: str = "",
    before_state: dict[str, Any] | None = None,
    after_state: dict[str, Any] | None = None,
    request_id: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> AuditEvent:
    """Append a hash-chained AuditEvent record."""
    ctx = get_request_context()
    before = before_state or {}
    after = after_state or {}
    obj_id_str = str(object_id) if object_id is not None else ""
    actor_id_str = str(actor.pk) if actor is not None and getattr(actor, "pk", None) else ""
    event_id = uuid.uuid4()

    with transaction.atomic():
        previous = (
            AuditEvent.objects.order_by("-timestamp", "-id")
            .values_list("event_hash", flat=True)
            .first()
            or ""
        )
        event_hash = compute_event_hash(
            event_id=str(event_id),
            actor_id=actor_id_str,
            action=action,
            object_type=object_type,
            object_id=obj_id_str,
            outcome=outcome,
            reason=reason,
            before_state=before,
            after_state=after,
            previous_event_hash=previous,
        )
        return AuditEvent.objects.create(
            id=event_id,
            actor=actor if actor_id_str else None,
            action=action,
            object_type=object_type,
            object_id=obj_id_str,
            outcome=outcome,
            reason=reason,
            request_id=request_id if request_id is not None else ctx.get("request_id", ""),
            ip_address=ip_address if ip_address is not None else ctx.get("ip_address"),
            user_agent=(user_agent if user_agent is not None else ctx.get("user_agent", ""))[:512],
            before_state=before,
            after_state=after,
            previous_event_hash=previous,
            event_hash=event_hash,
        )


def verify_hash_chain() -> tuple[bool, list[str]]:
    """Verify integrity of the AuditEvent hash chain in chronological order."""
    errors: list[str] = []
    expected_prev = ""
    for event in AuditEvent.objects.order_by("timestamp", "id").iterator():
        if event.previous_event_hash != expected_prev:
            errors.append(f"Chain break at event {event.id}: previous hash mismatch")
        recomputed = compute_event_hash(
            event_id=str(event.id),
            actor_id=str(event.actor_id) if event.actor_id else "",
            action=event.action,
            object_type=event.object_type,
            object_id=event.object_id,
            outcome=event.outcome,
            reason=event.reason,
            before_state=event.before_state,
            after_state=event.after_state,
            previous_event_hash=event.previous_event_hash,
        )
        if event.event_hash != recomputed:
            errors.append(f"Hash mismatch at event {event.id}")
        expected_prev = event.event_hash
    return len(errors) == 0, errors
