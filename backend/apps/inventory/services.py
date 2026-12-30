"""Every stock change goes through here, under row locks, to prevent overselling."""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import F, Sum
from django.utils import timezone

from apps.catalog.models import Product, Variant
from apps.core.errors import ShopError

from .models import Reservation, StockMovement


def refresh_product_stock(product_ids):
    for pid in set(product_ids):
        total = Variant.objects.filter(product_id=pid, is_active=True).aggregate(t=Sum(F("stock") - F("reserved")))["t"]
        Product.objects.filter(pk=pid).update(stock_total=max(total or 0, 0))


def _lock(variant_ids):
    # Ordered by id so that concurrent checkouts cannot deadlock.
    return {v.id: v for v in Variant.objects.select_for_update().filter(id__in=variant_ids).order_by("id")}


@transaction.atomic
def adjust(variant_id, change, reason, reference="", actor=None):
    variant = _lock([variant_id])[variant_id]
    after = variant.stock + change
    if after < variant.reserved:
        raise ShopError(f"Stock cannot drop below the {variant.reserved} units reserved for open checkouts.")
    variant.stock = after
    variant.save(update_fields=["stock"])
    StockMovement.objects.create(variant=variant, change=change, stock_after=after, reason=reason,
                                 reference=reference, actor=actor)
    refresh_product_stock([variant.product_id])
    return variant


@transaction.atomic
def reserve(order, lines):
    """lines: iterable of (variant_id, quantity)."""
    locked = _lock([vid for vid, _ in lines])
    expires = timezone.now() + timedelta(minutes=settings.RESERVATION_MINUTES)
    for vid, qty in lines:
        variant = locked[vid]
        if variant.available < qty:
            raise ShopError(f"Only {variant.available} left of {variant}.", "out_of_stock", 409,
                            {"variant_id": vid, "available": variant.available})
        variant.reserved += qty
        variant.save(update_fields=["reserved"])
        Reservation.objects.create(order=order, variant=variant, quantity=qty, expires_at=expires)
    refresh_product_stock([v.product_id for v in locked.values()])


@transaction.atomic
def commit(order):
    """Turn an order's reservation into a real stock deduction."""
    rows = list(Reservation.objects.filter(order=order))
    locked = _lock([r.variant_id for r in rows])
    for row in rows:
        variant = locked[row.variant_id]
        variant.stock -= row.quantity
        variant.reserved -= row.quantity
        variant.save(update_fields=["stock", "reserved"])
        StockMovement.objects.create(variant=variant, change=-row.quantity, stock_after=variant.stock,
                                     reason="sale", reference=order.reference)
        Product.objects.filter(pk=variant.product_id).update(sold_count=F("sold_count") + row.quantity)
    Reservation.objects.filter(order=order).delete()
    order.stock_committed = True
    order.save(update_fields=["stock_committed"])
    refresh_product_stock([v.product_id for v in locked.values()])


@transaction.atomic
def release(order):
    rows = list(Reservation.objects.filter(order=order))
    locked = _lock([r.variant_id for r in rows])
    for row in rows:
        variant = locked[row.variant_id]
        variant.reserved = max(variant.reserved - row.quantity, 0)
        variant.save(update_fields=["reserved"])
    Reservation.objects.filter(order=order).delete()
    refresh_product_stock([v.product_id for v in locked.values()])


@transaction.atomic
def restock(order, actor=None):
    if not order.stock_committed:
        return
    for item in order.items.all():
        if item.variant_id:
            adjust(item.variant_id, item.quantity, "return", order.reference, actor)
    order.stock_committed = False
    order.save(update_fields=["stock_committed"])
