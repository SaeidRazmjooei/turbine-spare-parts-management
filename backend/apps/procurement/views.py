"""Views for the procurement app."""
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.core.enums import ProcurementStatus
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.procurement.serializers import (
    ProcurementRequestItemSerializer,
    ProcurementRequestListSerializer,
    ProcurementRequestSerializer,
    StatusTransitionSerializer,
    ProcurementDashboardSerializer,
    PriorityCalculationSerializer,
    CriticalPartSerializer,
)
from apps.procurement.models import VALID_TRANSITIONS
from apps.procurement.services import ProcurementService
from apps.spare_parts.models import SparePart


class ProcurementRequestViewSet(viewsets.ModelViewSet):
    """ViewSet for managing procurement requests.

    Endpoints:
        GET    /procurement/                   — List all requests
        POST   /procurement/                   — Create request
        GET    /procurement/{id}/              — Request detail
        PATCH  /procurement/{id}/              — Update request
        DELETE /procurement/{id}/              — Delete request
        POST   /procurement/{id}/transition/   — Transition status
        GET    /procurement/dashboard/         — Dashboard summary
        GET    /procurement/critical-parts/    — Critical parts needing procurement
        POST   /procurement/calculate-priority/ — Calculate priority for a spare part
        POST   /procurement/auto-requirement/  — Auto-create procurement for a spare part
    """

    queryset = ProcurementRequest.objects.select_related(
        "requested_by", "approved_by", "turbine"
    ).prefetch_related("items__spare_part", "items__supplier")
    serializer_class = ProcurementRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ["request_number", "title", "description"]
    filterset_fields = ["status", "priority", "turbine", "requested_by"]
    ordering_fields = [
        "request_number", "status", "priority",
        "total_estimated_cost", "created_at", "needed_by_date",
    ]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return ProcurementRequestListSerializer
        return ProcurementRequestSerializer

    @action(detail=True, methods=["post"], url_path="transition")
    def transition(self, request, pk=None):
        """Transition procurement request to a new status.

        POST /procurement/{id}/transition/
        Body: { "status": "pending_approval", "notes": "Submitting for review" }
        """
        procurement = self.get_object()
        serializer = StatusTransitionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        new_status = serializer.validated_data["status"]
        notes = serializer.validated_data.get("notes", "")

        # Validate transition
        allowed = VALID_TRANSITIONS.get(procurement.status, [])
        if new_status not in allowed:
            return Response(
                {
                    "detail": (
                        f"Cannot transition from '{procurement.status}' "
                        f"to '{new_status}'. "
                        f"Allowed: {allowed}"
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Set approval info
        old_status = procurement.status
        procurement.status = new_status

        if new_status == ProcurementStatus.APPROVED:
            procurement.approved_by = request.user
            procurement.approval_date = timezone.now()
        elif new_status == ProcurementStatus.PENDING_APPROVAL:
            procurement.approved_by = None
            procurement.approval_date = None

        procurement.save()

        return Response({
            "detail": f"Status changed from '{old_status}' to '{new_status}'.",
            "request_number": procurement.request_number,
            "old_status": old_status,
            "new_status": new_status,
            "allowed_transitions": VALID_TRANSITIONS.get(new_status, []),
        })

    @action(detail=False, methods=["get"], url_path="dashboard")
    def dashboard(self, request):
        """Get procurement dashboard summary.

        GET /procurement/dashboard/
        """
        summary = ProcurementService.get_dashboard_summary()
        serializer = ProcurementDashboardSerializer(summary)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="critical-parts")
    def critical_parts(self, request):
        """Get critical spare parts needing procurement.

        GET /procurement/critical-parts/
        """
        parts = ProcurementService.get_critical_parts_needing_procurement()
        serializer = CriticalPartSerializer(parts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="calculate-priority")
    def calculate_priority(self, request):
        """Calculate procurement priority for a spare part.

        POST /procurement/calculate-priority/
        Body: { "spare_part_id": <id> }
        """
        spare_part_id = request.data.get("spare_part_id")
        if not spare_part_id:
            return Response(
                {"detail": "spare_part_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            spare_part = SparePart.objects.get(pk=spare_part_id)
        except SparePart.DoesNotExist:
            return Response(
                {"detail": "Spare part not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        shortage = ProcurementService.calculate_shortage(spare_part)
        calc = ProcurementService.calculate_priority(spare_part, shortage=shortage)
        serializer = PriorityCalculationSerializer(calc)
        return Response(serializer.data)

    @action(detail=False, methods=["post"], url_path="auto-requirement")
    def auto_requirement(self, request):
        """Auto-create a procurement request for a spare part with shortage.

        POST /procurement/auto-requirement/
        Body: { "spare_part_id": <id> }
        """
        spare_part_id = request.data.get("spare_part_id")
        if not spare_part_id:
            return Response(
                {"detail": "spare_part_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            spare_part = SparePart.objects.get(pk=spare_part_id)
        except SparePart.DoesNotExist:
            return Response(
                {"detail": "Spare part not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        result = ProcurementService.create_auto_requirement(
            spare_part, requested_by=request.user
        )

        if result is None:
            return Response(
                {"detail": "No shortage detected. No procurement request created."},
                status=status.HTTP_200_OK,
            )

        return Response(
            ProcurementRequestSerializer(result).data,
            status=status.HTTP_201_CREATED,
        )


class ProcurementRequestItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing procurement request items."""

    queryset = ProcurementRequestItem.objects.select_related(
        "procurement_request", "spare_part", "supplier"
    ).all()
    serializer_class = ProcurementRequestItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["procurement_request", "spare_part", "supplier"]
    ordering_fields = ["quantity_required", "unit_price", "created_at"]
