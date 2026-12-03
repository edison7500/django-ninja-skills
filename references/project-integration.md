# Project integration and API versioning

## Mount an app router

Put operations in the Django app, register its router on the project's existing `NinjaAPI`, then mount `api.urls` in the root URLconf. A dotted router path avoids an eager import. Finish registration before Django reads `api.urls`, which freezes the routing configuration. [Router guide](https://django-ninja.dev/guide/routers/)

```python
# reports/api.py
from ninja import Router

REPORT_STATUSES = ("draft", "ready", "archived")
router = Router(tags=["Reports"])


@router.get(
    "/statuses",
    response=list[str],
    url_name="report_statuses",
    operation_id="list_report_statuses",
)
def report_statuses(request):
    return list(REPORT_STATUSES)
```

```python
# project/api.py
from ninja import NinjaAPI
from ninja.security import django_auth

api = NinjaAPI(
    title="Reporting API",
    version="1.0.0",
    urls_namespace="reports_v1",
    auth=django_auth,
)
api.add_router("/reports/", "reports.api.router")


@api.get("/health", auth=None, response=dict[str, bool])
def health(request):
    return {"ok": True}
```

```python
# project/urls.py
from django.urls import path

from .api import api

urlpatterns = [path("api/", api.urls)]
```

This session-authenticated example uses Django's session and authentication middleware. Set auth on the API when most endpoints share a policy, or on a router when it applies only to that area. An operation can override the inherited policy, and `auth=None` makes that scope public. For an internal schema or docs page, configure `docs_decorator` separately from operation auth. [Authentication guide](https://django-ninja.dev/guide/authentication/), [NinjaAPI guide](https://django-ninja.dev/guide/api/)

Use `reverse("reports_v1:report_statuses")` to resolve `/api/reports/statuses`. An explicit `url_name` survives view function renames. Keep it unique within the API namespace. When mounting the same router twice on one API, `url_name_prefix` disambiguates generated names only. For explicitly named operations, use distinct names or separate API namespaces. Django URL names and OpenAPI `operation_id` are separate values. Preserve an existing `operationId` when generated clients depend on it and keep it unique within each published schema. [URLs and reverse guide](https://django-ninja.dev/guide/urls/), [operations guide](https://django-ninja.dev/guide/operations/)

## Add a new API version

When a breaking contract change needs a migration window, keep the existing path, namespace, and response shape and mount a new `NinjaAPI` at its own prefix. Import `Schema` alongside `Router` in `reports/api.py`, append the new router, and update the project API and URLconf. [Versioning guide](https://django-ninja.dev/guide/versioning/)

```python
# reports/api.py, appended after importing Schema
class ReportStatuses(Schema):
    values: list[str]


router_v2 = Router(tags=["Reports"])


@router_v2.get(
    "/statuses",
    response=ReportStatuses,
    url_name="report_statuses",
    operation_id="list_report_statuses",
)
def report_statuses_v2(request):
    return {"values": list(REPORT_STATUSES)}
```

```python
# project/api.py, appended after v1 router registration
api_v2 = NinjaAPI(
    title="Reporting API",
    version="2.0.0",
    urls_namespace="reports_v2",
    auth=django_auth,
)
api_v2.add_router("/reports/", "reports.api.router_v2")
```

```python
# project/urls.py, replacing the earlier URLconf
from django.urls import path

from .api import api, api_v2

urlpatterns = [
    path("api/v2/", api_v2.urls),
    path("api/", api.urls),
]
```

`reverse("reports_v2:report_statuses")` resolves `/api/v2/reports/statuses`. With the default docs settings, the schemas are served at `/api/openapi.json` and `/api/v2/openapi.json`. The `version=` metadata does not change Django's URL prefixes. Reuse the same router across API instances when its contract is shared and give changed operations a router of their own. Verify both mounted paths, their auth policies, and their published response schemas before retiring the old version. [Versioning guide](https://django-ninja.dev/guide/versioning/)
