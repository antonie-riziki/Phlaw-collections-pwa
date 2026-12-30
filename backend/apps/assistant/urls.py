from django.urls import path

from .views import Chat

urlpatterns = [path("assistant/", Chat.as_view())]
