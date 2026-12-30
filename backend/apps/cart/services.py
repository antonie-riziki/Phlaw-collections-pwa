from django.db import transaction

from apps.catalog.models import Variant
from apps.core.errors import ShopError

from .models import Cart, CartItem

MAX_QTY = 20


def get_cart(request):
    if request.user.is_authenticated:
        return Cart.objects.get_or_create(user=request.user)[0]
    cart = Cart.objects.filter(pk=request.session.get("cart_id"), user=None).first()
    if not cart:
        cart = Cart.objects.create()
        request.session["cart_id"] = cart.id
    return cart


@transaction.atomic
def merge_guest_cart(guest_id, user):
    guest = Cart.objects.filter(pk=guest_id, user=None).first()
    if not guest:
        return
    cart = Cart.objects.get_or_create(user=user)[0]
    for item in guest.items.all():
        line, created = CartItem.objects.get_or_create(cart=cart, variant=item.variant, defaults={
            "quantity": item.quantity, "saved_for_later": item.saved_for_later})
        if not created:
            line.quantity = min(line.quantity + item.quantity, MAX_QTY)
            line.save()
    if guest.coupon_code:
        cart.coupon_code = guest.coupon_code
        cart.save()
    guest.delete()


def purchasable(variant_id):
    variant = (Variant.objects.select_related("product__category")
               .filter(pk=variant_id, is_active=True, product__is_published=True, product__is_archived=False).first())
    if not variant:
        raise ShopError("That item is no longer available.", "unavailable", 404)
    return variant


def check_quantity(variant, quantity):
    if quantity > MAX_QTY:
        raise ShopError(f"You can order up to {MAX_QTY} of one item.")
    if quantity > variant.available:
        msg = "This option is out of stock." if not variant.available else f"Only {variant.available} left in stock."
        raise ShopError(msg, "out_of_stock", 409, {"available": variant.available})
