"""Authenticate a service by API key and authorize a session user by role."""

from django.conf import settings
from django.http import HttpRequest
from django.utils.crypto import constant_time_compare
from ninja import Router
from ninja.errors import AuthorizationError
from ninja.security import APIKeyHeader, django_auth


class ApiKeyAuth(APIKeyHeader):
    param_name = "X-API-Key"

    def authenticate(self, request: HttpRequest, key: str | None) -> str | None:
        # Load INTERNAL_API_KEY from the deployment's secret store in settings.py.
        expected_key = getattr(settings, "INTERNAL_API_KEY", "")
        if key and expected_key and constant_time_compare(key, expected_key):
            return "internal-service"
        return None


router = Router(auth=ApiKeyAuth())


@router.get("/internal")
def internal(request):
    return {"service": request.auth}


@router.get("/staff", auth=django_auth)
def staff(request):
    if not request.auth.is_staff:
        raise AuthorizationError(message="Staff privileges required")
    return {"staff": True}
