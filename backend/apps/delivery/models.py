from django.db import models


class Zone(models.Model):
    name = models.CharField(max_length=80, unique=True)
    counties = models.JSONField(default=list)
    fee = models.PositiveIntegerField()
    free_over = models.PositiveIntegerField(null=True, blank=True)
    days_min = models.PositiveSmallIntegerField(default=1)
    days_max = models.PositiveSmallIntegerField(default=3)
    cod_allowed = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["fee"]

    @property
    def eta(self):
        if self.days_min == self.days_max:
            return f"{self.days_max} business day{'s' if self.days_max > 1 else ''}"
        return f"{self.days_min}–{self.days_max} business days"

    def __str__(self):
        return self.name


def zone_for(county):
    for zone in Zone.objects.filter(is_active=True):
        if county in zone.counties:
            return zone
    return None
