from __future__ import annotations

import contextvars
import uuid
from typing import Any

from django.http import HttpRequest, HttpResponse

_request_context: contextvars.ContextVar[dict[str, Any] | None] = contextvars.ContextVar(
    "qms_request_context",
    default=None,
)


def get_request_context() -> dict[str, Any]:
    return _request_context.get() or {}


def _extract_ip(request: HttpRequest) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


class RequestContextMiddleware:
    """Attach a correlation request_id and client metadata for AuditEvent recording."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())
        token = _request_context.set(
            {
                "request_id": request_id,
                "ip_address": _extract_ip(request),
                "user_agent": request.META.get("HTTP_USER_AGENT", ""),
            }
        )
        try:
            response = self.get_response(request)
            response["X-Request-ID"] = request_id
            return response
        finally:
            _request_context.reset(token)
