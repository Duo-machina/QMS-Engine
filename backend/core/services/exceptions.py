from __future__ import annotations

from typing import Any


class DomainError(Exception):
    """Base exception for application service domain rule violations."""

    code: str = "DOMAIN_ERROR"
    http_status: int = 400

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        details: dict[str, Any] | None = None,
        http_status: int | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if http_status is not None:
            self.http_status = http_status
        self.details = details or {}


class InvalidStateTransition(DomainError):
    code = "INVALID_STATE_TRANSITION"
    http_status = 409


class IndependenceViolation(DomainError):
    code = "INDEPENDENCE_VIOLATION"
    http_status = 403


class SeparationOfDutiesViolation(DomainError):
    code = "SEPARATION_OF_DUTIES_VIOLATION"
    http_status = 403


class PermissionDeniedError(DomainError):
    code = "PERMISSION_DENIED"
    http_status = 403


class ResourceLockedError(DomainError):
    code = "RESOURCE_LOCKED"
    http_status = 409


class DomainValidationError(DomainError):
    code = "VALIDATION_ERROR"
    http_status = 400
