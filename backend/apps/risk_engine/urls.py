"""URL configuration for the risk_engine app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.risk_engine import views

router = DefaultRouter()
router.register("weights", views.CriticalityWeightConfigViewSet)
router.register("assessments", views.RiskAssessmentViewSet)
router.register("", views.RiskEngineViewSet, basename="risk-engine")

urlpatterns = [
    path("", include(router.urls)),
]
