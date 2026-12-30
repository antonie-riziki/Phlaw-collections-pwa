from django.db import transaction
from rest_framework import serializers

from apps.catalog.models import Category, Collection, Product, ProductImage, Review, Variant
from apps.core.models import AuditLog
from apps.delivery.models import Zone
from apps.inventory import services as inventory
from apps.inventory.models import StockMovement
from apps.payments.models import Payment
from apps.promotions.models import Banner, Coupon, FlashDeal
from apps.support.models import Knowledge, Message


class CategorySerializer(serializers.ModelSerializer):
    parent_name = serializers.CharField(source="parent.name", read_only=True, default="")

    class Meta:
        model = Category
        fields = ["id", "name", "slug", "parent", "parent_name", "description", "image", "position", "is_active"]

    def validate_parent(self, parent):
        if parent and (parent.parent_id or (self.instance and parent.pk == self.instance.pk)):
            raise serializers.ValidationError("Choose a top-level category.")
        return parent


class CollectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Collection
        fields = ["id", "kind", "name", "slug", "description", "image", "bundle_percent", "position", "products"]


class ImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ["id", "url", "alt", "colour", "position"]
        read_only_fields = ["id"]


class VariantSerializer(serializers.ModelSerializer):
    id = serializers.IntegerField(required=False)
    stock = serializers.IntegerField(min_value=0, required=False)

    class Meta:
        model = Variant
        fields = ["id", "sku", "size", "colour", "stock", "reserved", "low_stock_at", "price_override", "is_active"]
        read_only_fields = ["reserved"]
        extra_kwargs = {"sku": {"validators": [], "required": False, "allow_blank": True}}
        validators = []


class ProductSerializer(serializers.ModelSerializer):
    variants = VariantSerializer(many=True, required=False)
    images = ImageSerializer(many=True, required=False)
    category_name = serializers.CharField(source="category.__str__", read_only=True)

    class Meta:
        model = Product
        fields = ["id", "name", "slug", "sku", "category", "category_name", "description", "price", "previous_price",
                  "brand", "material", "gender", "age_group", "audiences", "specifications", "alt_names", "size_chart",
                  "is_featured", "is_published", "is_archived", "is_mock", "stock_total", "sold_count", "variants",
                  "images", "collections"]
        read_only_fields = ["slug", "stock_total", "sold_count", "is_mock"]
        extra_kwargs = {"collections": {"required": False}, "price": {"min_value": 1}}

    def validate_category(self, category):
        if not category.parent_id:
            raise serializers.ValidationError("Choose a subcategory.")
        return category

    @transaction.atomic
    def save(self, **kwargs):
        data = {**self.validated_data, **kwargs}
        variants = data.pop("variants", None)
        images = data.pop("images", None)
        collections = data.pop("collections", None)
        product = self.instance or Product()
        for key, value in data.items():
            setattr(product, key, value)
        if product.is_archived:
            product.is_published = False
        product.save()
        if collections is not None:
            product.collections.set(collections)
        if images is not None:
            product.images.all().delete()
            for i, image in enumerate(images):
                ProductImage.objects.create(product=product, **{**image, "position": i})
        actor = self.context["request"].user
        if variants is not None:
            self._save_variants(product, variants, actor)
        elif not product.variants.exists():
            self._save_variants(product, [{}], actor)
        inventory.refresh_product_stock([product.pk])
        product.refresh_from_db()
        self.instance = product
        return product

    def _save_variants(self, product, variants, actor):
        existing = {v.id: v for v in product.variants.all()}
        seen, keys = set(), set()
        for n, data in enumerate(variants, 1):
            key = (data.get("size", "").strip(), data.get("colour", "").strip())
            if key in keys:
                raise serializers.ValidationError({"variants": "Each size and colour combination must be unique."})
            keys.add(key)
        for n, data in enumerate(variants, 1):
            data = dict(data)
            stock = data.pop("stock", None)
            variant = existing.get(data.pop("id", None))
            sku = data.get("sku") or (variant.sku if variant else f"{product.sku}-{n:02d}")
            data["sku"] = sku
            if Variant.objects.filter(sku=sku).exclude(pk=variant.pk if variant else None).exists():
                raise serializers.ValidationError({"variants": f"SKU {sku} is already in use."})
            if variant:
                for key, value in data.items():
                    setattr(variant, key, value)
                variant.save()
            else:
                variant = Variant.objects.create(product=product, **data)
            seen.add(variant.id)
            if stock is not None and stock != variant.stock:
                inventory.adjust(variant.id, stock - variant.stock, "stock count", product.sku, actor)
        # Keep history: options removed from the form are switched off, not deleted.
        product.variants.exclude(id__in=seen).update(is_active=False)


class MovementSerializer(serializers.ModelSerializer):
    item = serializers.CharField(source="variant.__str__", read_only=True)
    sku = serializers.CharField(source="variant.sku", read_only=True)
    by = serializers.CharField(source="actor.first_name", read_only=True, default="System")

    class Meta:
        model = StockMovement
        fields = ["id", "created_at", "item", "sku", "change", "stock_after", "reason", "reference", "by"]


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = "__all__"
        read_only_fields = ["used_count"]

    def validate(self, data):
        kind = data.get("kind", getattr(self.instance, "kind", None))
        value = data.get("value", getattr(self.instance, "value", 0))
        if kind == Coupon.PERCENT and not 1 <= value <= 90:
            raise serializers.ValidationError({"value": "A percentage must be between 1 and 90."})
        return data


class FlashDealSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = FlashDeal
        fields = ["id", "product", "product_name", "price", "starts_at", "ends_at", "is_active"]

    def validate(self, data):
        product = data.get("product", getattr(self.instance, "product", None))
        price = data.get("price", getattr(self.instance, "price", 0))
        if not 0 < price < product.price:
            raise serializers.ValidationError({"price": f"Must be below the regular price of KSh {product.price:,}."})
        if not data.get("ends_at", getattr(self.instance, "ends_at", None)):
            raise serializers.ValidationError({"ends_at": "A flash deal needs an end time."})
        return data


def plain(model_class, extra_read_only=()):
    meta = type("Meta", (), {"model": model_class, "fields": "__all__", "read_only_fields": list(extra_read_only)})
    return type(f"{model_class.__name__}Serializer", (serializers.ModelSerializer,), {"Meta": meta})


BannerSerializer = plain(Banner)
ZoneSerializer = plain(Zone)
KnowledgeSerializer = plain(Knowledge)
MessageSerializer = plain(Message, ["name", "contact", "body", "created_at"])


class ReviewAdminSerializer(serializers.ModelSerializer):
    product_name = serializers.CharField(source="product.name", read_only=True)

    class Meta:
        model = Review
        fields = ["id", "product_name", "name", "rating", "comment", "is_approved", "is_mock", "created_at"]
        read_only_fields = ["name", "rating", "comment", "is_mock", "created_at"]


class PaymentSerializer(serializers.ModelSerializer):
    reference = serializers.CharField(source="order.reference", read_only=True)

    class Meta:
        model = Payment
        fields = ["id", "created_at", "reference", "provider", "method", "amount", "status", "receipt", "needs_review"]


class AuditSerializer(serializers.ModelSerializer):
    by = serializers.CharField(source="actor.email", read_only=True, default="")

    class Meta:
        model = AuditLog
        fields = ["id", "created_at", "by", "action", "target", "detail", "ip"]
