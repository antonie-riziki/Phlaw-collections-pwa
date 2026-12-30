from django.urls import path

from . import views

urlpatterns = [
    path("contact/", views.Contact.as_view()),
    path("newsletter/", views.Newsletter.as_view()),
    path("help/", views.Help.as_view()),
]
