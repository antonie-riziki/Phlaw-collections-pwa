from django.conf import settings
from django.db import IntegrityError, transaction
from django.db.models import F
from django.utils import timezone

from apps.cart.pricing import quote
from apps.cart.services import get_cart
from apps.catalog.serializers import image_for
from apps.core.errors import ShopError
from apps.core.util import normalise_phone
from apps.inventory import services as inventory
from apps.inventory.models import Reservation
from apps.notifications.services import notify
from apps.promotions.models import Coupon

from .models import TRANSITIONS, Order, OrderEvent, OrderItem

NOTES = {
    "pending": "Order received, awaiting payment.", "confirmed": "Order confirmed.",
    "processing": "We are preparing your items.", "packed": "Your order is packed.",
    "dispatched": "Your order is on the way.", "delivered": "Delivered. Enjoy!",
    "cancelled": "Order cancelled.", "payment_failed": "Payment did not go through.", "refunded": "Payment refunded.",
}


@transaction.atomic
def set_status(order, status, note="", actor=None):
    order = Order.objects.select_for_update().get(pk=order.pk)
    if status not in TRANSITIONS[order.status]:
        raise ShopError(f"An order that is {order.get_status_display().lower()} cannot be marked {status.replace('_', ' ')}.")
    if status == "refunded" and not order.paid:
        raise ShopError("There is no successful payment to refund on this order.")
    order.status = status
    order.save(update_fields=["status"])
    OrderEvent.objects.create(order=order, status=status, note=note or NOTES[status])
    if status in ("cancelled", "payment_failed"):
        inventory.release(order)
    if status in ("cancelled", "refunded"):
        # Goods that already left the shop are restocked by hand when they come back.
        if not order.events.filter(status="dispatched").exists():
            inventory.restock(order, actor)
    if status == "refunded":
        order.payments.filter(status="success").update(status="refunded")
    if status == "delivered" and order.payment_method == "cod":
        order.payments.filter(status="pending").update(status="success")
    notify(order, NOTES[status])
    return order


@transaction.atomic
def confirm(order, note=""):
    inventory.commit(order)
    if order.coupon_code:
        Coupon.objects.filter(code=order.coupon_code).update(used_count=F("used_count") + 1)
    return set_status(order, "confirmed", note)


def expire_stale():
    """Release stock held by checkouts that were never paid."""
    ids = Reservation.objects.filter(expires_at__lt=timezone.now()).values_list("order_id", flat=True)
    for order in Order.objects.filter(id__in=ids, status="pending"):
        set_status(order, "payment_failed", "Payment window expired.")


def place_order(request, data):
    key = data.get("idempotency_key") or None
    if key:
        existing = Order.objects.filter(idempotency_key=key).first()
        if existing:
            if existing.phone != normalise_phone(data["phone"]):
                raise ShopError("Refresh the page and try again.", "conflict", 409)
            return existing, False
    expire_stale()
    cart = get_cart(request)
    items = list(cart.items.filter(saved_for_later=False)
                 .select_related("variant__product__category").prefetch_related("variant__product__images"))
    if not items:
        raise ShopError("Your cart is empty.", "empty_cart")
    for item in items:
        p = item.variant.product
        if not (p.is_published and not p.is_archived and item.variant.is_active):
            raise ShopError(f"{p.name} is no longer available. Remove it to continue.", "unavailable", 409)
    phone = normalise_phone(data["phone"])
    priced = quote([(i.variant, i.quantity) for i in items], cart.coupon_code, data["county"])
    method = data["payment_method"]
    if method == "cod":
        if not priced["cod_allowed"]:
            raise ShopError("Cash on delivery is not available in that county.", "cod_unavailable")
        if priced["total"] > settings.COD_MAX_AMOUNT:
            raise ShopError(f"Cash on delivery is limited to KSh {settings.COD_MAX_AMOUNT:,}.", "cod_limit")
    if data.get("expected_total") is not None and data["expected_total"] != priced["total"]:
        raise ShopError(f"Prices changed. Your total is now KSh {priced['total']:,}. Check it and place the order again.",
                        "price_changed", 409, {"total": priced["total"]})

    from apps.delivery.models import zone_for
    try:
        with transaction.atomic():
            order = Order.objects.create(
                idempotency_key=key, user=request.user if request.user.is_authenticated else None,
                name=data["name"], phone=phone, email=data.get("email", ""), address=data["address"],
                county=data["county"], town=data["town"], estate=data.get("estate", ""),
                instructions=data.get("instructions", ""), payment_method=method, subtotal=priced["subtotal"],
                discount=priced["bundle_discount"] + priced["coupon_discount"], delivery_fee=priced["delivery_fee"],
                total=priced["total"], coupon_code=priced["coupon_code"], zone=zone_for(data["county"]).name,
                eta=priced["delivery_eta"])
            for line in priced["lines"]:
                v = line["variant"]
                OrderItem.objects.create(
                    order=order, product=v.product, variant=v, name=v.product.name, sku=v.sku,
                    option=" / ".join(filter(None, [v.size, v.colour])), image=image_for(v.product, v.colour),
                    unit_price=line["unit_price"], quantity=line["quantity"])
            OrderEvent.objects.create(order=order, status="pending", note=NOTES["pending"])
            inventory.reserve(order, [(line["variant"].id, line["quantity"]) for line in priced["lines"]])
            cart.items.filter(saved_for_later=False).delete()
            cart.coupon_code = ""
            cart.save()
            if method == "cod":
                order.payments.create(provider="cod", method="cod", amount=order.total, phone=phone)
                order = confirm(order, "Order confirmed. Pay when it arrives.")
    except IntegrityError:
        if key and (existing := Order.objects.filter(idempotency_key=key, phone=phone).first()):
            return existing, False
        raise
    return order, True


def order_payload(order):
    payment = order.payments.order_by("-id").first()
    return {
        "reference": order.reference, "status": order.status, "status_label": order.get_status_display(),
        "created_at": order.created_at, "name": order.name, "phone": order.phone, "email": order.email,
        "address": order.address, "county": order.county, "town": order.town, "estate": order.estate,
        "instructions": order.instructions, "payment_method": order.payment_method,
        "payment_status": payment.status if payment else "none", "paid": order.paid,
        "subtotal": order.subtotal, "discount": order.discount, "delivery_fee": order.delivery_fee,
        "total": order.total, "eta": order.eta, "zone": order.zone, "is_mock": order.is_mock,
        "items": [{"name": i.name, "sku": i.sku, "option": i.option, "image": i.image, "unit_price": i.unit_price,
                   "quantity": i.quantity, "total": i.total, "slug": i.product.slug if i.product else None}
                  for i in order.items.select_related("product")],
        "events": [{"status": e.status, "note": e.note, "at": e.created_at} for e in order.events.all()],
    }
