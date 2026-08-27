"""URL configuration for the documents app."""
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.documents import views

router = DefaultRouter()
router.register("", views.DocumentViewSet)

urlpatterns = [
    path("", include(router.urls)),
]
