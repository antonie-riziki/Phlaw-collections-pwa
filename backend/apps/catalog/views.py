from django.conf import settings
from django.db.models import Avg, Count, F, Q
from django.db.models.functions import Coalesce, NullIf
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import ensure_csrf_cookie
from django.utils.decorators import method_decorator
from rest_framework.pagination import PageNumberPagination
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.delivery.models import Zone
from apps.orders.models import OrderItem
from apps.promotions.models import Banner, Coupon, FlashDeal, live

from . import search
from .models import Category, Collection, Product, Review, Variant
from .serializers import ReviewSerializer, cards, detail, public_products

SORTS = {
    "popular": ["-sold_count", "id"], "newest": ["-created_at", "-id"], "price_asc": ["price", "id"],
    "price_desc": ["-price", "id"], "rating": ["-rating", "-review_count", "id"],
}


class Pages(PageNumberPagination):
    page_size = 24
    page_size_query_param = "page_size"
    max_page_size = 48


def in_category(qs, slug):
    return qs.filter(Q(category__slug=slug) | Q(category__parent__slug=slug))


def multi(params, key):
    return [v for v in params.get(key, "").split(",") if v]


def number(value):
    try:
        return max(int(value), 0)
    except (TypeError, ValueError):
        return None


class ProductList(APIView):
    def get(self, request):
        p = request.query_params
        qs = public_products()
        corrected, loose, query = None, False, p.get("q", "").strip()[:80]
        if p.get("ids"):
            qs = qs.filter(id__in=[int(i) for i in multi(p, "ids") if i.isdigit()][:48])
        if query:
            qs, corrected, loose = search.apply(qs, query)
        if p.get("category"):
            qs = in_category(qs, p["category"])
        if p.get("collection"):
            qs = qs.filter(collections__slug=p["collection"])
        if p.get("audience"):
            qs = qs.filter(audiences__icontains=p["audience"])
        if p.get("flag") == "deals":
            qs = qs.filter(Q(previous_price__isnull=False) | Q(id__in=live(FlashDeal).values("product_id")))
        elif p.get("flag") == "flash":
            qs = qs.filter(id__in=live(FlashDeal).values("product_id"))
        elif p.get("flag") == "featured":
            qs = qs.filter(is_featured=True)
        elif p.get("flag") == "essentials":
            qs = qs.filter(price__lte=500)

        base = qs  # facets describe the list before attribute filters

        for key in ("brand", "material", "gender", "age_group"):
            if multi(p, key):
                qs = qs.filter(**{f"{key}__in": multi(p, key)})
        for key in ("size", "colour"):
            if multi(p, key):
                qs = qs.filter(id__in=Variant.objects.filter(**{f"{key}__in": multi(p, key)}, is_active=True,
                                                            stock__gt=F("reserved")).values("product_id"))
        if number(p.get("min_price")) is not None:
            qs = qs.filter(price__gte=number(p["min_price"]))
        if number(p.get("max_price")) is not None:
            qs = qs.filter(price__lte=number(p["max_price"]))
        if p.get("in_stock") == "1":
            qs = qs.filter(stock_total__gt=0)
        if number(p.get("min_rating")):
            qs = qs.filter(rating__gte=number(p["min_rating"]))

        sort = p.get("sort", "")
        if sort == "deals":
            qs = qs.annotate(off=Coalesce((F("previous_price") - F("price")) * 100 / NullIf("previous_price", 0), 0)
                             ).order_by("-off", "id")
        elif sort in SORTS:
            qs = qs.order_by(*SORTS[sort])
        elif query:
            qs = search.rank(list(qs), query)
        else:
            qs = qs.order_by(*SORTS["popular"])

        paginator = Pages()
        page = paginator.paginate_queryset(qs, request)
        response = paginator.get_paginated_response(cards(page))
        response.data["total_pages"] = paginator.page.paginator.num_pages
        response.data["corrected"] = corrected
        response.data["loose"] = loose
        if p.get("facets") == "1":
            response.data["facets"] = facets(base)
        if not response.data["count"]:
            response.data["suggestions"] = cards(public_products().filter(stock_total__gt=0)[:8])
        return response


def facets(qs):
    ids = qs.values("id")
    plain = Product.objects.filter(id__in=ids)

    def values(field):
        return sorted({v for v in plain.values_list(field, flat=True) if v})

    variants = Variant.objects.filter(product_id__in=ids, is_active=True)
    order = ["XS", "S", "M", "L", "XL", "XXL"]

    def size_key(s):
        if s in order:
            return (0, order.index(s), s)
        head = s.split("-")[0].split(" ")[0]
        return (1, int(head), s) if head.isdigit() else (2, 0, s)

    return {
        "brand": values("brand"), "material": values("material"), "gender": values("gender"),
        "age_group": values("age_group"),
        "size": sorted({s for s in variants.values_list("size", flat=True) if s}, key=size_key),
        "colour": sorted({c for c in variants.values_list("colour", flat=True) if c}),
    }


class ProductDetail(APIView):
    def get(self, request, slug):
        product = get_object_or_404(public_products(), slug=slug)
        data = detail(product)
        related = public_products().filter(category__parent=product.category.parent).exclude(pk=product.pk)
        related = sorted(related, key=lambda r: (r.category_id != product.category_id, -r.sold_count))[:8]
        data["related"] = cards(related)
        together = (OrderItem.objects.filter(order__items__product=product, product__is_published=True,
                                             product__is_archived=False)
                    .exclude(product=product).values("product").annotate(n=Count("id")).order_by("-n")[:2])
        ids = [t["product"] for t in together]
        if len(ids) < 2:  # not enough purchase history: fall back to the same room
            room = product.collections.filter(kind="room").first()
            if room:
                ids += list(public_products().filter(collections=room, stock_total__gt=0)
                            .exclude(pk__in=ids + [product.pk]).values_list("id", flat=True)[:2 - len(ids)])
        data["together"] = cards(public_products().filter(id__in=ids))
        zones = Zone.objects.filter(is_active=True)
        data["delivery"] = [{"zone": z.name, "eta": z.eta, "fee": z.fee} for z in zones[:3]]
        return Response(data)


class ReviewCreate(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "form"

    def post(self, request, slug):
        product = get_object_or_404(public_products(), slug=slug)
        data = ReviewSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        bought = OrderItem.objects.filter(product=product, order__user=request.user, order__status="delivered").exists()
        if not bought:
            return Response({"error": {"message": "You can review this once an order containing it is delivered."}}, status=403)
        if Review.objects.filter(product=product, user=request.user).exists():
            return Response({"error": {"message": "You have already reviewed this product."}}, status=400)
        data.save(product=product, user=request.user, name=request.user.first_name or "Customer")
        refresh_rating(product)
        return Response(data.data, status=201)


def refresh_rating(product):
    agg = product.reviews.filter(is_approved=True).aggregate(a=Avg("rating"), n=Count("id"))
    Product.objects.filter(pk=product.pk).update(rating=round(agg["a"] or 0, 2), review_count=agg["n"])


def category_tree():
    active = list(Category.objects.filter(is_active=True))

    def node(c):
        return {"id": c.id, "name": c.name, "slug": c.slug, "description": c.description, "image": c.image,
                "children": [node(k) for k in active if k.parent_id == c.id]}

    return [node(c) for c in active if c.parent_id is None]


def collection_payload(c, with_products=False):
    data = {"name": c.name, "slug": c.slug, "kind": c.kind, "description": c.description, "image": c.image,
            "bundle_percent": c.bundle_percent}
    if with_products:
        items = [p for p in c.products.all() if p.is_published and not p.is_archived]
        data["products"] = cards(items[:12])
    return data


@method_decorator(ensure_csrf_cookie, name="dispatch")
class Bootstrap(APIView):
    """Everything the shell of the storefront needs. Also sets the CSRF cookie."""

    def get(self, request):
        banners = {"announcement": [], "hero": [], "campaign": []}
        for b in live(Banner):
            banners[b.placement].append({"title": b.title, "subtitle": b.subtitle, "cta": b.cta_label,
                                         "link": b.link, "image": b.image})
        return Response({
            "categories": category_tree(),
            "rooms": [collection_payload(c) for c in Collection.objects.filter(kind="room")],
            "banners": banners,
            "zones": [{"name": z.name, "counties": z.counties, "fee": z.fee, "free_over": z.free_over,
                       "eta": z.eta, "cod": z.cod_allowed} for z in Zone.objects.filter(is_active=True)],
            "support": {"phone": settings.SUPPORT_PHONE, "whatsapp": settings.SUPPORT_WHATSAPP},
            "payments": {"mode": settings.PAYMENT_PROVIDER_MODE, "cod_max": settings.COD_MAX_AMOUNT},
            "popular_searches": search.POPULAR,
        })


class Home(APIView):
    def get(self, request):
        base = public_products().filter(stock_total__gt=0)
        flash_ids = list(live(FlashDeal).values_list("product_id", flat=True))
        ends = live(FlashDeal).exclude(ends_at=None).order_by("ends_at").values_list("ends_at", flat=True).first()
        parent = "category__parent__slug"
        coupon = live(Coupon).order_by("id").first()
        return Response({
            "flash": {"ends_at": ends, "products": cards(base.filter(id__in=flash_ids)[:12])},
            "trending": cards(base.filter(is_featured=True).order_by("-rating", "-sold_count")[:10]),
            "new": cards(base.order_by("-created_at", "-id")[:10]),
            "best": cards(base.order_by("-sold_count")[:10]),
            "essentials": cards(base.filter(price__lte=500).order_by("-sold_count")[:10]),
            "clothing": cards(base.filter(**{f"{parent}__in": ["clothing-fashion", "footwear"]})
                              .order_by("-is_featured", "-sold_count")[:10]),
            "recommended": cards(base.exclude(id__in=flash_ids).order_by("-rating", "id")[:10]),
            "bundles": [collection_payload(c, True) for c in Collection.objects.filter(kind="bundle")
                        .prefetch_related("products__images", "products__variants")],
            "coupon": {"code": coupon.code, "description": coupon.description} if coupon else None,
        })


class CollectionDetail(APIView):
    def get(self, request, slug):
        c = get_object_or_404(Collection, slug=slug)
        return Response(collection_payload(c, c.kind == "bundle"))


class Suggest(APIView):
    def get(self, request):
        q = request.query_params.get("q", "").strip()[:80]
        if len(q) < 2:
            return Response({"products": [], "categories": [], "corrected": None})
        qs, corrected, _ = search.apply(public_products(), q)
        groups, _ = search.parse(q)
        cats = [c for c in Category.objects.filter(is_active=True).select_related("parent")
                if any(t in c.name.lower() for g in groups for t in g)][:4]
        return Response({
            "products": cards(search.rank(list(qs[:60]), q)[:5]),
            "categories": [{"name": c.name, "slug": c.slug} for c in cats],
            "corrected": corrected,
        })
