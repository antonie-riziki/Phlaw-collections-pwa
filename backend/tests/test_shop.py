import json
from datetime import timedelta

from django.contrib.auth.models import Group, User
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.utils import timezone

from apps.catalog.models import Category, Product, Variant
from apps.inventory import services as inventory
from apps.inventory.models import Reservation
from apps.orders.models import Order
from apps.orders.services import expire_stale
from apps.payments.models import Payment
from apps.payments.providers import SimulatedProvider

CHECKOUT = {"name": "Jane W", "phone": "0712 345 678", "address": "House 4", "county": "Nairobi",
            "town": "Nairobi", "payment_method": "mpesa"}


class ShopTest(TestCase):
    @classmethod
    def setUpClass(cls):
        import tempfile
        cls._media = override_settings(MEDIA_ROOT=__import__("pathlib").Path(tempfile.mkdtemp()))
        cls._media.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media.disable()

    @classmethod
    def setUpTestData(cls):
        call_command("seed", verbosity=0)

    def setUp(self):
        cache.clear()

    def post(self, url, data, client=None, **kw):
        return (client or self.client).post(url, json.dumps(data), content_type="application/json", **kw)

    def variant(self, stock=10, name="Plastic Stool"):
        v = Product.objects.get(name=name).variants.first()
        inventory.adjust(v.id, stock - v.stock, "test")
        v.refresh_from_db()
        return v

    def add(self, variant, qty=1, client=None):
        return self.post("/api/cart/items/", {"variant_id": variant.id, "quantity": qty}, client)

    def test_catalogue_size_and_search(self):
        self.assertGreaterEqual(Product.objects.count(), 100)
        for query, expected in [("sufuria", "Sufuria"), ("school shoes", "School Shoes"), ("sufria", "Sufuria"),
                                ("storage containers", "Containers"), ("thermos", "Flask")]:
            names = [p["name"] for p in self.client.get("/api/products/", {"q": query}).json()["results"]]
            self.assertTrue(any(expected in n for n in names[:3]), f"{query}: {names[:3]}")
        empty = self.client.get("/api/products/", {"q": "zzzzqqq"}).json()
        self.assertEqual(empty["count"], 0)
        self.assertTrue(empty["suggestions"])

    def test_restricted_goods_cannot_be_saved(self):
        category = Category.objects.filter(parent__isnull=False).first()
        for name in ["Samsung Smartphone", "Electric Kettle", "Red Wine 750ml"]:
            with self.assertRaises(ValidationError):
                Product.objects.create(name=name, sku=name[:10], category=category, price=100, description="x")
        Product.objects.create(name="Wine Glasses Set", sku="WG1", category=category, price=100, description="Glass")

    def test_reservation_then_payment_deducts_stock_once(self):
        v = self.variant(stock=3)
        self.add(v, 2)
        order = self.post("/api/checkout/", {**CHECKOUT, "idempotency_key": "abcdefgh1"}).json()
        again = self.post("/api/checkout/", {**CHECKOUT, "idempotency_key": "abcdefgh1"}).json()
        self.assertEqual(order["reference"], again["reference"])
        v.refresh_from_db()
        self.assertEqual((v.stock, v.reserved, v.available), (3, 2, 1))
        pay = self.post(f"/api/orders/{order['reference']}/pay/", {}).json()
        self.assertTrue(pay["simulated"])
        body = json.dumps({"provider_ref": pay["provider_ref"], "success": True, "amount": pay["amount"]}).encode()
        for _ in range(2):  # gateways retry callbacks
            r = self.client.post("/api/payments/callback/mpesa/", body, content_type="application/json",
                                 headers={"X-Signature": SimulatedProvider.sign(body)})
            self.assertEqual(r.status_code, 200)
        v.refresh_from_db()
        self.assertEqual((v.stock, v.reserved), (1, 0))
        self.assertEqual(Order.objects.get(reference=order["reference"]).status, "confirmed")

    def test_forged_callback_rejected(self):
        r = self.client.post("/api/payments/callback/mpesa/", b"{}", content_type="application/json",
                             headers={"X-Signature": "bad"})
        self.assertEqual(r.status_code, 403)

    def test_cannot_oversell(self):
        v = self.variant(stock=1)
        self.assertEqual(self.add(v, 2).status_code, 409)
        other = self.client_class()
        self.add(v, 1)
        self.add(v, 1, other)
        self.assertEqual(self.post("/api/checkout/", CHECKOUT).status_code, 201)
        self.assertEqual(self.post("/api/checkout/", CHECKOUT, other).status_code, 409)

    def test_expired_reservation_releases_stock(self):
        v = self.variant(stock=2)
        self.add(v, 2)
        ref = self.post("/api/checkout/", CHECKOUT).json()["reference"]
        Reservation.objects.update(expires_at=timezone.now() - timedelta(minutes=1))
        expire_stale()
        v.refresh_from_db()
        self.assertEqual((v.available, Order.objects.get(reference=ref).status), (2, "payment_failed"))
        self.assertEqual(self.post(f"/api/orders/{ref}/pay/", {}).status_code, 200)

    def test_prices_come_from_server(self):
        v = self.variant(stock=20, name="Cotton String Mop")
        self.add(v, 4)
        cart = self.post("/api/cart/coupon/", {"code": "karibu10"}).json()
        self.assertEqual((cart["subtotal"], cart["coupon_discount"]), (1400, 140))
        r = self.post("/api/checkout/", {**CHECKOUT, "expected_total": 1})
        self.assertEqual(r.status_code, 409)

    def test_order_privacy_and_lookup(self):
        v = self.variant()
        self.add(v)
        ref = self.post("/api/checkout/", CHECKOUT).json()["reference"]
        stranger = self.client_class()
        self.assertEqual(stranger.get(f"/api/orders/{ref}/").status_code, 403)
        self.assertEqual(self.post("/api/orders/lookup/", {"reference": ref, "phone": "0799999999"}, stranger).status_code, 404)
        self.assertEqual(self.post("/api/orders/lookup/", {"reference": ref, "phone": "+254712345678"}, stranger).status_code, 200)

    def test_guest_posts_need_csrf(self):
        strict = self.client_class(enforce_csrf_checks=True)
        self.assertEqual(self.add(self.variant(), client=strict).status_code, 403)

    def test_cash_on_delivery_and_cancel_restocks(self):
        v = self.variant(stock=5)
        self.add(v, 2)
        order = self.post("/api/checkout/", {**CHECKOUT, "payment_method": "cod"}).json()
        v.refresh_from_db()
        self.assertEqual((order["status"], v.stock), ("confirmed", 3))
        self.post(f"/api/orders/{order['reference']}/cancel/", {})
        v.refresh_from_db()
        self.assertEqual(v.stock, 5)

    def test_admin_roles(self):
        self.assertEqual(self.client.get("/api/admin/overview/").status_code, 403)
        staff = User.objects.create_user("picker@x.co", password="pw-long-enough-1", is_staff=True)
        staff.groups.add(Group.objects.get(name="fulfilment"))
        self.client.force_login(staff)
        overview = self.client.get("/api/admin/overview/").json()
        self.assertNotIn("revenue", overview["stats"])
        self.assertEqual(self.client.get("/api/admin/orders/").status_code, 200)
        self.assertEqual(self.client.get("/api/admin/coupons/").status_code, 403)
        self.assertEqual(self.client.get("/api/admin/staff/").status_code, 403)
        self.assertEqual(self.post("/api/admin/products/", {}).status_code, 403)

    def test_admin_product_create_and_archive(self):
        self.client.force_login(User.objects.get(is_superuser=True))
        category = Category.objects.filter(parent__isnull=False).first()
        data = {"name": "Test Ladle", "sku": "T-1", "category": category.id, "price": 200, "description": "A ladle",
                "is_published": True, "variants": [{"colour": "Red", "stock": 4}]}
        r = self.post("/api/admin/products/", data)
        self.assertEqual(r.status_code, 201, r.content)
        self.assertEqual(r.json()["stock_total"], 4)
        bad = self.post("/api/admin/products/", {**data, "name": "Electric Ladle", "sku": "T-2"})
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(self.client.delete(f"/api/admin/products/{r.json()['id']}/").status_code, 204)
        self.assertTrue(Product.objects.get(sku="T-1").is_archived)

    def test_assistant_uses_catalogue(self):
        r = self.post("/api/assistant/", {"message": "I need kitchen essentials for a new house. My budget is KSh 5,000."}).json()
        self.assertTrue(r["products"])
        self.assertLessEqual(sum(p["price"] for p in r["products"]), 5000)
        for p in r["products"]:
            self.assertEqual(Variant.objects.filter(product_id=p["id"]).exists(), True)
        self.assertIn("KSh 400", self.post("/api/assistant/", {"message": "delivery to Kisumu?"}).json()["reply"])
