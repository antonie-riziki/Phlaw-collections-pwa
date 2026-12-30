from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils.text import slugify

from .restrictions import check_restricted


class Category(models.Model):
    name = models.CharField(max_length=80)
    slug = models.SlugField(max_length=100, unique=True)
    parent = models.ForeignKey("self", null=True, blank=True, related_name="children", on_delete=models.PROTECT)
    description = models.CharField(max_length=200, blank=True)
    image = models.CharField(max_length=200, blank=True)
    position = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "name"]
        verbose_name_plural = "categories"

    def clean(self):
        check_restricted(self.name, self.description)

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.parent.name} / {self.name}" if self.parent else self.name


class Collection(models.Model):
    """Rooms and curated bundles. Products join many without being duplicated."""

    ROOM, BUNDLE = "room", "bundle"
    kind = models.CharField(max_length=10, choices=[(ROOM, "Shop by room"), (BUNDLE, "Bundle")])
    name = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=220, blank=True)
    image = models.CharField(max_length=200, blank=True)
    bundle_percent = models.PositiveSmallIntegerField(default=0, validators=[MaxValueValidator(60)])
    position = models.PositiveIntegerField(default=0)
    products = models.ManyToManyField("Product", related_name="collections", blank=True)

    class Meta:
        ordering = ["position", "name"]

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=140, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)
    sku = models.CharField(max_length=40, unique=True)
    category = models.ForeignKey(Category, related_name="products", on_delete=models.PROTECT,
                                 help_text="Always a subcategory.")
    description = models.TextField()
    price = models.PositiveIntegerField(help_text="KSh")
    previous_price = models.PositiveIntegerField(null=True, blank=True)
    brand = models.CharField(max_length=60, blank=True)
    material = models.CharField(max_length=60, blank=True)
    gender = models.CharField(max_length=10, blank=True, choices=[("women", "Women"), ("men", "Men"),
                                                                   ("girls", "Girls"), ("boys", "Boys"), ("unisex", "Unisex")])
    age_group = models.CharField(max_length=10, blank=True, choices=[("adult", "Adult"), ("teen", "Teen"),
                                                                     ("kids", "Kids"), ("baby", "Baby")])
    audiences = models.JSONField(default=list, blank=True, help_text="e.g. mothers, fathers")
    specifications = models.JSONField(default=dict, blank=True)
    alt_names = models.CharField(max_length=250, blank=True, help_text="Other names shoppers use")
    size_chart = models.CharField(max_length=20, blank=True)
    is_featured = models.BooleanField(default=False)
    is_published = models.BooleanField(default=False)
    is_archived = models.BooleanField(default=False)
    is_mock = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0)
    review_count = models.PositiveIntegerField(default=0)
    sold_count = models.PositiveIntegerField(default=0)
    stock_total = models.IntegerField(default=0, help_text="Cached sum of sellable variant stock")
    search_text = models.TextField(blank=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-sold_count", "id"]
        indexes = [models.Index(fields=["is_published", "is_archived", "category"]), models.Index(fields=["price"])]

    def clean(self):
        check_restricted(self.name, self.description, self.alt_names, " ".join(map(str, self.specifications.values())))
        if self.previous_price and self.previous_price <= self.price:
            self.previous_price = None

    def save(self, *args, **kwargs):
        self.clean()
        if not self.slug:
            self.slug = slugify(self.name)[:160]
        cat = self.category
        self.search_text = " ".join(filter(None, [
            self.name, self.alt_names, self.brand, self.material, self.gender, self.age_group, cat.name,
            cat.parent.name if cat.parent else "", self.sku, " ".join(map(str, self.specifications.values())),
        ])).lower()
        super().save(*args, **kwargs)

    @property
    def discount_percent(self):
        if not self.previous_price:
            return 0
        return round((self.previous_price - self.price) * 100 / self.previous_price)

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, related_name="images", on_delete=models.CASCADE)
    url = models.CharField(max_length=300)
    alt = models.CharField(max_length=160, blank=True)
    colour = models.CharField(max_length=30, blank=True)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]


class Variant(models.Model):
    product = models.ForeignKey(Product, related_name="variants", on_delete=models.CASCADE)
    sku = models.CharField(max_length=60, unique=True)
    size = models.CharField(max_length=20, blank=True)
    colour = models.CharField(max_length=30, blank=True)
    stock = models.PositiveIntegerField(default=0)
    reserved = models.PositiveIntegerField(default=0)
    low_stock_at = models.PositiveIntegerField(default=4)
    price_override = models.PositiveIntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["id"]
        constraints = [models.UniqueConstraint(fields=["product", "size", "colour"], name="unique_variant")]

    @property
    def available(self):
        return max(self.stock - self.reserved, 0) if self.is_active else 0

    def __str__(self):
        return f"{self.product.name} {self.size} {self.colour}".strip()


class Review(models.Model):
    product = models.ForeignKey(Product, related_name="reviews", on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=60)
    rating = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    comment = models.CharField(max_length=600, blank=True)
    is_approved = models.BooleanField(default=True)
    is_mock = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
