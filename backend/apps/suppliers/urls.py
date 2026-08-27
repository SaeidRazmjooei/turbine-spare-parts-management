"""URL configuration for the suppliers app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.suppliers import views

router = DefaultRouter()
router.register("parts", views.SupplierPartViewSet)
router.register("", views.SupplierViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
