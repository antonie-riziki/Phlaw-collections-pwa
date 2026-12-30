from rest_framework import serializers

from apps.promotions.models import flash_prices

from .models import Product, Review


def image_for(product, colour=""):
    images = list(product.images.all())
    for img in images:
        if colour and img.colour == colour:
            return img.url
    return images[0].url if images else "/icons/icon-512.png"


def cards(products):
    products = list(products)
    flashes = flash_prices([p.id for p in products])
    out = []
    for p in products:
        variants = [v for v in p.variants.all() if v.is_active]
        deal = flashes.get(p.id)
        price, previous = p.price, p.previous_price
        if deal and deal.price < p.price:
            price, previous = deal.price, previous or p.price
        available = sum(v.available for v in variants)
        quick = variants[0] if len(variants) == 1 else None
        out.append({
            "id": p.id, "name": p.name, "slug": p.slug, "price": price, "previous_price": previous,
            "discount_percent": round((previous - price) * 100 / previous) if previous else 0,
            "rating": float(p.rating), "review_count": p.review_count, "image": image_for(p),
            "stock": available, "status": "out" if not available else "low" if available <= 5 else "in",
            "quick_variant_id": quick.id if quick else None, "brand": p.brand,
            "flash_ends_at": deal.ends_at if deal else None,
        })
    return out


class ReviewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Review
        fields = ["id", "name", "rating", "comment", "created_at", "is_mock"]
        read_only_fields = ["id", "created_at", "is_mock"]
        extra_kwargs = {"name": {"required": False}}


def detail(product):
    card = cards([product])[0]
    cat = product.category
    card.update({
        "sku": product.sku, "description": product.description, "material": product.material,
        "gender": product.gender, "age_group": product.age_group, "size_chart": product.size_chart,
        "specifications": product.specifications, "is_mock": product.is_mock,
        "category": {"name": cat.name, "slug": cat.slug},
        "parent": {"name": cat.parent.name, "slug": cat.parent.slug} if cat.parent else None,
        "images": [{"url": i.url, "alt": i.alt or product.name, "colour": i.colour} for i in product.images.all()],
        "variants": [{"id": v.id, "size": v.size, "colour": v.colour, "available": v.available,
                      "price_override": v.price_override} for v in product.variants.all() if v.is_active],
        "reviews": ReviewSerializer(product.reviews.filter(is_approved=True)[:20], many=True).data,
    })
    return card


def public_products():
    return (Product.objects.filter(is_published=True, is_archived=False)
            .select_related("category__parent").prefetch_related("images", "variants"))
