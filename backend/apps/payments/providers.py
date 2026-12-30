"""Payment abstraction. Each real gateway implements `start` and `parse_callback`.

To go live, add MpesaDarajaProvider (STK push + callback) and a card gateway here,
then set PAYMENT_PROVIDER_MODE. Callbacks must be authenticated and re-checked
against the gateway's status query before money is treated as received.
"""
import hashlib
import hmac
import json
import secrets
from dataclasses import dataclass

from django.conf import settings

from apps.core.errors import ShopError


@dataclass
class Result:
    provider_ref: str
    success: bool
    amount: int
    receipt: str = ""


class Provider:
    name = "base"
    simulated = False

    def start(self, payment):
        raise NotImplementedError

    def parse_callback(self, body: bytes, headers) -> Result:
        raise NotImplementedError


class SimulatedProvider(Provider):
    simulated = True

    def __init__(self, method):
        self.method = method
        self.name = f"simulated-{method}"

    def start(self, payment):
        ref = f"SIM-{secrets.token_hex(8).upper()}"
        if self.method == "mpesa":
            message = "Simulation: no prompt is sent to your phone and no money moves."
        else:
            message = "Simulation: no card details are collected and no money moves."
        return ref, message

    @staticmethod
    def sign(body: bytes):
        return hmac.new(settings.PAYMENT_WEBHOOK_SECRET.encode(), body, hashlib.sha256).hexdigest()

    def parse_callback(self, body, headers):
        if not hmac.compare_digest(headers.get("X-Signature", ""), self.sign(body)):
            raise ShopError("Bad signature.", "forbidden", 403)
        data = json.loads(body)
        return Result(data["provider_ref"], bool(data["success"]), int(data["amount"]), data.get("receipt", ""))


def get_provider(method):
    if settings.PAYMENT_PROVIDER_MODE != "simulated":
        raise ShopError("Online payment is not configured yet.", "payments_unavailable", 503)
    return SimulatedProvider(method)
