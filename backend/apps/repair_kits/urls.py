"""URL configuration for the repair_kits app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.repair_kits import views

router = DefaultRouter()
router.register("items", views.RepairKitItemViewSet)
router.register("", views.RepairKitViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
