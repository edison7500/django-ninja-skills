"""Bootstrap a CSRF token for cookie-authenticated requests."""

from django.conf import settings
from django.http import HttpRequest, JsonResponse
from django.middleware.csrf import get_token
from django.utils.crypto import constant_time_compare
from django.views.decorators.csrf import ensure_csrf_cookie
from ninja import NinjaAPI, Status
from ninja.security import APIKeyCookie, django_auth


class CookieAuth(APIKeyCookie):
    # APIKeyCookie checks CSRF before calling authenticate().
    param_name = "internal_api_key"

    def authenticate(self, request: HttpRequest, key: str | None) -> str | None:
        # Load INTERNAL_API_COOKIE_KEY from the deployment's secret store in settings.py.
        expected_key = getattr(settings, "INTERNAL_API_COOKIE_KEY", "")
        if key and expected_key and constant_time_compare(key, expected_key):
            return "internal-cookie-client"
        return None


api = NinjaAPI(auth=django_auth)


@api.get("/csrf", auth=None)
@ensure_csrf_cookie
def get_csrf_token(request):
    # Send this masked token in X-CSRFToken on subsequent POST, PATCH, PUT or DELETE requests.
    return JsonResponse({"csrfToken": get_token(request)})


@api.post("/session-action", response={204: None})
def session_action(request):
    return Status(204, None)


@api.post("/cookie-action", auth=CookieAuth(), response={204: None})
def cookie_action(request):
    return Status(204, None)
