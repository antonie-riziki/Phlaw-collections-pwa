from django.conf import settings
from django.db import models


class StockMovement(models.Model):
    variant = models.ForeignKey("catalog.Variant", related_name="movements", on_delete=models.CASCADE)
    change = models.IntegerField()
    stock_after = models.PositiveIntegerField()
    reason = models.CharField(max_length=30)
    reference = models.CharField(max_length=60, blank=True)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]


class Reservation(models.Model):
    order = models.ForeignKey("orders.Order", related_name="reservations", on_delete=models.CASCADE)
    variant = models.ForeignKey("catalog.Variant", on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    expires_at = models.DateTimeField()
