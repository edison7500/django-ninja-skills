"""Mount this router to try the built-in and custom paginators."""

from typing import Any

from ninja import Field, Router, Schema
from ninja.pagination import (
    AsyncPaginationBase,
    CursorPagination,
    LimitOffsetPagination,
    PageNumberPagination,
    paginate,
)

from .models import Product
from .schemas import ProductOut

router = Router(tags=["Pagination"])


@router.get("/offset", response=list[ProductOut])
@paginate(LimitOffsetPagination, max_limit=100)
def list_by_offset(request):
    """Use limit and offset to return items and count."""
    return Product.objects.select_related("category").order_by("pk")


@router.get("/page", response=list[ProductOut])
@paginate(PageNumberPagination, page_size=20, max_page_size=100)
def list_by_page(request):
    """Use page and page_size to return items and count."""
    return Product.objects.select_related("category").order_by("pk")


@router.get("/cursor", response=list[ProductOut])
@paginate(CursorPagination, ordering=("-pk",), page_size=20, max_page_size=100)
async def list_by_cursor(request):
    """Follow the next and previous URLs to navigate results."""
    return Product.objects.select_related("category")


class SkipPagination(AsyncPaginationBase):
    page_size = 5

    class Input(Schema):
        skip: int = Field(0, ge=0)

    class Output(Schema):
        items: list[Any]
        total: int
        per_page: int

    def paginate_queryset(self, queryset, pagination: Input, request, **params):
        start = pagination.skip
        return {
            "items": queryset[start : start + self.page_size],
            "total": queryset.count(),
            "per_page": self.page_size,
        }

    async def apaginate_queryset(self, queryset, pagination: Input, request, **params):
        start = pagination.skip
        return {
            "items": [
                product async for product in queryset[start : start + self.page_size]
            ],
            "total": await queryset.acount(),
            "per_page": self.page_size,
        }


@router.get("/custom", response=list[ProductOut])
@paginate(SkipPagination)
async def list_by_skip(request):
    """Skip the requested number of products and return up to five items."""
    return Product.objects.select_related("category").order_by("pk")
