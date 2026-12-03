# Test Django Ninja APIs

- Use `ninja.testing.TestClient` for synchronous operations and `TestAsyncClient` for asynchronous operations. A client built from a bare `Router` uses router-relative paths. A client built from a `NinjaAPI` includes its router mount prefixes. Both call operations directly and skip the outer Django URLconf and middleware. [Django Ninja testing guide](https://django-ninja.dev/guide/testing/)
- Use `django.test.Client` or `AsyncClient` for mounted URLs, unmatched URL 404s, middleware, sessions, multipart parsing, and the served OpenAPI document. Use `enforce_csrf_checks=True` for CSRF coverage. With session authentication, log in before fetching the CSRF token, since login rotates it. [Django test clients](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#the-test-client), [Django CSRF guide](https://docs.djangoproject.com/en/5.2/ref/csrf/)

## Test a router and a mounted API

Put the example in a test module in a configured Django project and run it with `python manage.py test`. Use the API from the [CSRF example](../snippets/csrf.py) or import the equivalent from the project. When adapting the integration tests, use the project's URLconf and configured middleware.

```python
from django.test import Client, SimpleTestCase, override_settings
from django.urls import path
from ninja import Field, NinjaAPI, Router, Schema
from ninja.testing import TestAsyncClient, TestClient

from snippets.csrf import api as csrf_api

router = Router()


class EstimateIn(Schema):
    quantity: int = Field(gt=0)


class EstimateOut(Schema):
    total_cents: int


@router.post("/estimate", response=EstimateOut)
def estimate(request, data: EstimateIn):
    return {"total_cents": 250 * data.quantity}


@router.get("/currency")
async def currency(request):
    return {"currency": "USD"}


api = NinjaAPI(urls_namespace="test-quotes")
api.add_router("/quotes/", router)
urlpatterns = [path("api/", api.urls), path("account-api/", csrf_api.urls)]


class OperationTests(SimpleTestCase):
    def test_estimate(self):
        response = TestClient(router).post("/estimate", json={"quantity": 2})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"total_cents": 500})

    def test_rejects_nonpositive_quantity(self):
        response = TestClient(router).post("/estimate", json={"quantity": 0})
        self.assertEqual(response.status_code, 422)
        locations = [issue["loc"] for issue in response.json()["detail"]]
        self.assertIn(["body", "data", "quantity"], locations)

    async def test_currency(self):
        response = await TestAsyncClient(router).get("/currency")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"currency": "USD"})


@override_settings(ROOT_URLCONF=__name__, INTERNAL_API_COOKIE_KEY="test-key")
class MountedApiTests(SimpleTestCase):
    def test_openapi_exposes_the_mounted_contract(self):
        response = self.client.get("/api/openapi.json")
        self.assertEqual(response.status_code, 200)
        operation = response.json()["paths"]["/api/quotes/estimate"]["post"]
        self.assertIn("application/json", operation["requestBody"]["content"])
        self.assertIn("200", operation["responses"])

    def test_cookie_auth_requires_csrf_for_a_write(self):
        client = Client(enforce_csrf_checks=True)
        client.cookies["internal_api_key"] = "test-key"
        bootstrap = client.get("/account-api/csrf")
        self.assertEqual(bootstrap.status_code, 200)
        token = bootstrap.json()["csrfToken"]

        self.assertEqual(client.post("/account-api/cookie-action").status_code, 403)
        response = client.post(
            "/account-api/cookie-action", headers={"X-CSRFToken": token}
        )
        self.assertEqual(response.status_code, 204)
        self.assertEqual(response.content, b"")
```

## Choose assertions and fixtures

- Assert the success status and public response shape, then assert relevant failure statuses and stable error fields. For writes, check persisted effects and that rejected requests leave them intact. For PATCH, exercise omission and explicit `null` separately. For scoped lists and mutations, include records owned by another caller.
- Assert the specific OpenAPI paths, status codes, input requirements, or webhook declarations changed by the task. Whole-document snapshots can make unrelated schema changes harder to review.
- Use `SimpleTestCase` for tests without database access and Django `TestCase` or the project's DB-enabled fixture when an operation uses the ORM. Set up ORM fixtures before the async test or await ORM methods from inside it. Use `TransactionTestCase` or its fixture equivalent for commit, rollback, or row-lock behavior. For throttling tests, isolate cache state and check `429` and `Retry-After` where the policy supplies a wait. [Django test cases](https://docs.djangoproject.com/en/5.2/topics/testing/tools/#provided-test-case-classes), [Django Ninja throttling guide](https://django-ninja.dev/guide/throttling/)
