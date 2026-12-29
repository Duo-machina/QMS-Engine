from __future__ import annotations

from collections.abc import Callable
from typing import Any

from rest_framework.request import Request
from rest_framework.response import Response

from core.models import IdempotencyRecord


def execute_idempotent(
    request: Request,
    handler: Callable[[], tuple[int, dict[str, Any]]],
) -> Response:
    """Execute a critical API command with optional Idempotency-Key deduplication."""
    key = request.headers.get("Idempotency-Key", "").strip()
    if not key or not request.user.is_authenticated:
        code, payload = handler()
        return Response(payload, status=code)

    existing = IdempotencyRecord.objects.filter(
        key=key,
        user=request.user,
        method=request.method,
        path=request.path,
    ).first()
    if existing:
        return Response(existing.response_body, status=existing.status_code)

    code, payload = handler()
    if 200 <= code < 300:
        IdempotencyRecord.objects.create(
            key=key,
            user=request.user,
            method=request.method,
            path=request.path,
            status_code=code,
            response_body=payload,
        )
    return Response(payload, status=code)
