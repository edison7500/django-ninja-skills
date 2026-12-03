"""Issue JWTs and authenticate sync and async routes with django-ninja-jwt.

Configure a dedicated signing key and enable refresh token rotation in settings.py.

    from datetime import timedelta
    from os import environ

    NINJA_JWT = {
        "SIGNING_KEY": environ["NINJA_JWT_SIGNING_KEY"],
        "ACCESS_TOKEN_LIFETIME": timedelta(minutes=15),
        "REFRESH_TOKEN_LIFETIME": timedelta(days=30),
        "ROTATE_REFRESH_TOKENS": True,
        "BLACKLIST_AFTER_ROTATION": True,
    }
    INSTALLED_APPS += ["ninja_extra", "ninja_jwt.token_blacklist"]

Apply Django migrations after enabling the blacklist app.
"""

from ninja import Router
from ninja_extra import NinjaExtraAPI
from ninja_jwt.authentication import AsyncJWTAuth, JWTAuth
from ninja_jwt.controller import NinjaJWTDefaultController


api = NinjaExtraAPI()
api.register_controllers(NinjaJWTDefaultController)

router = Router(auth=JWTAuth())


@router.get("/me")
def me(request):
    return {"username": request.auth.get_username()}


@router.get("/async-me", auth=AsyncJWTAuth())
async def async_me(request):
    return {"username": request.auth.get_username()}


# The controller adds /token/pair, /token/refresh and /token/verify.
api.add_router("/account", router)
