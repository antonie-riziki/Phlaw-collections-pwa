from django.urls import include, path
from rest_framework.routers import SimpleRouter

from . import views as v

router = SimpleRouter()
for prefix, view in [("products", v.Products), ("categories", v.Categories), ("collections", v.Collections),
                     ("coupons", v.Coupons), ("flash-deals", v.FlashDeals), ("banners", v.Banners), ("zones", v.Zones),
                     ("knowledge", v.KnowledgeAdmin), ("messages", v.Messages), ("reviews", v.Reviews),
                     ("payments", v.Payments), ("audit", v.Audit), ("movements", v.Movements), ("orders", v.Orders)]:
    router.register(prefix, view, basename=f"admin-{prefix}")

urlpatterns = [
    path("session/", v.Session.as_view()),
    path("overview/", v.Overview.as_view()),
    path("upload/", v.Upload.as_view()),
    path("inventory/", v.Inventory.as_view()),
    path("customers/", v.Customers.as_view()),
    path("staff/", v.Staff.as_view()),
    path("reports/<str:kind>/", v.Report.as_view()),
    path("orders/<str:reference>/", v.OrderAdmin.as_view()),
    path("", include(router.urls)),
]
