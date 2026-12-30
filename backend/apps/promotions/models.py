from django.db import models
from django.utils import timezone


class Window(models.Model):
    starts_at = models.DateTimeField(default=timezone.now)
    ends_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        abstract = True

    @property
    def is_live(self):
        now = timezone.now()
        return self.is_active and self.starts_at <= now and (self.ends_at is None or self.ends_at > now)


class Coupon(Window):
    PERCENT, FIXED, DELIVERY = "percent", "fixed", "free_delivery"
    code = models.CharField(max_length=24, unique=True)
    description = models.CharField(max_length=160, blank=True)
    kind = models.CharField(max_length=16, choices=[(PERCENT, "Percentage"), (FIXED, "Fixed amount"), (DELIVERY, "Free delivery")])
    value = models.PositiveIntegerField(default=0)
    min_subtotal = models.PositiveIntegerField(default=0)
    category = models.ForeignKey("catalog.Category", null=True, blank=True, on_delete=models.CASCADE)
    product = models.ForeignKey("catalog.Product", null=True, blank=True, on_delete=models.CASCADE)
    usage_limit = models.PositiveIntegerField(null=True, blank=True)
    used_count = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        self.code = self.code.strip().upper()
        super().save(*args, **kwargs)


class FlashDeal(Window):
    product = models.ForeignKey("catalog.Product", related_name="flash_deals", on_delete=models.CASCADE)
    price = models.PositiveIntegerField()


class Banner(Window):
    placement = models.CharField(max_length=12, choices=[("announcement", "Announcement bar"), ("hero", "Hero"), ("campaign", "Campaign")])
    title = models.CharField(max_length=120)
    subtitle = models.CharField(max_length=220, blank=True)
    cta_label = models.CharField(max_length=40, blank=True)
    link = models.CharField(max_length=200, blank=True)
    image = models.CharField(max_length=300, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]


def live(model):
    now = timezone.now()
    return model.objects.filter(is_active=True, starts_at__lte=now).filter(
        models.Q(ends_at__isnull=True) | models.Q(ends_at__gt=now))


def flash_prices(product_ids):
    return {d.product_id: d for d in live(FlashDeal).filter(product_id__in=product_ids)}
