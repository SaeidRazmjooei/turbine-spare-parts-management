"""URL configuration for the equipment app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.equipment import views

router = DefaultRouter()
router.register("components", views.EquipmentComponentViewSet)
router.register("", views.EquipmentViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
