"""API URL configuration for all v1 endpoints."""
from django.urls import include, path

urlpatterns = [
    path("accounts/", include("apps.accounts.urls")),
    path("turbines/", include("apps.turbines.urls")),
    path("equipment/", include("apps.equipment.urls")),
    path("spare-parts/", include("apps.spare_parts.urls")),
    path("warehouses/", include("apps.warehouses.urls")),
    path("inventory/", include("apps.inventory.urls")),
    path("repair-kits/", include("apps.repair_kits.urls")),
    path("procurement/", include("apps.procurement.urls")),
    path("suppliers/", include("apps.suppliers.urls")),
    path("maintenance/", include("apps.maintenance.urls")),
    path("documents/", include("apps.documents.urls")),
    path("reports/", include("apps.reports.urls")),
    path("notifications/", include("apps.notifications.urls")),
    path("audit-logs/", include("apps.audit_logs.urls")),
]
