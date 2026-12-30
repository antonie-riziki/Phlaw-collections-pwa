from django.urls import include, path
from rest_framework.routers import SimpleRouter

from . import views

router = SimpleRouter()
router.register("account/addresses", views.Addresses, basename="address")

urlpatterns = [
    path("auth/me/", views.Me.as_view()),
    path("auth/register/", views.Register.as_view()),
    path("auth/login/", views.Login.as_view()),
    path("auth/logout/", views.Logout.as_view()),
    path("auth/password/", views.ChangePassword.as_view()),
    path("auth/reset/", views.PasswordReset.as_view()),
    path("auth/reset/confirm/", views.PasswordResetConfirm.as_view()),
    path("account/wishlist/", views.Wishlist.as_view()),
    path("", include(router.urls)),
]
