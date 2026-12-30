from django.core.validators import validate_email
from rest_framework import serializers
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Knowledge, Message, Subscriber


class MessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Message
        fields = ["name", "contact", "body"]


class Contact(APIView):
    throttle_scope = "form"

    def post(self, request):
        data = MessageSerializer(data=request.data)
        data.is_valid(raise_exception=True)
        data.save()
        return Response({"message": "Thank you. We have your message and will get back to you."}, status=201)


class Newsletter(APIView):
    throttle_scope = "form"

    def post(self, request):
        email = str(request.data.get("email", "")).strip().lower()
        validate_email(email)
        Subscriber.objects.get_or_create(email=email)
        return Response({"message": "You are subscribed."}, status=201)


class Help(APIView):
    def get(self, request):
        return Response([{"topic": k.topic, "answer": k.answer} for k in Knowledge.objects.filter(is_active=True)])
