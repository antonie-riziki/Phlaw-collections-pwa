from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.errors import ShopError
from apps.core.util import normalise_phone
from apps.payments import services as payments

from . import services
from .models import Order


class CheckoutSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, min_length=2)
    phone = serializers.CharField(max_length=20)
    email = serializers.EmailField(required=False, allow_blank=True)
    address = serializers.CharField(max_length=200, min_length=3)
    county = serializers.CharField(max_length=40)
    town = serializers.CharField(max_length=60, min_length=2)
    estate = serializers.CharField(max_length=80, required=False, allow_blank=True)
    instructions = serializers.CharField(max_length=300, required=False, allow_blank=True)
    payment_method = serializers.ChoiceField(choices=["mpesa", "card", "cod"])
    idempotency_key = serializers.CharField(max_length=64, min_length=8, required=False)
    expected_total = serializers.IntegerField(required=False)


def remember(request, order):
    refs = request.session.get("orders", [])
    if order.reference not in refs:
        request.session["orders"] = (refs + [order.reference])[-20:]


def accessible_order(request, reference):
    """The signed-in owner, the browser that placed it, or a phone-verified lookup."""
    order = get_object_or_404(Order, reference=reference.upper())
    owner = request.user.is_authenticated and order.user_id == request.user.id
    if not owner and order.reference not in request.session.get("orders", []):
        raise ShopError("Enter the order number and phone to view this order.", "verify", 403)
    return order


class Checkout(APIView):
    throttle_scope = "checkout"

    def post(self, request):
        data = CheckoutSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        order, created = services.place_order(request, data.validated_data)
        remember(request, order)
        return Response(services.order_payload(order), status=201 if created else 200)


class OrderDetail(APIView):
    def get(self, request, reference):
        services.expire_stale()
        return Response(services.order_payload(accessible_order(request, reference)))


class OrderLookup(APIView):
    throttle_scope = "lookup"

    def post(self, request):
        reference = str(request.data.get("reference", "")).strip().upper()
        phone = normalise_phone(str(request.data.get("phone", "")))
        order = Order.objects.filter(reference=reference, phone=phone).first()
        if not order:
            raise ShopError("No order matches that number and phone.", "not_found", 404)
        remember(request, order)
        return Response(services.order_payload(order))


class MyOrders(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response([services.order_payload(o) for o in request.user.orders.all()[:50]])


class Cancel(APIView):
    def post(self, request, reference):
        order = accessible_order(request, reference)
        if order.status not in ("pending", "payment_failed", "confirmed"):
            raise ShopError("This order is already being prepared. Contact support to cancel it.")
        order = services.set_status(order, "cancelled", "Cancelled by customer.")
        return Response(services.order_payload(order))


class Pay(APIView):
    """Start (or retry) payment for an order."""
    throttle_scope = "checkout"

    def post(self, request, reference):
        order = accessible_order(request, reference)
        return Response(payments.initiate(order, request.data.get("method")))


class Simulate(APIView):
    """Stands in for the customer approving or declining on their phone or bank page."""
    throttle_scope = "checkout"

    def post(self, request, reference):
        order = accessible_order(request, reference)
        outcome = request.data.get("outcome")
        if outcome not in ("success", "fail"):
            raise ShopError("Choose success or fail.")
        payments.simulate(order, outcome)
        order.refresh_from_db()
        return Response(services.order_payload(order))
