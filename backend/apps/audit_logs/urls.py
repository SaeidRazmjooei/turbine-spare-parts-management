"""URL configuration for the audit_logs app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.audit_logs import views

router = DefaultRouter()
router.register("", views.AuditLogViewSet, basename="auditlog")

urlpatterns = [
    path("", include(router.urls)),
]
