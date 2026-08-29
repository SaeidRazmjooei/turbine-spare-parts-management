"""Views for the risk_engine app.

Provides:
- CRUD for weight configuration
- On-demand criticality calculation
- On-demand risk assessment
- View stored assessments
- Redundancy calculation for equipment
"""
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.equipment.models import Equipment
from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment
from apps.risk_engine.serializers import (
    CriticalityCalculationRequestSerializer,
    CriticalityResultSerializer,
    CriticalityWeightConfigSerializer,
    RedundancyResultSerializer,
    RiskAssessmentRequestSerializer,
    RiskAssessmentSerializer,
)
from apps.risk_engine.services import (
    CriticalityEngine,
    RedundancyEngine,
    RiskEngine,
)
from apps.spare_parts.models import SparePart


class CriticalityWeightConfigViewSet(viewsets.ModelViewSet):
    """ViewSet for managing criticality weight configurations.

    Administrators can create, update, and activate different
    weighting profiles to tune the criticality scoring system.
    """

    queryset = CriticalityWeightConfig.objects.all()
    serializer_class = CriticalityWeightConfigSerializer
    search_fields = ["name", "description"]
    filterset_fields = ["active"]
    ordering_fields = ["name", "created_at"]
    permission_classes = [permissions.IsAuthenticated]

    @action(detail=True, methods=["post"], url_path="activate")
    def activate(self, request, pk=None):
        """Activate this config and deactivate all others.

        POST /api/v1/risk-engine/weights/{id}/activate/
        """
        config = self.get_object()
        # Deactivate all others
        CriticalityWeightConfig.objects.filter(active=True).update(active=False)
        config.active = True
        config.save(update_fields=["active", "updated_at"])
        serializer = self.get_serializer(config)
        return Response(serializer.data)


class RiskAssessmentViewSet(viewsets.ReadOnlyModelViewSet):
    """Read-only ViewSet for stored risk assessments.

    Assessments are created by the engine, not directly by users.
    """

    queryset = RiskAssessment.objects.select_related(
        "equipment", "spare_part", "config_used", "assessed_by"
    ).all()
    serializer_class = RiskAssessmentSerializer
    search_fields = [
        "equipment__equipment_tag",
        "spare_part__part_number",
        "risk_level",
    ]
    filterset_fields = ["target_type", "risk_type", "risk_level", "equipment", "spare_part"]
    ordering_fields = ["score", "assessed_at", "risk_level"]
    permission_classes = [permissions.IsAuthenticated]


class RiskEngineViewSet(viewsets.ViewSet):
    """Action-only ViewSet for on-demand engine calculations.

    Endpoints:
    - POST /api/v1/risk-engine/calculate-criticality/
    - POST /api/v1/risk-engine/assess-risk/
    - POST /api/v1/risk-engine/equipment-risk/
    - POST /api/v1/risk-engine/spare-risk/
    - POST /api/v1/risk-engine/redundancy/
    """

    permission_classes = [permissions.IsAuthenticated]

    def _get_config(self, config_id=None):
        """Get weight config by ID or active default."""
        if config_id:
            try:
                return CriticalityWeightConfig.objects.get(id=config_id)
            except CriticalityWeightConfig.DoesNotExist:
                return None
        return CriticalityEngine.get_active_config()

    @action(detail=False, methods=["post"], url_path="calculate-criticality")
    def calculate_criticality(self, request):
        """Calculate criticality score for a spare part or equipment.

        POST /api/v1/risk-engine/calculate-criticality/
        {
            "spare_part_id": "uuid" | "equipment_id": "uuid",
            "config_id": "uuid"  // optional
        }
        """
        serializer = CriticalityCalculationRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        config = self._get_config(data.get("config_id"))
        if config is None:
            return Response(
                {"detail": "Config not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if data.get("spare_part_id"):
            try:
                spare_part = SparePart.objects.get(id=data["spare_part_id"])
            except SparePart.DoesNotExist:
                return Response(
                    {"detail": "Spare part not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            result = CriticalityEngine.calculate_for_spare_part(spare_part, config)
        else:
            try:
                equipment = Equipment.objects.get(id=data["equipment_id"])
            except Equipment.DoesNotExist:
                return Response(
                    {"detail": "Equipment not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            result = CriticalityEngine.calculate_for_equipment(equipment, config)

        out = CriticalityResultSerializer(result)
        return Response(out.data)

    @action(detail=False, methods=["post"], url_path="assess-risk")
    def assess_risk(self, request):
        """Full risk assessment for a spare part or equipment.

        POST /api/v1/risk-engine/assess-risk/
        {
            "spare_part_id": "uuid" | "equipment_id": "uuid",
            "config_id": "uuid"  // optional
        }
        """
        serializer = RiskAssessmentRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        config = self._get_config(data.get("config_id"))
        if config is None:
            return Response(
                {"detail": "Config not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if data.get("spare_part_id"):
            try:
                spare_part = SparePart.objects.get(id=data["spare_part_id"])
            except SparePart.DoesNotExist:
                return Response(
                    {"detail": "Spare part not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            result = RiskEngine.assess_spare_part(
                spare_part, config, user=request.user
            )
        else:
            try:
                equipment = Equipment.objects.get(id=data["equipment_id"])
            except Equipment.DoesNotExist:
                return Response(
                    {"detail": "Equipment not found."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            result = RiskEngine.assess_equipment(
                equipment, config, user=request.user
            )

        # Fetch the just-created assessment for serialization
        assessment = RiskAssessment.objects.filter(
            target_type=result["target_type"],
        ).order_by("-assessed_at").first()

        out = RiskAssessmentSerializer(assessment)
        return Response(out.data)

    @action(detail=False, methods=["post"], url_path="equipment-risk")
    def equipment_risk(self, request):
        """Assess risk for equipment (convenience alias).

        POST /api/v1/risk-engine/equipment-risk/
        {"equipment_id": "uuid", "config_id": "uuid"}
        """
        equipment_id = request.data.get("equipment_id")
        config_id = request.data.get("config_id")

        if not equipment_id:
            return Response(
                {"detail": "equipment_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            equipment = Equipment.objects.get(id=equipment_id)
        except Equipment.DoesNotExist:
            return Response(
                {"detail": "Equipment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        config = self._get_config(config_id)
        result = RiskEngine.assess_equipment(equipment, config, user=request.user)

        assessment = RiskAssessment.objects.filter(
            target_type="equipment",
        ).order_by("-assessed_at").first()

        out = RiskAssessmentSerializer(assessment)
        return Response(out.data)

    @action(detail=False, methods=["post"], url_path="spare-risk")
    def spare_risk(self, request):
        """Assess risk for a spare part (convenience alias).

        POST /api/v1/risk-engine/spare-risk/
        {"spare_part_id": "uuid", "config_id": "uuid"}
        """
        spare_part_id = request.data.get("spare_part_id")
        config_id = request.data.get("config_id")

        if not spare_part_id:
            return Response(
                {"detail": "spare_part_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            spare_part = SparePart.objects.get(id=spare_part_id)
        except SparePart.DoesNotExist:
            return Response(
                {"detail": "Spare part not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        config = self._get_config(config_id)
        result = RiskEngine.assess_spare_part(spare_part, config, user=request.user)

        assessment = RiskAssessment.objects.filter(
            target_type="spare_part",
        ).order_by("-assessed_at").first()

        out = RiskAssessmentSerializer(assessment)
        return Response(out.data)

    @action(detail=False, methods=["post"], url_path="redundancy")
    def redundancy(self, request):
        """Calculate redundancy for a piece of equipment.

        POST /api/v1/risk-engine/redundancy/
        {"equipment_id": "uuid-or-int"}
        """
        equipment_id = request.data.get("equipment_id")
        if not equipment_id:
            return Response(
                {"detail": "equipment_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            equipment = Equipment.objects.get(id=equipment_id)
        except (Equipment.DoesNotExist, ValueError, TypeError):
            return Response(
                {"detail": "Equipment not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        result = RedundancyEngine.calculate(equipment)
        out = RedundancyResultSerializer(result)
        return Response(out.data)
