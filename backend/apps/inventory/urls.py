"""URL configuration for the inventory app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.inventory import views

router = DefaultRouter()
router.register("transactions", views.InventoryTransactionViewSet)
router.register("", views.InventoryViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
