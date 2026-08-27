"""Pagination classes for the API."""
from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """Standard pagination (25 items per page)."""

    page_size = 25
    page_size_query_param = "page_size"
    max_page_size = 100


class SmallPagination(PageNumberPagination):
    """Small pagination (10 items per page)."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50


class LargePagination(PageNumberPagination):
    """Large pagination (100 items per page)."""

    page_size = 100
    page_size_query_param = "page_size"
    max_page_size = 500
