from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler as drf_handler


class ShopError(Exception):
    """A business-rule failure that is safe to show to the person."""

    def __init__(self, message, code="invalid", status=400, details=None):
        super().__init__(message)
        self.message, self.code, self.status, self.details = message, code, status, details


def _first_message(data):
    if isinstance(data, dict):
        key, value = next(iter(data.items()))
        msg = _first_message(value)
        return msg if key in ("detail", "non_field_errors") else f"{str(key).replace('_', ' ').capitalize()}: {msg}"
    if isinstance(data, list) and data:
        return _first_message(data[0])
    return str(data)


def exception_handler(exc, context):
    if isinstance(exc, ShopError):
        return Response({"error": {"code": exc.code, "message": exc.message, "details": exc.details}}, status=exc.status)
    if isinstance(exc, DjangoValidationError):
        return Response({"error": {"code": "invalid", "message": " ".join(exc.messages)}}, status=400)
    response = drf_handler(exc, context)
    if response is not None:
        code = getattr(exc, "default_code", "error")
        response.data = {"error": {"code": code, "message": _first_message(response.data), "details": response.data}}
    return response
