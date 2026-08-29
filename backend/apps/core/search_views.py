"""Global search API view."""
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.search_service import get_total_count, global_search


class GlobalSearchView(APIView):
    """Global search endpoint.

    GET /api/v1/search/?q=<query>&limit=5

    Returns grouped results across all major domain models.
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        query = request.query_params.get("q", "").strip()
        limit = int(request.query_params.get("limit", 5))

        if not query or len(query) < 2:
            return Response(
                {
                    "query": query,
                    "total_count": 0,
                    "results": {},
                }
            )

        results = global_search(query, limit_per_group=limit)

        return Response(
            {
                "query": query,
                "total_count": get_total_count(results),
                "results": results,
            }
        )
