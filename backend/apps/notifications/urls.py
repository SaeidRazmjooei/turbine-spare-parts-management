"""URL configuration for the notifications app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.notifications import views

router = DefaultRouter()
router.register("", views.NotificationViewSet, basename="notification")

urlpatterns = [
    path("", include(router.urls)),
]
