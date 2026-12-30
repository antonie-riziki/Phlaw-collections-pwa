import secrets

from django.conf import settings
from django.db import models

STATUSES = [("pending", "Pending"), ("confirmed", "Confirmed"), ("processing", "Processing"), ("packed", "Packed"),
            ("dispatched", "Dispatched"), ("delivered", "Delivered"), ("cancelled", "Cancelled"),
            ("payment_failed", "Payment failed"), ("refunded", "Refunded")]

# Allowed moves. Anything else is rejected.
TRANSITIONS = {
    "pending": {"confirmed", "cancelled", "payment_failed"},
    "payment_failed": {"pending", "cancelled"},
    "confirmed": {"processing", "cancelled", "refunded"},
    "processing": {"packed", "cancelled", "refunded"},
    "packed": {"dispatched", "cancelled", "refunded"},
    "dispatched": {"delivered", "cancelled", "refunded"},
    "delivered": {"refunded"},
    "cancelled": {"refunded"},
    "refunded": set(),
}


def make_reference():
    return "PHL-" + "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8))


class Order(models.Model):
    reference = models.CharField(max_length=16, unique=True, default=make_reference)
    idempotency_key = models.CharField(max_length=64, unique=True, null=True)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="orders")
    status = models.CharField(max_length=16, choices=STATUSES, default="pending", db_index=True)
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, db_index=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200)
    county = models.CharField(max_length=40)
    town = models.CharField(max_length=60)
    estate = models.CharField(max_length=80, blank=True)
    instructions = models.CharField(max_length=300, blank=True)
    payment_method = models.CharField(max_length=8, choices=[("mpesa", "M-Pesa"), ("card", "Card"), ("cod", "Cash on delivery")])
    subtotal = models.PositiveIntegerField()
    discount = models.PositiveIntegerField(default=0)
    delivery_fee = models.PositiveIntegerField(default=0)
    total = models.PositiveIntegerField()
    coupon_code = models.CharField(max_length=24, blank=True)
    zone = models.CharField(max_length=80, blank=True)
    eta = models.CharField(max_length=40, blank=True)
    rider = models.CharField(max_length=80, blank=True, help_text="Assigned delivery person")
    stock_committed = models.BooleanField(default=False)
    is_mock = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    @property
    def paid(self):
        return self.payments.filter(status="success").exists()


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey("catalog.Product", null=True, on_delete=models.SET_NULL)
    variant = models.ForeignKey("catalog.Variant", null=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=140)
    sku = models.CharField(max_length=60)
    option = models.CharField(max_length=60, blank=True)
    image = models.CharField(max_length=300, blank=True)
    unit_price = models.PositiveIntegerField()
    quantity = models.PositiveIntegerField()

    @property
    def total(self):
        return self.unit_price * self.quantity


class OrderEvent(models.Model):
    order = models.ForeignKey(Order, related_name="events", on_delete=models.CASCADE)
    status = models.CharField(max_length=16, choices=STATUSES)
    note = models.CharField(max_length=200, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["id"]
