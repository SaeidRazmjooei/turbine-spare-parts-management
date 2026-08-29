"""URL configuration for the reports app."""
from django.urls import path

from apps.reports import views

urlpatterns = [
    path("dashboard/", views.DashboardView.as_view(), name="dashboard"),
    path("list/", views.ReportListView.as_view(), name="report-list"),
    path("generate/", views.ReportGenerateView.as_view(), name="report-generate"),
    path("import/spare-parts/", views.ImportSparePartsView.as_view(), name="import-spare-parts"),
    path("import/confirm/", views.ImportConfirmView.as_view(), name="import-confirm"),
    path("import/history/", views.ImportHistoryView.as_view(), name="import-history"),
]
