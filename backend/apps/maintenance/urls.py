"""URL configuration for the maintenance app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.maintenance import views

router = DefaultRouter()
router.register("", views.MaintenanceRecordViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
