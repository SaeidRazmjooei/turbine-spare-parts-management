"""URL configuration for the spare_parts app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.spare_parts import views

router = DefaultRouter()
router.register("criticality-levels", views.CriticalityLevelViewSet)
router.register("alternatives", views.SparePartAlternativeViewSet)
router.register("", views.SparePartViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
