"""Schemas for a project with Product and Category Django models."""

from decimal import Decimal
from typing import Annotated

from ninja import Field, FilterLookup, FilterSchema, ModelSchema, Schema
from typing_extensions import TypedDict

from .models import Category, Product


class Message(Schema):
    message: str
    code: str | None = None


class CategoryOut(ModelSchema):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


ProductPrice = Annotated[Decimal, Field(ge=0)]
InventoryCount = Annotated[int, Field(ge=0)]
CategoryId = Annotated[int, Field(gt=0)]


class ProductIn(Schema):
    name: str
    description: str = ""
    price: ProductPrice
    inventory_count: InventoryCount
    category_id: CategoryId
    status: Product.Status


class ProductPatch(TypedDict, total=False):
    """Each field may be omitted and must pass validation when present."""

    name: str
    description: str
    price: ProductPrice
    inventory_count: InventoryCount
    category_id: CategoryId
    status: Product.Status


class ProductOut(ModelSchema):
    category: CategoryOut | None = None
    is_in_stock: bool

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "description",
            "status",
            "price",
            "inventory_count",
            "created_at",
        ]

    @staticmethod
    def resolve_is_in_stock(obj):
        return obj.inventory_count > 0


class ProductFilter(FilterSchema):
    query: Annotated[
        str | None, FilterLookup(["name__icontains", "description__icontains"])
    ] = None
    category_id: int | None = Field(None, gt=0)
    status: Product.Status | None = None
    min_price: Annotated[Decimal | None, FilterLookup("price__gte")] = Field(None, ge=0)
    max_price: Annotated[Decimal | None, FilterLookup("price__lte")] = Field(None, ge=0)


class TokenOut(Schema):
    access_token: str
    token_type: str = "bearer"
    user_id: int
