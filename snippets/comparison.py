"""Compare response contracts and sync or async ORM access."""

from django.shortcuts import get_object_or_404
from ninja import ModelSchema, Router, Status
from ninja.pagination import LimitOffsetPagination, paginate
from ninja.security import django_auth

from .models import Order
from .schemas import Message

router = Router(tags=["Orders"])


class OrderOut(ModelSchema):
    class Meta:
        model = Order
        fields = ["id", "status", "total"]


@router.get("/orders/{order_id}", response={200: OrderOut, 404: Message})
def get_order(request, order_id: int):
    # Use a declared response schema to validate the output and document both statuses.
    order = Order.objects.filter(pk=order_id).first()
    if order is None:
        return Status(404, {"message": "Order not found"})
    return order


@router.get("/orders", response=list[OrderOut])
@paginate(LimitOffsetPagination, max_limit=100)
def list_orders(request):
    # A sync view can return a lazy queryset.
    return Order.objects.order_by("pk")


@router.get("/async-orders", response=list[OrderOut])
@paginate(LimitOffsetPagination, max_limit=100)
async def list_orders_async(request):
    # This paginator evaluates the queryset asynchronously.
    return Order.objects.order_by("pk")


@router.get("/my-orders/{order_id}", auth=django_auth, response=OrderOut)
def get_my_order(request, order_id: int):
    # Django session authentication supplies request.auth. Scope access to the owner.
    return get_object_or_404(Order, pk=order_id, owner=request.auth)
