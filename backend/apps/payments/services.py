import json
import secrets

from django.db import transaction

from apps.core.errors import ShopError
from apps.inventory import services as inventory
from apps.inventory.models import Reservation
from apps.orders import services as orders
from apps.orders.models import Order

from .models import Payment
from .providers import get_provider


@transaction.atomic
def initiate(order, method=None):
    order = Order.objects.select_for_update().get(pk=order.pk)
    method = method or order.payment_method
    if method not in ("mpesa", "card"):
        raise ShopError("Choose M-Pesa or card.")
    if order.status == "payment_failed":
        inventory.reserve(order, [(i.variant_id, i.quantity) for i in order.items.all() if i.variant_id])
        order = orders.set_status(order, "pending", "Retrying payment.")
    if order.status != "pending":
        raise ShopError("This order does not need a payment.")
    provider = get_provider(method)
    payment = order.payments.filter(status="pending", method=method).first()
    message = "Simulation: no money moves."
    if not payment:
        order.payment_method = method
        order.save(update_fields=["payment_method"])
        payment = Payment.objects.create(order=order, provider=provider.name, method=method,
                                         amount=order.total, phone=order.phone)
        payment.provider_ref, message = provider.start(payment)
        payment.save(update_fields=["provider_ref"])
    return {"reference": order.reference, "amount": payment.amount, "method": method,
            "provider_ref": payment.provider_ref, "simulated": provider.simulated, "message": message}


@transaction.atomic
def settle(result, raw=None):
    """Apply a verified gateway result exactly once."""
    payment = Payment.objects.select_for_update().filter(provider_ref=result.provider_ref).first()
    if not payment:
        raise ShopError("Unknown payment.", "not_found", 404)
    if payment.status != "pending":
        return payment  # duplicate callback
    order = Order.objects.select_for_update().get(pk=payment.order_id)
    payment.raw = raw or {}
    if not result.success:
        payment.status = "failed"
        payment.save()
        if order.status == "pending":
            orders.set_status(order, "payment_failed")
        return payment
    payment.status, payment.receipt = "success", result.receipt
    reserved = Reservation.objects.filter(order=order).exists()
    if result.amount != order.total or order.status != "pending" or not reserved:
        payment.needs_review = True
        payment.save()
        return payment
    payment.save()
    orders.confirm(order, "Payment received. Order confirmed.")
    return payment


def simulate(order, outcome):
    from .providers import SimulatedProvider

    payment = order.payments.filter(status="pending", provider__startswith="simulated").first()
    if not payment:
        raise ShopError("There is no payment waiting on this order.")
    provider = get_provider(payment.method)
    body = json.dumps({"provider_ref": payment.provider_ref, "success": outcome == "success",
                       "amount": payment.amount, "receipt": f"SIM{secrets.token_hex(4).upper()}"}).encode()
    result = provider.parse_callback(body, {"X-Signature": SimulatedProvider.sign(body)})
    settle(result, json.loads(body))
