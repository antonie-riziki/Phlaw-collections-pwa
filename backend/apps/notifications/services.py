import logging

from django.core.mail import send_mail
from django.db import transaction

from .models import Notification

log = logging.getLogger(__name__)


def send_sms(phone, message):
    """Plug an SMS provider in here. Until then messages are only recorded."""
    log.info("SMS (not sent) to %s: %s", phone, message)
    return False


def notify(order, message):
    text = f"Phlaw order {order.reference}: {message}"

    def deliver():
        sms = send_sms(order.phone, text)
        Notification.objects.create(order=order, user=order.user, channel="sms", recipient=order.phone,
                                    message=text, delivered=sms)
        if order.email and not order.is_mock:
            sent = send_mail(f"Order {order.reference}", text, None, [order.email], fail_silently=True)
            Notification.objects.create(order=order, user=order.user, channel="email", recipient=order.email,
                                        message=text, delivered=bool(sent))

    transaction.on_commit(deliver)
