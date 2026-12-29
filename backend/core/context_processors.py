from __future__ import annotations

from django.http import HttpRequest


def app_context(request: HttpRequest) -> dict[str, object]:
    return {
        "app_name": "QMS Engine",
        "app_version": "0.1.0",
    }
