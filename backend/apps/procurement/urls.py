"""URL configuration for the procurement app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.procurement import views

router = DefaultRouter()
router.register("items", views.ProcurementRequestItemViewSet)
router.register("", views.ProcurementRequestViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
