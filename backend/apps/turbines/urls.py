"""URL configuration for the turbines app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.turbines import views

router = DefaultRouter()
# Register specific prefixes BEFORE the root viewset so they match first
router.register("disciplines", views.DisciplineViewSet)
router.register("systems", views.TurbineSystemViewSet)
router.register("", views.TurbineViewSet)  # Root must be LAST

urlpatterns = [
    path("", include(router.urls)),
]
