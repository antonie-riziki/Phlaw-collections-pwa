"""Populate the database with clearly-marked mock data. `manage.py seed [--reset]`"""
import os
import random
import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.models import Group, User
from django.core.management import call_command
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from django.utils.text import slugify

from apps.accounts.models import Profile
from apps.adminapi.permissions import ROLES
from apps.catalog import art, seed_data as data
from apps.catalog.models import Category, Collection, Product, ProductImage, Review, Variant
from apps.catalog.views import refresh_rating
from apps.delivery.models import Zone
from apps.inventory.models import StockMovement
from apps.orders.models import Order, OrderEvent, OrderItem
from apps.payments.models import Payment
from apps.promotions.models import Banner, Coupon, FlashDeal
from apps.support.models import Knowledge

BRANDS = {"kitchen-dining": ["Jikoni", "Tamu Home"], "bathroom-personal-care": ["Maji", "Pendo"],
          "home-living": ["Nyumbani", "Pendo"], "cleaning-laundry": ["Safi", "Jikoni"], "baby-kids": ["Toto", "Pendo"],
          "clothing-fashion": ["Mtaa", "Savanna"], "footwear": ["Safari Step", "Savanna"],
          "fashion-accessories": ["Savanna", "Mtaa"], "household-goods": ["Tembo", "Nyumbani"],
          "stationery-school": ["Elimu", "Tembo"]}


def write(name, svg):
    path = settings.MEDIA_ROOT / "seed" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(svg, encoding="utf-8")
    return f"{settings.MEDIA_URL}seed/{name}"


class Command(BaseCommand):
    help = "Load mock catalogue, customers, orders, reviews and promotions."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Wipe ALL data first (development only).")

    def handle(self, *args, **options):
        if options["reset"]:
            if not settings.DEBUG:
                raise CommandError("--reset is only allowed with DJANGO_DEBUG=1.")
            call_command("flush", interactive=False, verbosity=0)
        if Product.objects.exists():
            self.stdout.write("Data already present; nothing to do.")
            return
        with transaction.atomic():
            self.seed()

    def seed(self):
        rng = random.Random(254)
        now = timezone.now()
        subs, parents = {}, {}
        for i, (name, slug, desc, items, children) in enumerate(data.CATEGORIES):
            image = write(f"category-{slug}.svg", art.scene_svg(items, art.BACKDROPS[slug], 800, 800))
            parent = Category.objects.create(name=name, slug=slug, description=desc, image=image, position=i)
            for j, child in enumerate(children):
                subs[child] = Category.objects.create(name=child, slug=slugify(f"{slug.split('-')[0]} {child}"),
                                                      parent=parent, position=j)
                parents[child] = slug

        products, images_written = {}, set()
        rows = [r for r in data.PRODUCTS.strip().splitlines()]
        for n, row in enumerate(rows):
            name, sub, price, previous, shape, colours, sizes, material, alt = row.split("|")
            parent = parents[sub]
            colours = colours.split(",")
            sizes = sizes.split(",") if sizes else [""]
            gender, age = data.GENDERS.get(sub, ("", ""))
            if parent == "footwear":
                gender = "women" if name.startswith("Women") else "men" if name.startswith("Men") else "girls" if name.startswith("Girls") else "unisex"
                age = "kids" if sub in ("School Shoes", "Children's Shoes") else "adult"
            sku = f"PHL-{parent[:3].upper()}-{n + 1:04d}"
            specs = {"Material": material, "Colours": ", ".join(colours)}
            if sizes != [""]:
                specs["Sizes"] = ", ".join(sizes)
            product = Product.objects.create(
                name=name, sku=sku, category=subs[sub], price=int(price), previous_price=int(previous) if previous else None,
                brand=rng.choice(BRANDS[parent]), material=material, gender=gender, age_group=age,
                audiences=[sub.lower()] if sub in ("Mothers", "Fathers") else [], alt_names=alt, specifications=specs,
                size_chart="shoes" if parent == "footwear" else data.SIZE_CHARTS.get(sub, ""),
                description=(f"{name} from our {sub.lower()} range. Made with {material.lower()} and picked for everyday "
                             f"use in Kenyan homes. {'Check the size chart before ordering.' if parent in ('footwear', 'clothing-fashion') else 'Easy to clean and built to last.'} "
                             "This is demonstration product information."),
                is_featured=n % 4 == 0, is_published=True, is_mock=True, sold_count=rng.randint(3, 240))
            Product.objects.filter(pk=product.pk).update(created_at=now - timedelta(days=rng.randint(0, 90), minutes=n))
            position = 0
            for detail in (False, True):
                for colour in (colours if not detail else colours[:1]):
                    file = f"{shape}-{slugify(colour)}-{parent}{'-detail' if detail else ''}.svg"
                    url = f"{settings.MEDIA_URL}seed/{file}"
                    if file not in images_written:
                        write(file, art.product_svg(shape, colour, parent, detail))
                        images_written.add(file)
                    ProductImage.objects.create(product=product, url=url, colour="" if detail else colour,
                                                position=position, alt=f"{name} in {colour.lower()}{', close up' if detail else ''}")
                    position += 1
            roll = rng.random()
            v = 0
            for colour in colours:
                for size in sizes:
                    v += 1
                    stock = 0 if roll < .03 or (len(colours) * len(sizes) > 1 and rng.random() < .08) else (
                        rng.randint(1, 4) if roll > .93 else rng.randint(6, 40))
                    variant = Variant.objects.create(product=product, sku=f"{sku}-{v:02d}", size=size,
                                                     colour=colour, stock=stock)
                    StockMovement.objects.create(variant=variant, change=stock, stock_after=stock, reason="opening stock")
            Product.objects.filter(pk=product.pk).update(
                stock_total=sum(x.stock for x in product.variants.all()))
            products[name] = product

        for name, slug, desc, sub_names, items, bg in data.ROOMS:
            room = Collection.objects.create(kind="room", name=name, slug=slug, description=desc,
                                             image=write(f"room-{slug}.svg", art.scene_svg(items, bg, 900, 600)),
                                             position=Collection.objects.count())
            room.products.set(Product.objects.filter(category__name__in=sub_names))
        for name, slug, percent, desc, names in data.BUNDLES:
            bundle = Collection.objects.create(kind="bundle", name=name, slug=slug, description=desc,
                                               bundle_percent=percent, position=Collection.objects.count())
            bundle.products.set([products[n] for n in names])

        for name, counties, fee, free, lo, hi, cod in data.ZONES:
            Zone.objects.create(name=name, counties=counties, fee=fee, free_over=free, days_min=lo, days_max=hi, cod_allowed=cod)
        for topic, words, answer in data.KNOWLEDGE:
            Knowledge.objects.create(topic=topic, keywords=words, answer=answer)

        Coupon.objects.create(code="KARIBU10", kind="percent", value=10, min_subtotal=1000, description="10% off orders from KSh 1,000")
        Coupon.objects.create(code="SAVE200", kind="fixed", value=200, min_subtotal=2000, description="KSh 200 off orders from KSh 2,000")
        Coupon.objects.create(code="FREEDEL", kind="free_delivery", min_subtotal=3000, description="Free delivery from KSh 3,000")
        flash = ["Insulated Vacuum Flask 1.8L", "Cotton Bedsheet Set", "Unisex Running Sneakers", "Spin Mop and Bucket Set",
                 "Women's Structured Handbag", "Non-Stick Cooking Pot with Lid 6L", "Living Room Carpet 5x7", "Durable School Backpack"]
        for i, name in enumerate(flash):
            product = products[name]
            FlashDeal.objects.create(product=product, price=round(product.price * .8 / 10) * 10,
                                     ends_at=now + timedelta(days=3, hours=i))

        Banner.objects.create(placement="announcement", title="Free Nairobi delivery on orders over KSh 5,000", position=0)
        for i, (title, sub, cta, link, items, bg) in enumerate([
            ("Everything your home needs", "Sufurias, bedding, buckets and more at market-friendly prices.", "Shop kitchen", "/shop?category=kitchen-dining",
             [("pot", "Red"), ("flask", "Black"), ("cup", "Yellow"), ("container", "Teal")], ("#f4e4cf", "#dcbf96")),
            ("Back to school, sorted", "Bags, shoes, books and lunch boxes. Save 7% on the pack.", "Get the pack", "/bundles/back-to-school",
             [("backpack", "Navy"), ("formal", "Black"), ("lunchbox", "Red"), ("pencil", "Red")], ("#dfe7f4", "#b9c9e4")),
            ("Dress the whole family", "Clothing and footwear for every age.", "Shop fashion", "/shop?category=clothing-fashion",
             [("dress", "Maroon"), ("shirt", "Navy"), ("sneaker", "Red"), ("handbag", "Brown")], ("#eeeae6", "#d2cac2")),
        ]):
            Banner.objects.create(placement="hero", title=title, subtitle=sub, cta_label=cta, link=link, position=i,
                                  image=write(f"hero-{i}.svg", art.scene_svg(items, bg, 1400, 640, .8)))
        for i, (title, sub, link, items, bg) in enumerate([
            ("Bedroom refresh", "Bedsheets, duvets and pillows.", "/rooms/bedroom", [("pillow", "White"), ("blanket", "Teal")], ("#e9e2ee", "#c9bdd5")),
            ("Little ones", "Gentle essentials for babies and kids.", "/rooms/baby-kids-room", [("toy", "Red"), ("romper", "Teal")], ("#f7e4ea", "#e5c2ce")),
        ]):
            Banner.objects.create(placement="campaign", title=title, subtitle=sub, cta_label="Shop now", link=link, position=i,
                                  image=write(f"campaign-{i}.svg", art.scene_svg(items, bg, 1000, 460, .85)))

        for name in list(products)[::1]:
            product = products[name]
            for _ in range(rng.choice([0, 1, 2, 3, 3, 4, 6])):
                rating = rng.choices([5, 4, 3], [5, 4, 1])[0]
                Review.objects.create(product=product, name=rng.choice(data.PEOPLE), rating=rating, is_mock=True,
                                      comment=rng.choice(data.REVIEW_TEXT[rating]))
            refresh_rating(product)

        for role in ROLES:
            Group.objects.get_or_create(name=role)

        customers = []
        for i, person in enumerate(data.PEOPLE[:12]):
            email = f"customer{i + 1}@example.com"
            user = User.objects.create_user(username=email, email=email, first_name=person)
            user.set_unusable_password()
            user.save()
            Profile.objects.create(user=user, phone=f"2547000000{i:02d}")
            customers.append(user)

        variants = list(Variant.objects.select_related("product").filter(stock__gt=5))
        flows = ["delivered"] * 8 + ["confirmed", "processing", "packed", "dispatched", "cancelled"]
        for i in range(60):
            user = rng.choice(customers)
            status = rng.choice(flows)
            picks = rng.sample(variants, rng.randint(1, 4))
            subtotal = sum(v.product.price for v in picks)
            method = rng.choice(["mpesa", "mpesa", "card", "cod"])
            order = Order.objects.create(
                user=user, status=status, name=user.first_name, phone=user.profile.phone, email=user.email,
                address="Demo address", county="Nairobi", town="Nairobi", estate=rng.choice(["Umoja", "South B", "Kasarani", "Kilimani"]),
                payment_method=method, subtotal=subtotal, delivery_fee=200, total=subtotal + 200, zone="Nairobi",
                eta="1–2 business days", stock_committed=status != "cancelled", is_mock=True)
            for v in picks:
                OrderItem.objects.create(order=order, product=v.product, variant=v, name=v.product.name, sku=v.sku,
                                         option=" / ".join(filter(None, [v.size, v.colour])),
                                         image=v.product.images.first().url, unit_price=v.product.price, quantity=1)
            when = now - timedelta(days=rng.randint(0, 29), hours=rng.randint(0, 10))
            Order.objects.filter(pk=order.pk).update(created_at=when)
            event = OrderEvent.objects.create(order=order, status=status, note="Demo order history.")
            OrderEvent.objects.filter(pk=event.pk).update(created_at=when)
            if status != "cancelled":
                Payment.objects.create(order=order, provider="demo", method=method, amount=order.total,
                                       status="success" if method != "cod" or status == "delivered" else "pending")

        if not User.objects.filter(is_superuser=True).exists():
            email = os.getenv("ADMIN_EMAIL", "admin@phlaw.example")
            password = os.getenv("ADMIN_PASSWORD") or secrets.token_urlsafe(12)
            User.objects.create_superuser(username=email, email=email, password=password, first_name="Owner")
            shown = "set from ADMIN_PASSWORD" if os.getenv("ADMIN_PASSWORD") else f"{password}  (shown once)"
            self.stdout.write(self.style.WARNING(f"Owner login: {email}  password: {shown}"))
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(products)} mock products."))
