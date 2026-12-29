from __future__ import annotations

from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

from core.services.exceptions import DomainError


def qms_exception_handler(exc, context):
    if isinstance(exc, DomainError):
        return Response(
            {
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "details": exc.details,
                }
            },
            status=exc.http_status,
        )

    response = exception_handler(exc, context)
    if response is None:
        return None

    code = "API_ERROR"
    if isinstance(exc, APIException):
        code = str(exc.default_code).upper()

    if isinstance(response.data, dict) and "detail" in response.data:
        message = str(response.data["detail"])
        details = {k: v for k, v in response.data.items() if k != "detail"}
    else:
        message = "Request could not be processed."
        details = response.data if isinstance(response.data, dict) else {"errors": response.data}

    response.data = {
        "error": {
            "code": code,
            "message": message,
            "details": details,
        }
    }
    return response


def reject_status_field(attrs: dict, field_name: str = "status") -> None:
    if field_name in attrs:
        raise DomainError(
            f"Direct modification of '{field_name}' is not allowed. "
            "Use an explicit domain command endpoint.",
            code="STATUS_MUTATION_FORBIDDEN",
            http_status=status.HTTP_400_BAD_REQUEST,
        )
