"""Async CRUD with a nested foreign key and bounded pagination."""

from collections.abc import Mapping
from typing import Literal

from ninja import Body, Query, Router, Status
from ninja.pagination import LimitOffsetPagination, paginate

from .models import Category, Product
from .schemas import Message, ProductFilter, ProductIn, ProductOut, ProductPatch

router = Router(tags=["Products"])

ProductSort = Literal["created_at", "-created_at", "price", "-price"]


@router.get("/", response=list[ProductOut])
@paginate(LimitOffsetPagination, max_limit=100)
async def list_products(
    request, filters: Query[ProductFilter], order_by: ProductSort = "created_at"
):
    """List matching products in a stable order."""
    # Load category with the page query so response serialization makes no queries.
    queryset = filters.filter(Product.objects.select_related("category"))
    return queryset.order_by(order_by, "pk")


@router.get("/{product_id}", response={200: ProductOut, 404: Message})
async def get_product(request, product_id: int):
    """Return a product and its category."""
    product = (
        await Product.objects.select_related("category").filter(pk=product_id).afirst()
    )
    if product is None:
        return Status(404, {"message": "Product not found"})
    return product


@router.post("/", response={201: ProductOut, 400: Message})
async def create_product(request, data: ProductIn):
    """Create a product with an existing category."""
    category = await Category.objects.filter(pk=data.category_id).afirst()
    if category is None:
        return Status(400, {"message": "Category not found"})

    fields = data.model_dump(exclude={"category_id"})
    product = await Product.objects.acreate(category=category, **fields)
    return Status(201, product)


@router.put("/{product_id}", response={200: ProductOut, 400: Message, 404: Message})
async def replace_product(request, product_id: int, data: ProductIn):
    """Replace the product's editable fields."""
    return await _update_product(product_id, data.model_dump())


@router.patch("/{product_id}", response={200: ProductOut, 400: Message, 404: Message})
async def patch_product(request, product_id: int, data: Body[ProductPatch]):
    """Update only the fields supplied by the client."""
    return await _update_product(product_id, data)


async def _update_product(product_id: int, changes: Mapping[str, object]):
    product = (
        await Product.objects.select_related("category").filter(pk=product_id).afirst()
    )
    if product is None:
        return Status(404, {"message": "Product not found"})

    if "category_id" in changes and changes["category_id"] != product.category_id:
        category = await Category.objects.filter(pk=changes["category_id"]).afirst()
        if category is None:
            return Status(400, {"message": "Category not found"})
        # Assign the instance to keep the relation cached for serialization.
        product.category = category

    for field, value in changes.items():
        if field != "category_id":
            setattr(product, field, value)
    if changes:
        await product.asave(update_fields=changes.keys())
    return product


@router.delete("/{product_id}", response={204: None, 404: Message})
async def delete_product(request, product_id: int):
    """Delete a product and return an empty response."""
    deleted, _ = await Product.objects.filter(pk=product_id).adelete()
    if not deleted:
        return Status(404, {"message": "Product not found"})
    return Status(204, None)
