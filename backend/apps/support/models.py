from django.db import models


class Message(models.Model):
    name = models.CharField(max_length=100)
    contact = models.CharField(max_length=120, help_text="Phone or email")
    body = models.CharField(max_length=1000)
    status = models.CharField(max_length=10, default="open", choices=[("open", "Open"), ("replied", "Replied"), ("closed", "Closed")])
    note = models.CharField(max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]


class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)


class Knowledge(models.Model):
    """Policy answers the shopping assistant may quote. Edited in the dashboard."""

    topic = models.CharField(max_length=80, unique=True)
    keywords = models.CharField(max_length=250, help_text="Comma separated")
    answer = models.CharField(max_length=800)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["topic"]
