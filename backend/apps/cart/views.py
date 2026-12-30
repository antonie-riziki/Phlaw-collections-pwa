from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.serializers import image_for

from . import services
from .models import CartItem
from .pricing import flash_prices, quote, unit_price


def line_payload(item, price):
    v = item.variant
    p = v.product
    siblings = [s for s in p.variants.all() if s.is_active]
    return {
        "id": item.id, "variant_id": v.id, "product_id": p.id, "slug": p.slug, "name": p.name, "size": v.size,
        "colour": v.colour, "image": image_for(p, v.colour), "quantity": item.quantity, "unit_price": price,
        "total": price * item.quantity, "available": v.available, "saved_for_later": item.saved_for_later,
        "options": [{"id": s.id, "size": s.size, "colour": s.colour, "available": s.available} for s in siblings],
    }


def cart_payload(request, cart, county=""):
    items = list(cart.items.select_related("variant__product__category")
                 .prefetch_related("variant__product__images", "variant__product__variants"))
    active = [i for i in items if not i.saved_for_later]
    priced = quote([(i.variant, i.quantity) for i in active], cart.coupon_code, county)
    flashes = flash_prices([i.variant.product_id for i in items])
    rows = [line_payload(i, unit_price(i.variant, flashes)) for i in items]
    priced.pop("lines")
    return {
        "items": [r for r in rows if not r["saved_for_later"]],
        "saved": [r for r in rows if r["saved_for_later"]],
        "count": sum(i.quantity for i in active), "entered_code": cart.coupon_code, **priced,
    }


class AddSerializer(serializers.Serializer):
    variant_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1, default=1)


class UpdateSerializer(serializers.Serializer):
    quantity = serializers.IntegerField(min_value=1, required=False)
    variant_id = serializers.IntegerField(required=False)
    saved_for_later = serializers.BooleanField(required=False, default=None, allow_null=True)


class CartView(APIView):
    def get(self, request):
        return Response(cart_payload(request, services.get_cart(request), request.query_params.get("county", "")))


class CartItemsView(APIView):
    def post(self, request):
        data = AddSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        variant = services.purchasable(data.validated_data["variant_id"])
        cart = services.get_cart(request)
        item = cart.items.filter(variant=variant).first()
        current = item.quantity if item and not item.saved_for_later else 0
        quantity = current + data.validated_data["quantity"]
        services.check_quantity(variant, quantity)
        CartItem.objects.update_or_create(cart=cart, variant=variant,
                                          defaults={"quantity": quantity, "saved_for_later": False})
        return Response(cart_payload(request, cart), status=201)


class CartItemView(APIView):
    def patch(self, request, pk):
        data = UpdateSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        d = data.validated_data
        cart = services.get_cart(request)
        item = cart.items.select_related("variant__product").filter(pk=pk).first()
        if not item:
            return Response(cart_payload(request, cart))
        quantity = d.get("quantity", item.quantity)
        variant = item.variant
        if d.get("variant_id") and d["variant_id"] != variant.id:
            variant = services.purchasable(d["variant_id"])
            if variant.product_id != item.variant.product_id:
                return Response({"error": {"message": "Choose an option of the same product."}}, status=400)
            other = cart.items.filter(variant=variant).first()
            if other:
                quantity += other.quantity
                other.delete()
        if d.get("saved_for_later") is not None:
            item.saved_for_later = d["saved_for_later"]
        if not item.saved_for_later:
            services.check_quantity(variant, quantity)
        item.variant, item.quantity = variant, quantity
        item.save()
        return Response(cart_payload(request, cart))

    def delete(self, request, pk):
        cart = services.get_cart(request)
        cart.items.filter(pk=pk).delete()
        return Response(cart_payload(request, cart))


class CouponView(APIView):
    def post(self, request):
        cart = services.get_cart(request)
        cart.coupon_code = str(request.data.get("code", "")).strip().upper()[:24]
        cart.save()
        payload = cart_payload(request, cart)
        if cart.coupon_code and payload["coupon_message"]:
            message = payload["coupon_message"]
            if not payload["coupon_message"].startswith("Add KSh"):
                cart.coupon_code = ""
                cart.save()
            return Response({"error": {"code": "coupon", "message": message}}, status=400)
        return Response(payload)
