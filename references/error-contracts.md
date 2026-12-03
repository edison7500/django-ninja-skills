# Error and response contracts

- Use `Status(code, payload)` for a documented error returned by an individual operation. Raise `HttpError(code, message)` when the API's standard `{"detail": "..."}` shape fits. Register a handler for a specific domain exception when several operations need to translate it into the same client-facing contract.
- Declare the error status and schema on each affected operation so OpenAPI describes the behavior. Exception handlers return a Django `HttpResponse`. When calling `api.create_response()` from a handler, construct the schema explicitly so the payload conforms to the declaration.
- Keep Ninja's request-validation `422` separate from domain errors such as `409`. If the project changes the validation format, use `ninja.errors.ValidationError`, preserve field locations clients depend on, and update the OpenAPI contract. An unmatched URL is handled by Django's URLconf. An `Http404` raised inside a matched operation is handled by Ninja. [Errors and exception handling](https://django-ninja.dev/guide/errors/)

## Report retrieval example

The report ID stands in for the state returned by a service. A pending report returns a stable error code, while a missing report uses the standard detail format. The `response: HttpResponse` parameter supplies a header without altering the declared success body.

```python
from typing import Literal

from django.http import HttpResponse
from ninja import NinjaAPI, Schema
from ninja.errors import HttpError

api = NinjaAPI()


class ReportOut(Schema):
    total: int


class ErrorDetail(Schema):
    detail: str


class ReportConflict(ErrorDetail):
    code: Literal["report_pending"]


class ReportPending(Exception):
    pass


@api.exception_handler(ReportPending)
def handle_report_pending(request, exc):
    error = ReportConflict(
        code="report_pending", detail="Report generation is in progress."
    )
    return api.create_response(request, error.model_dump(mode="json"), status=409)


@api.get(
    "/reports/{report_id}", response={200: ReportOut, 404: ErrorDetail, 409: ReportConflict}
)
def get_report(request, report_id: int, response: HttpResponse):
    if report_id == 2:
        raise ReportPending()
    if report_id != 1:
        raise HttpError(404, "Report not found.")
    response["Cache-Control"] = "no-store"
    return ReportOut(total=42)
```

Use the temporal response for headers or cookies alongside a serialized body. Returning a Django `HttpResponse` directly gives the view control of the body and bypasses Ninja's response-schema serialization. Use a renderer when the entire API needs a different representation. [Headers and temporal responses](https://django-ninja.dev/guide/temporal-response/), [Renderers](https://django-ninja.dev/guide/renderers/)
