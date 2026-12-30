"""The only place prices and discounts are calculated. Clients never send amounts."""
from apps.catalog.models import Collection
from apps.core.errors import ShopError
from apps.delivery.models import zone_for
from apps.promotions.models import Coupon, flash_prices


def unit_price(variant, flashes):
    deal = flashes.get(variant.product_id)
    base = variant.price_override or variant.product.price
    return min(deal.price, base) if deal else base


def coupon_error(coupon, subtotal):
    if not coupon or not coupon.is_live:
        return "That code is not valid or has expired."
    if coupon.usage_limit is not None and coupon.used_count >= coupon.usage_limit:
        return "That code has been fully redeemed."
    if subtotal < coupon.min_subtotal:
        return f"Add KSh {coupon.min_subtotal - subtotal:,} more to use {coupon.code}."
    return None


def quote(lines, coupon_code="", county=""):
    """lines: list of (variant, quantity)."""
    flashes = flash_prices([v.product_id for v, _ in lines])
    priced = []
    for variant, qty in lines:
        price = unit_price(variant, flashes)
        priced.append({"variant": variant, "quantity": qty, "unit_price": price, "total": price * qty})
    subtotal = sum(p["total"] for p in priced)

    # Bundle discount: applies to one of each item for every complete set in the cart.
    bundle_discount, bundles = 0, []
    in_cart = {}
    for p in priced:
        pid = p["variant"].product_id
        qty, price = in_cart.get(pid, (0, p["unit_price"]))
        in_cart[pid] = (qty + p["quantity"], min(price, p["unit_price"]))
    used = {}
    for bundle in Collection.objects.filter(kind=Collection.BUNDLE, bundle_percent__gt=0).prefetch_related("products"):
        ids = [p.id for p in bundle.products.all()]
        if not ids:
            continue
        sets = min(in_cart.get(i, (0, 0))[0] - used.get(i, 0) for i in ids)
        if sets > 0:
            for i in ids:
                used[i] = used.get(i, 0) + sets
            amount = sum(in_cart[i][1] for i in ids) * sets * bundle.bundle_percent // 100
            bundle_discount += amount
            bundles.append({"name": bundle.name, "amount": amount})

    zone = zone_for(county) if county else None
    if county and not zone:
        raise ShopError("We do not deliver to that county yet.", "no_delivery")
    delivery = zone.fee if zone and priced else 0
    if zone and zone.free_over and subtotal >= zone.free_over:
        delivery = 0

    coupon_discount, message, applied = 0, None, ""
    if coupon_code:
        coupon = Coupon.objects.filter(code=coupon_code.strip().upper()).first()
        message = coupon_error(coupon, subtotal)
        if not message:
            eligible = priced
            if coupon.product_id:
                eligible = [p for p in priced if p["variant"].product_id == coupon.product_id]
            elif coupon.category_id:
                eligible = [p for p in priced if coupon.category_id in
                            (p["variant"].product.category_id, p["variant"].product.category.parent_id)]
            base = sum(p["total"] for p in eligible)
            if not base:
                message = f"{coupon.code} does not apply to anything in your cart."
            else:
                applied = coupon.code
                if coupon.kind == Coupon.PERCENT:
                    coupon_discount = base * min(coupon.value, 90) // 100
                elif coupon.kind == Coupon.FIXED:
                    coupon_discount = min(coupon.value, base)
                else:
                    delivery = 0
                coupon_discount = min(coupon_discount, subtotal - bundle_discount)

    return {
        "lines": priced, "subtotal": subtotal, "bundle_discount": bundle_discount, "bundles": bundles,
        "coupon_code": applied, "coupon_discount": coupon_discount, "coupon_message": message,
        "delivery_fee": delivery, "delivery_known": bool(zone),
        "delivery_eta": zone.eta if zone else "", "cod_allowed": bool(zone and zone.cod_allowed),
        "total": subtotal - bundle_discount - coupon_discount + delivery,
    }
