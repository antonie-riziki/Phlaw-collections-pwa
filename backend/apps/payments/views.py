from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.errors import ShopError

from . import services
from .providers import get_provider


@method_decorator(csrf_exempt, name="dispatch")
class Callback(APIView):
    """Server-to-server result from a gateway. Authenticated by signature, not by session."""
    authentication_classes = []

    def post(self, request, provider):
        if provider not in ("mpesa", "card"):
            raise ShopError("Unknown provider.", "not_found", 404)
        body = request.body
        result = get_provider(provider).parse_callback(body, request.headers)
        services.settle(result, {"callback": True})
        return Response({"ok": True})
