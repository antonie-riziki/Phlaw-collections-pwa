import csv
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.contrib.auth.password_validation import validate_password
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from django.db.models import Count, F, Q, Sum
from django.db.models.deletion import ProtectedError
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from PIL import Image, ImageOps, UnidentifiedImageError
from rest_framework import mixins, viewsets
from rest_framework.pagination import PageNumberPagination
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.models import Category, Collection, Product, Review, Variant
from apps.catalog.views import refresh_rating
from apps.core.errors import ShopError
from apps.core.models import AuditLog, audit
from apps.delivery.models import Zone
from apps.inventory import services as inventory
from apps.inventory.models import StockMovement
from apps.orders import services as orders
from apps.orders.models import Order, OrderItem
from apps.payments.models import Payment
from apps.promotions.models import Banner, Coupon, FlashDeal
from apps.support.models import Knowledge, Message

from . import serializers as s
from .permissions import ACCESS, ROLES, RolePermission, can, roles_of

SOLD = ["confirmed", "processing", "packed", "dispatched", "delivered"]


class Pages(PageNumberPagination):
    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 500


class Base(viewsets.ModelViewSet):
    permission_classes = [RolePermission]
    pagination_class = Pages
    search_fields = []
    filter_fields = []

    def get_queryset(self):
        qs = self.queryset.all()
        p = self.request.query_params
        if (q := p.get("q", "").strip()) and self.search_fields:
            clause = Q()
            for field in self.search_fields:
                clause |= Q(**{f"{field}__icontains": q})
            qs = qs.filter(clause)
        for field in self.filter_fields:
            if p.get(field) not in (None, ""):
                value = {"true": True, "false": False}.get(p[field], p[field])
                qs = qs.filter(**{field: value})
        return qs

    def perform_create(self, serializer):
        obj = serializer.save()
        audit(self.request, f"{self.section}.create", obj.pk, label=str(obj)[:100])

    def perform_update(self, serializer):
        obj = serializer.save()
        audit(self.request, f"{self.section}.update", obj.pk, fields=sorted(serializer.validated_data.keys()))

    def perform_destroy(self, obj):
        pk, label = obj.pk, str(obj)[:100]
        try:
            obj.delete()
        except ProtectedError:
            raise ShopError("This is still in use. Move its products first, or switch it off.")
        audit(self.request, f"{self.section}.delete", pk, label=label)


class Products(Base):
    section = "products"
    serializer_class = s.ProductSerializer
    queryset = Product.objects.select_related("category__parent").prefetch_related("variants", "images", "collections").order_by("-id")
    search_fields = ["name", "sku", "brand"]
    filter_fields = ["is_published", "is_archived", "category", "category__parent"]

    def perform_destroy(self, obj):
        """Products are archived, never deleted, so order history stays intact."""
        Product.objects.filter(pk=obj.pk).update(is_archived=True, is_published=False)
        audit(self.request, "products.archive", obj.pk, label=obj.name)


class Upload(APIView):
    permission_classes = [RolePermission]
    parser_classes = [MultiPartParser]
    section = "products"

    def post(self, request):
        if settings.ON_VERCEL:
            raise ShopError("Image uploads need cloud storage, which is not set up on this hosted demo yet.")
        upload = request.FILES.get("file")
        if not upload or upload.size > 5 * 1024 * 1024:
            raise ShopError("Choose an image up to 5 MB.")
        try:
            image = Image.open(upload)
            if image.format not in ("JPEG", "PNG", "WEBP") or image.width * image.height > 40_000_000:
                raise ShopError("Upload a JPEG, PNG or WebP photo of a reasonable size.")
            image = ImageOps.exif_transpose(image).convert("RGB")
        except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
            raise ShopError("That file is not a readable image.")
        image.thumbnail((1200, 1200))
        from io import BytesIO
        out = BytesIO()
        image.save(out, "WEBP", quality=84)  # re-encoding strips metadata and anything hidden in the file
        name = default_storage.save(f"products/{secrets.token_hex(12)}.webp", ContentFile(out.getvalue()))
        audit(request, "products.upload", name)
        return Response({"url": default_storage.url(name)}, status=201)


class Categories(Base):
    section = "categories"
    serializer_class = s.CategorySerializer
    queryset = Category.objects.select_related("parent").order_by("parent__position", "parent_id", "position", "name")
    search_fields = ["name"]


class Collections(Base):
    section = "collections"
    serializer_class = s.CollectionSerializer
    queryset = Collection.objects.prefetch_related("products")


class Coupons(Base):
    section = "coupons"
    serializer_class = s.CouponSerializer
    queryset = Coupon.objects.order_by("-id")


class FlashDeals(Base):
    section = "flash-deals"
    serializer_class = s.FlashDealSerializer
    queryset = FlashDeal.objects.select_related("product").order_by("-id")


class Banners(Base):
    section = "banners"
    serializer_class = s.BannerSerializer
    queryset = Banner.objects.order_by("placement", "position")


class Zones(Base):
    section = "zones"
    serializer_class = s.ZoneSerializer
    queryset = Zone.objects.all()


class KnowledgeAdmin(Base):
    section = "knowledge"
    serializer_class = s.KnowledgeSerializer
    queryset = Knowledge.objects.all()


class Messages(Base):
    section = "messages"
    serializer_class = s.MessageSerializer
    queryset = Message.objects.all()
    filter_fields = ["status"]
    http_method_names = ["get", "patch"]


class Reviews(Base):
    section = "reviews"
    serializer_class = s.ReviewAdminSerializer
    queryset = Review.objects.select_related("product")
    search_fields = ["product__name", "name", "comment"]
    filter_fields = ["is_approved"]
    http_method_names = ["get", "patch"]

    def perform_update(self, serializer):
        super().perform_update(serializer)
        refresh_rating(serializer.instance.product)


class ReadOnly(mixins.ListModelMixin, viewsets.GenericViewSet):
    permission_classes = [RolePermission]
    pagination_class = Pages


class Payments(ReadOnly):
    section = "payments"
    serializer_class = s.PaymentSerializer

    def get_queryset(self):
        return Payment.objects.select_related("order")


class Audit(ReadOnly):
    section = "audit"
    serializer_class = s.AuditSerializer

    def get_queryset(self):
        return AuditLog.objects.select_related("actor")


class Inventory(APIView):
    permission_classes = [RolePermission]
    section = "inventory"

    def get(self, request):
        qs = Variant.objects.select_related("product").filter(product__is_archived=False, is_active=True).order_by("stock", "id")
        if q := request.query_params.get("q", "").strip():
            qs = qs.filter(Q(sku__icontains=q) | Q(product__name__icontains=q))
        if request.query_params.get("low") == "1":
            qs = qs.filter(stock__lte=F("low_stock_at") + F("reserved"))
        pages = Pages()
        rows = [{"id": v.id, "sku": v.sku, "name": v.product.name, "option": " / ".join(filter(None, [v.size, v.colour])),
                 "stock": v.stock, "reserved": v.reserved, "available": v.available, "low_stock_at": v.low_stock_at}
                for v in pages.paginate_queryset(qs, request)]
        return pages.get_paginated_response(rows)

    def post(self, request):
        try:
            variant_id, change = int(request.data["variant_id"]), int(request.data["change"])
        except (KeyError, TypeError, ValueError):
            raise ShopError("Enter a whole number to add or remove.")
        get_object_or_404(Variant, pk=variant_id)
        reason = str(request.data.get("reason", "")).strip()[:30] or "adjustment"
        if not change or abs(change) > 100_000:
            raise ShopError("Enter a sensible, non-zero quantity.")
        variant = inventory.adjust(variant_id, change, reason, actor=request.user)
        audit(request, "inventory.adjust", variant.sku, change=change, reason=reason)
        return Response({"stock": variant.stock})


class Movements(ReadOnly):
    section = "inventory"
    serializer_class = s.MovementSerializer

    def get_queryset(self):
        return StockMovement.objects.select_related("variant__product", "actor")


class Orders(ReadOnly):
    section = "orders"

    def list(self, request):
        orders.expire_stale()
        p = request.query_params
        qs = Order.objects.all()
        if p.get("status"):
            qs = qs.filter(status=p["status"])
        if q := p.get("q", "").strip():
            qs = qs.filter(Q(reference__icontains=q) | Q(name__icontains=q) | Q(phone__icontains=q))
        rows = [{"id": o.id, "reference": o.reference, "created_at": o.created_at, "name": o.name, "county": o.county,
                 "payment_method": o.payment_method, "total": o.total, "status": o.status,
                 "status_label": o.get_status_display(), "rider": o.rider, "is_mock": o.is_mock}
                for o in self.paginate_queryset(qs)]
        return self.get_paginated_response(rows)


class OrderAdmin(APIView):
    permission_classes = [RolePermission]
    section = "orders"

    def payload(self, order):
        from apps.orders.models import TRANSITIONS
        data = orders.order_payload(order)
        data["rider"] = order.rider
        allowed = TRANSITIONS[order.status] - {"payment_failed", "pending"}
        if not order.paid:
            allowed -= {"refunded"}
        if order.status == "pending" and order.payment_method != "cod":
            allowed -= {"confirmed"}  # online orders are confirmed by the payment, not by hand
        data["next_statuses"] = sorted(allowed)
        return data

    def get(self, request, reference):
        return Response(self.payload(get_object_or_404(Order, reference=reference)))

    def patch(self, request, reference):
        order = get_object_or_404(Order, reference=reference)
        if "rider" in request.data:
            order.rider = str(request.data["rider"])[:80]
            order.save(update_fields=["rider"])
            audit(request, "orders.assign", reference, rider=order.rider)
        if status := request.data.get("status"):
            current = self.payload(order)["next_statuses"]
            if status not in current:
                raise ShopError("That status change is not allowed for this order.")
            if status == "refunded" and not can(request.user, "payments", True):
                raise ShopError("Only a manager can issue refunds.", "forbidden", 403)
            order = orders.set_status(order, status, str(request.data.get("note", ""))[:200], request.user)
            audit(request, "orders.status", reference, status=status)
        return Response(self.payload(order))


def customers_queryset():
    return User.objects.filter(is_staff=False).annotate(
        order_count=Count("orders", distinct=True),
        spent=Sum("orders__total", filter=Q(orders__status__in=SOLD))).order_by("-id")


class Customers(APIView):
    permission_classes = [RolePermission]
    section = "customers"

    def get(self, request):
        qs = customers_queryset().select_related("profile")
        if q := request.query_params.get("q", "").strip():
            qs = qs.filter(Q(first_name__icontains=q) | Q(email__icontains=q))
        pages = Pages()
        return pages.get_paginated_response([
            {"id": u.id, "name": u.first_name, "email": u.email, "phone": getattr(getattr(u, "profile", None), "phone", ""),
             "orders": u.order_count, "spent": u.spent or 0, "joined": u.date_joined, "active": u.is_active}
            for u in pages.paginate_queryset(qs, request)])


class Staff(APIView):
    permission_classes = [RolePermission]
    section = "staff"

    def get(self, request):
        return Response({"roles": ROLES, "results": [
            {"id": u.id, "name": u.first_name, "email": u.email, "role": "owner" if u.is_superuser else
             next(iter(roles_of(u)), ""), "active": u.is_active}
            for u in User.objects.filter(is_staff=True).order_by("id")]})

    @transaction.atomic
    def post(self, request):
        """Create a staff member, or change an existing one's role or access."""
        email = str(request.data.get("email", "")).strip().lower()
        role = request.data.get("role")
        if role not in ROLES or "@" not in email:
            raise ShopError("Enter an email and choose a role.")
        user = User.objects.filter(username=email).first()
        if user and user.is_superuser:
            raise ShopError("The owner account cannot be changed here.")
        if not user:
            password = str(request.data.get("password", ""))
            validate_password(password)
            user = User.objects.create_user(username=email, email=email, password=password,
                                            first_name=str(request.data.get("name", ""))[:100])
        elif not user.is_staff:
            # Promoting a shopper account would hand admin rights to whoever registered that email.
            raise ShopError("That email belongs to a customer account. Use a work email.")
        user.is_staff = True
        user.is_active = request.data.get("active", True) is not False
        user.save()
        user.groups.set([Group.objects.get_or_create(name=role)[0]])
        audit(request, "staff.save", email, role=role, active=user.is_active)
        return Response({"ok": True})


class Overview(APIView):
    permission_classes = [RolePermission]
    section = "overview"

    def get(self, request):
        orders.expire_stale()
        money = can(request.user, "payments")
        sold = Order.objects.filter(status__in=SOLD)
        today = timezone.localdate()
        since = today - timedelta(days=13)
        daily = {r["day"]: r for r in sold.filter(created_at__date__gte=since).annotate(day=TruncDate("created_at"))
                 .values("day").annotate(total=Sum("total"), n=Count("id")).order_by("day")}
        revenue = sold.aggregate(t=Sum("total"))["t"] or 0
        count = sold.count()
        best = (OrderItem.objects.filter(order__status__in=SOLD).values("name")
                .annotate(units=Sum("quantity"), sales=Sum(F("unit_price") * F("quantity"))).order_by("-units")[:6])
        low = Variant.objects.select_related("product").filter(
            is_active=True, product__is_archived=False, stock__lte=F("low_stock_at") + F("reserved")).order_by("stock")
        stats = {
            "total_orders": Order.objects.count(),
            "pending_orders": Order.objects.filter(status__in=["pending", "confirmed", "processing", "packed"]).count(),
            "completed_orders": Order.objects.filter(status="delivered").count(),
            "cancelled_orders": Order.objects.filter(status="cancelled").count(),
            "customers": User.objects.filter(is_staff=False).count(),
        }
        if money:
            stats.update(revenue=revenue, revenue_today=sold.filter(created_at__date=today).aggregate(t=Sum("total"))["t"] or 0,
                         average_order=revenue // count if count else 0)
        days = [since + timedelta(days=i) for i in range(14)]
        return Response({
            "stats": stats,
            "daily": [{"date": d, "orders": daily.get(d, {}).get("n", 0),
                       **({"total": daily.get(d, {}).get("total", 0)} if money else {})} for d in days],
            "best": [{"name": b["name"], "units": b["units"], **({"sales": b["sales"]} if money else {})} for b in best],
            "low_stock_count": low.count(),
            "low_stock": [{"sku": v.sku, "name": str(v), "available": v.available} for v in low[:8]],
            "needs_review": Payment.objects.filter(needs_review=True).count() if money else 0,
        })


def safe_cell(value):
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


class Report(APIView):
    permission_classes = [RolePermission]
    section = "reports"

    def get(self, request, kind):
        if kind == "orders":
            head = ["Reference", "Date", "Status", "Customer", "Phone", "County", "Method", "Subtotal", "Discount",
                    "Delivery", "Total", "Mock"]
            rows = ([o.reference, o.created_at.date(), o.status, o.name, o.phone, o.county, o.payment_method,
                     o.subtotal, o.discount, o.delivery_fee, o.total, o.is_mock] for o in Order.objects.all())
        elif kind == "products":
            head = ["SKU", "Name", "Category", "Price", "Stock", "Sold", "Published"]
            rows = ([p.sku, p.name, str(p.category), p.price, p.stock_total, p.sold_count, p.is_published]
                    for p in Product.objects.select_related("category__parent").order_by("sku"))
        elif kind == "customers":
            head = ["Name", "Email", "Orders", "Spent"]
            rows = ([u.first_name, u.email, u.order_count, u.spent or 0] for u in customers_queryset())
        else:
            raise ShopError("Unknown report.", "not_found", 404)
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="phlaw-{kind}.csv"'
        writer = csv.writer(response)
        writer.writerow(head)
        writer.writerows([[safe_cell(c) for c in row] for row in rows])
        audit(request, "reports.export", kind)
        return response


class Session(APIView):
    """What the signed-in staff member may see and change."""

    def get(self, request):
        if not (request.user.is_authenticated and request.user.is_staff):
            return Response({"staff": False})
        return Response({"staff": True, "name": request.user.first_name, "roles": sorted(roles_of(request.user)),
                         "view": [x for x in ACCESS if can(request.user, x)],
                         "change": [x for x in ACCESS if can(request.user, x, True)]})
