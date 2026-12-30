from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.conf import settings
from django.core.mail import send_mail
from django.db import transaction
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers, viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.cart.services import merge_guest_cart
from apps.catalog.models import Product
from apps.core.errors import ShopError
from apps.core.util import normalise_phone

from .models import Address, Profile, WishlistItem

PREFERENCE_KEYS = {"email_offers", "sms_updates", "favourite_categories", "clothing_size", "shoe_size"}


def user_payload(user):
    if not user.is_authenticated:
        return None
    profile = Profile.objects.get_or_create(user=user)[0]
    return {"name": user.first_name, "email": user.email, "phone": profile.phone,
            "preferences": profile.preferences, "is_staff": user.is_staff}


def sign_in(request, user):
    guest_cart = request.session.get("cart_id")
    login(request, user)
    if guest_cart:
        merge_guest_cart(guest_cart, user)
        request.session.pop("cart_id", None)


class Me(APIView):
    def get(self, request):
        return Response({"user": user_payload(request.user)})

    def patch(self, request):
        if not request.user.is_authenticated:
            raise ShopError("Sign in first.", "auth", 401)
        profile = Profile.objects.get_or_create(user=request.user)[0]
        if "name" in request.data:
            request.user.first_name = str(request.data["name"]).strip()[:100]
            request.user.save(update_fields=["first_name"])
        if "phone" in request.data:
            phone = str(request.data["phone"]).strip()
            profile.phone = normalise_phone(phone) if phone else ""
        if isinstance(request.data.get("preferences"), dict):
            profile.preferences = {k: v for k, v in request.data["preferences"].items() if k in PREFERENCE_KEYS}
        profile.save()
        return Response({"user": user_payload(request.user)})


class RegisterSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=100, min_length=2)
    email = serializers.EmailField(max_length=150)
    phone = serializers.CharField(max_length=20, required=False, allow_blank=True)
    password = serializers.CharField(max_length=128)


class Register(APIView):
    throttle_scope = "auth"

    @transaction.atomic
    def post(self, request):
        data = RegisterSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        d = data.validated_data
        email = d["email"].lower()
        if User.objects.filter(username=email).exists():
            raise ShopError("An account with that email already exists. Sign in instead.", "exists")
        validate_password(d["password"], User(username=email, email=email, first_name=d["name"]))
        user = User.objects.create_user(username=email, email=email, password=d["password"], first_name=d["name"])
        Profile.objects.create(user=user, phone=normalise_phone(d["phone"]) if d.get("phone") else "")
        sign_in(request, user)
        return Response({"user": user_payload(user)}, status=201)


class Login(APIView):
    throttle_scope = "auth"

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        user = authenticate(request, username=email, password=str(request.data.get("password", "")))
        if not user:
            raise ShopError("Email or password is incorrect.", "bad_credentials")
        sign_in(request, user)
        return Response({"user": user_payload(user)})


class Logout(APIView):
    def post(self, request):
        logout(request)
        return Response({"user": None})


class ChangePassword(APIView):
    permission_classes = [IsAuthenticated]
    throttle_scope = "auth"

    def post(self, request):
        if not request.user.check_password(str(request.data.get("current", ""))):
            raise ShopError("Your current password is incorrect.")
        new = str(request.data.get("password", ""))
        validate_password(new, request.user)
        request.user.set_password(new)
        request.user.save()
        update_session_auth_hash(request, request.user)
        return Response({"ok": True})


class PasswordReset(APIView):
    throttle_scope = "auth"

    def post(self, request):
        user = User.objects.filter(username=str(request.data.get("email", "")).strip().lower()).first()
        if user:
            link = (f"{settings.SITE_URL}/reset-password?uid={urlsafe_base64_encode(force_bytes(user.pk))}"
                    f"&token={default_token_generator.make_token(user)}")
            send_mail("Reset your Phlaw Collections password", f"Set a new password: {link}", None, [user.email])
        # Same answer either way, so this cannot be used to discover accounts.
        return Response({"message": "If that email has an account, a reset link is on its way."})


class PasswordResetConfirm(APIView):
    throttle_scope = "auth"

    def post(self, request):
        try:
            user = User.objects.get(pk=urlsafe_base64_decode(str(request.data.get("uid", ""))).decode())
        except (ValueError, User.DoesNotExist, UnicodeDecodeError):
            user = None
        if not user or not default_token_generator.check_token(user, str(request.data.get("token", ""))):
            raise ShopError("That reset link is invalid or has expired.")
        password = str(request.data.get("password", ""))
        validate_password(password, user)
        user.set_password(password)
        user.save()
        return Response({"ok": True})


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        exclude = ["user"]


class Addresses(viewsets.ModelViewSet):
    serializer_class = AddressSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = None

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user)

    def _save(self, serializer):
        address = serializer.save(user=self.request.user)
        if address.is_default:
            self.get_queryset().exclude(pk=address.pk).update(is_default=False)

    perform_create = perform_update = _save


class Wishlist(APIView):
    permission_classes = [IsAuthenticated]

    def _ids(self, request):
        return Response({"ids": list(request.user.wishlist.values_list("product_id", flat=True))})

    def get(self, request):
        return self._ids(request)

    def post(self, request):
        ids = request.data.get("ids")
        if not isinstance(ids, list):
            raise ShopError("Nothing to save.")
        for product in Product.objects.filter(id__in=[i for i in ids if isinstance(i, int)][:100], is_published=True):
            WishlistItem.objects.get_or_create(user=request.user, product=product)
        return self._ids(request)

    def delete(self, request):
        pid = request.query_params.get("id", "")
        if pid.isdigit():
            request.user.wishlist.filter(product_id=int(pid)).delete()
        return self._ids(request)
