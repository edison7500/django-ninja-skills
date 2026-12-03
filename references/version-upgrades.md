# Django Ninja version upgrades

Use the project's resolved Python, Django, Pydantic, and Django Ninja versions to choose examples. For upgrade work, use the matching tag's release notes and compare the API's response and OpenAPI contracts before and after the change. The baseline for this reference is Django Ninja 1.8.0, released on 2026-11-08. The 1.8 CI matrix includes Python 3.15 with Django 5.2, 6.0, and 6.1. [PyPI 1.8.0](https://pypi.org/project/django-ninja/1.8.0/), [1.8.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.8.0)

## Django Ninja 1.8.0

- **Request parsing.** An optional schema parameter such as `filters: Query[Filters | None] = None` now uses its default when all of its fields are absent. This also applies to `Header` and `Form`. For optional query groups, document fields required when any filter is supplied, since the generated OpenAPI marks each flattened query parameter optional. For a multipart request that combines `Body` with `File` or `Form`, send primitive body parts as plain text and collections or objects as JSON. Check clients that previously JSON-encoded strings sent in multipart bodies, since literal quotes are now preserved. [1.8.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.8.0)
- **ModelSchema.** `ninja.orm.register_field(CustomField, schema_type)` accepts a Django field class and applies the most specific registered class. Forward foreign keys and one-to-one fields now derive their types from `to_field`. Review generated clients if a relation changes type or becomes nullable in a nested schema. Model fields precede custom fields. Declare custom overrides directly on the schema and leave them out of an explicit `Meta.fields` list to avoid the new deprecation warning. [1.8.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.8.0), [ModelSchema guide](https://django-ninja.dev/guide/model-schema/)
- **Pagination.** Upgrade for cursor handling fixes and remove any leftover `NINJA_PAGINATION_MAX_OFFSET` setting. That setting capped offsets inside cursor tokens. Review generated clients when paginating `Union` or `Annotated` item types, because OpenAPI component names can change. [1.8.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.8.0), [pagination guide](https://django-ninja.dev/guide/pagination/)
- **Documentation.** Start with the official `llms.txt` index and load the relevant topic page. The full guide is available in `llms-full.txt`. [Documentation index](https://django-ninja.dev/llms.txt), [full guide](https://django-ninja.dev/llms-full.txt)

### Document an outgoing webhook

With 1.8 or later, decorate the payload `Schema` to add an outgoing webhook to the OpenAPI 3.1 `webhooks` section. A router contributes its webhooks when mounted. The application handles delivery. [Webhook guide](https://django-ninja.dev/guide/webhooks/)

```python
from datetime import datetime
from uuid import UUID

from ninja import NinjaAPI, Router, Schema

api = NinjaAPI()
billing = Router(tags=["billing"])


@billing.webhook("invoice.finalized")
class InvoiceFinalized(Schema):
    invoice_id: UUID
    finalized_at: datetime


api.add_router("/billing/", billing)
```

With Django settings configured, inspect the declaration with `api.get_openapi_schema(path_prefix="/api/")["webhooks"]["invoice.finalized"]["post"]`.

## Django Ninja 1.6 and 1.7

- **1.6.0** introduced `ninja.Status`, `CursorPagination`, reusable router mounts, and `ninja.streaming.JSONL` and `SSE`. Use `Status(code, body)` to choose a declared status on 1.6+. Existing projects on an older release may still require the legacy `(code, body)` return, deprecated in 1.6. [1.6.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.6.0)
- **1.7.0** added `@paginate(LimitOffsetPagination, max_limit=...)`, Django 6.1 support, and `Retry-After` on throttled 429 responses with a known wait. Ninja's `TestClient` and `TestAsyncClient` use real Django `HttpRequest` objects from this release. Use Django's client when a test needs the project's URLconf or middleware. [1.7.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.7.0), [testing guide](https://django-ninja.dev/guide/testing/)
- **1.7.1** fixed repeated calls to async authentication. **1.7.2 and 1.6.4** fixed auth and throttle overrides for nested router mounts. When upgrading an API with nested routers, verify the effective behavior at each mount. [1.7.1 release](https://github.com/vitalik/django-ninja/releases/tag/v1.7.1), [1.7.2 release](https://github.com/vitalik/django-ninja/releases/tag/v1.7.2), [1.6.4 release](https://github.com/vitalik/django-ninja/releases/tag/v1.6.4)
- **1.7.3 and 1.6.5** restored filtering through the declared response schema when an endpoint returns a subclass instance and fixed applying `Annotated` serializers to model instances. Both fixes are included in 1.8.0. Verify the serialized keys for endpoints that return schema subclasses. [1.7.3 release](https://github.com/vitalik/django-ninja/releases/tag/v1.7.3), [1.6.5 release](https://github.com/vitalik/django-ninja/releases/tag/v1.6.5), [1.8.0 release](https://github.com/vitalik/django-ninja/releases/tag/v1.8.0)
