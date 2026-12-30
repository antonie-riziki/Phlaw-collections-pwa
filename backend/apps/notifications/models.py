from django.db import models


class Notification(models.Model):
    order = models.ForeignKey("orders.Order", null=True, on_delete=models.CASCADE, related_name="notifications")
    user = models.ForeignKey("auth.User", null=True, blank=True, on_delete=models.CASCADE)
    channel = models.CharField(max_length=8)
    recipient = models.CharField(max_length=120)
    message = models.CharField(max_length=300)
    delivered = models.BooleanField(default=False)
    read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
