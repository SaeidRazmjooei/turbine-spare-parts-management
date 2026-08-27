"""URL configuration for the warehouses app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.warehouses import views

router = DefaultRouter()
router.register("locations", views.WarehouseLocationViewSet)
router.register("", views.WarehouseViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
