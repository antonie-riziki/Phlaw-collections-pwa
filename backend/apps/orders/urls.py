from django.urls import path

from apps.payments.views import Callback

from . import views

urlpatterns = [
    path("checkout/", views.Checkout.as_view()),
    path("orders/", views.MyOrders.as_view()),
    path("orders/lookup/", views.OrderLookup.as_view()),
    path("orders/<str:reference>/", views.OrderDetail.as_view()),
    path("orders/<str:reference>/cancel/", views.Cancel.as_view()),
    path("orders/<str:reference>/pay/", views.Pay.as_view()),
    path("orders/<str:reference>/simulate/", views.Simulate.as_view()),
    path("payments/callback/<str:provider>/", Callback.as_view()),
]
