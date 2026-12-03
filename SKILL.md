---
name: django-ninja-skills
description: Build, review, test, and upgrade Django Ninja APIs. Use for NinjaAPI and Router integration, request parsing and uploads, schema and error contracts, Django ORM integration, filtering, pagination, authentication, or OpenAPI in a Django Ninja project.
---

# Django Ninja Skills

## Match the project

- Check the project's Python, Django, `django-ninja`, and Pydantic versions in its dependency files and lockfile. Follow its existing router, URL, authentication, and test conventions. The examples target Django Ninja 1.8 with Pydantic 2 and use Python 3.10+ syntax.
- Use the [project integration guide](references/project-integration.md) when mounting routers in Django's URLconf, changing named routes, or exposing API versions side by side.
- Check [version and upgrade notes](references/version-upgrades.md) when choosing a version-dependent API, migrating an existing app, or documenting an outgoing webhook. Use the [official documentation index](https://django-ninja.dev/llms.txt) to find the relevant guide and confirm version-sensitive behavior against the installed release.

## Build the API contract

- Put operations on the app's `Router` and mount it on the project's `NinjaAPI`. Declare where inputs come from with `Query[...]`, `Header[...]`, `Form[...]`, or `File[...]`. Use the [upload examples](snippets/uploads.py) for multipart form fields or structured JSON parts. Preserve existing parameter names, status codes, and error shapes unless the task calls for a contract change.
- Configure model-backed schemas with `ModelSchema`, `class Meta`, and an explicit field list. Declare request and response fields independently when exposure or validation differs. For PATCH, choose `PatchDict[InputSchema]` when fields can accept `null`, or `Body[TypedDict]` with optional keys when omitted fields and explicit `null` require different validation. With a Pydantic patch schema, use `model_dump(exclude_unset=True)` to retain that distinction.
- Declare `response=` for serialized output. Return a value directly for a single default status, or use `Status(code, body)` with the matching `response` mapping. For an empty response, declare the status with `None` and return `Status(code, None)`. See [error and response contracts](references/error-contracts.md) when mapping domain exceptions, changing error payloads, or adding response headers.
- Apply the caller's access scope before optional `FilterSchema` filters and pagination. Map client-controlled sorting to allowed fields and add a tie-breaker where needed. With `@paginate`, keep `response=list[Out]` and let the paginator build the envelope. Preserve the existing envelope and ordering when changing a paginator.

## Choose execution and access patterns

- Match sync or async operation style to the project's dependencies. In async views, await ORM operations that hit the database, and eager-load relations that response serialization reads. Keep transactional work together in a synchronous `transaction.atomic()` function and call it with `sync_to_async` from async code.
- Configure authentication through `auth=` and use `request.auth` according to the authenticator's return type. Enforce object-level access within the queryset or service. For browser session or cookie authentication, preserve CSRF checks on unsafe methods and use a safe token bootstrap if the client needs one.
- Test operation behavior with `ninja.testing.TestClient` or `TestAsyncClient`. Use Django's test client through the URLconf for middleware and sessions, with `enforce_csrf_checks=True` when testing CSRF. Use the [testing examples](references/testing.md) for targeted HTTP and OpenAPI assertions.

## Examples

- [Schemas](snippets/schemas.py) and [async CRUD](snippets/crud_async.py) cover model field exposure, filtering, nested relations, status responses, and partial updates. Adapt the model imports and fields to the target app.
- [Pagination](snippets/pagination.py) covers limit/offset, page number, cursor, and custom envelopes.
- [Authentication](snippets/auth.py), [JWT](snippets/ninja_jwt.py), [CSRF](snippets/csrf.py), and [throttling](snippets/throttles.py) cover credential handling, session protection, and rate limits.
- [Operation examples](snippets/comparison.py) show declared response contracts, equivalent sync and async list views, and owner-scoped session authentication.
