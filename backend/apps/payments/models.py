from django.db import models


class Payment(models.Model):
    order = models.ForeignKey("orders.Order", related_name="payments", on_delete=models.CASCADE)
    provider = models.CharField(max_length=20)
    method = models.CharField(max_length=8)
    amount = models.PositiveIntegerField()
    phone = models.CharField(max_length=15, blank=True)
    status = models.CharField(max_length=10, default="pending", choices=[
        ("pending", "Pending"), ("success", "Success"), ("failed", "Failed"), ("refunded", "Refunded")])
    provider_ref = models.CharField(max_length=80, unique=True, null=True, blank=True)
    receipt = models.CharField(max_length=40, blank=True)
    raw = models.JSONField(default=dict, blank=True)
    needs_review = models.BooleanField(default=False, help_text="Reconciliation: money does not match the order")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
