"""URL configuration for the turbines app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.turbines import views

router = DefaultRouter()
router.register("disciplines", views.DisciplineViewSet)
router.register("", views.TurbineViewSet)
router.register("systems", views.TurbineSystemViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
