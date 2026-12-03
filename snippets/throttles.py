"""Apply rate limits at the API, router, and operation levels."""

from ninja import NinjaAPI, Router
from ninja.security import django_auth
from ninja.throttling import AnonRateThrottle, AuthRateThrottle


# AuthRateThrottle keys on request.auth and falls back to the client IP.
# Anonymous callers also get the tighter AnonRateThrottle limit.
api = NinjaAPI(throttle=[AnonRateThrottle("10/m"), AuthRateThrottle("60/m")])


@api.get("/hello")
def hello(request):
    return {"message": "Hello World"}


@api.get("/account", auth=django_auth)
def account(request):
    return {"authenticated": True}


# Give policies separate cache scopes. Operations sharing a scope share a bucket.
class DataRateThrottle(AuthRateThrottle):
    scope = "data"


class PreviewRateThrottle(AuthRateThrottle):
    scope = "preview"


# Router and operation settings override the inherited policy.
data_router = Router(throttle=DataRateThrottle("2/s"))


@data_router.get("/items")
def items(request):
    return {"items": []}


@data_router.get("/summary")
def summary(request):
    return {"count": 0}


@data_router.get("/preview", throttle=PreviewRateThrottle("5/m"))
def preview(request):
    return {"preview": []}


api.add_router("/data", data_router)

# A rejected request returns HTTP 429. Django Ninja 1.7 and later
# include a Retry-After header when a throttle supplies a wait time.
