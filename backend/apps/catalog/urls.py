from django.urls import path

from . import views

urlpatterns = [
    path("bootstrap/", views.Bootstrap.as_view()),
    path("home/", views.Home.as_view()),
    path("products/", views.ProductList.as_view()),
    path("products/<slug:slug>/", views.ProductDetail.as_view()),
    path("products/<slug:slug>/reviews/", views.ReviewCreate.as_view()),
    path("collections/<slug:slug>/", views.CollectionDetail.as_view()),
    path("search/suggest/", views.Suggest.as_view()),
]
