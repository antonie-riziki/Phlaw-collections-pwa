from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.errors import ShopError

from .engine import get_assistant


class Chat(APIView):
    throttle_scope = "assistant"

    def post(self, request):
        message = str(request.data.get("message", "")).strip()[:300]
        if not message:
            raise ShopError("Type a message first.")
        context = request.data.get("context")
        return Response(get_assistant().reply(request, message, context if isinstance(context, dict) else {}))
