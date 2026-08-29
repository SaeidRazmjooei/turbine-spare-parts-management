"""Views for the repair_kits app."""
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.repair_kits.serializers import (
    RepairKitItemCreateSerializer,
    RepairKitItemSerializer,
    RepairKitListSerializer,
    RepairKitSerializer,
    KitAvailabilitySerializer,
    WarehouseAvailabilitySerializer,
)
from apps.repair_kits.services import RepairKitService
from apps.spare_parts.models import SparePart


class RepairKitViewSet(viewsets.ModelViewSet):
    """ViewSet for managing repair kits.

    Endpoints:
        GET    /repair-kits/               — List all kits
        POST   /repair-kits/               — Create kit
        GET    /repair-kits/{id}/          — Kit detail
        PATCH  /repair-kits/{id}/          — Update kit
        DELETE /repair-kits/{id}/          — Delete kit
        POST   /repair-kits/{id}/add-item/       — Add item to kit
        POST   /repair-kits/{id}/remove-item/    — Remove item from kit
        GET    /repair-kits/{id}/availability/   — Check availability (all warehouses)
        POST   /repair-kits/{id}/availability/   — Check availability (specific warehouse)
        GET    /repair-kits/{id}/shortages/      — List shortage items
    """

    queryset = RepairKit.objects.prefetch_related("kit_items__spare_part").all()
    serializer_class = RepairKitSerializer
    permission_classes = [permissions.IsAuthenticated]
    search_fields = ["name", "part_number", "description"]
    filterset_fields = ["active", "equipment", "component", "kit_type"]
    ordering_fields = ["name", "part_number", "created_at"]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return RepairKitListSerializer
        return RepairKitSerializer

    @action(detail=True, methods=["post"], url_path="add-item")
    def add_item(self, request, pk=None):
        """Add an item to a repair kit.

        POST /repair-kits/{id}/add-item/
        Body: { "spare_part": <id>, "required_quantity": <int> }
        """
        kit = self.get_object()
        serializer = RepairKitItemCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        spare_part_id = serializer.validated_data["spare_part"]
        required_quantity = serializer.validated_data["required_quantity"]

        try:
            spare_part = SparePart.objects.get(pk=spare_part_id)
        except SparePart.DoesNotExist:
            return Response(
                {"detail": "Spare part not found."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        item, created = RepairKitItem.objects.get_or_create(
            repair_kit=kit,
            spare_part=spare_part,
            defaults={"required_quantity": required_quantity},
        )

        if not created:
            # Update quantity if already exists
            item.required_quantity = required_quantity
            item.save(update_fields=["required_quantity"])
            return Response(
                RepairKitItemSerializer(item).data,
                status=status.HTTP_200_OK,
            )

        return Response(
            RepairKitItemSerializer(item).data,
            status=status.HTTP_201_CREATED,
        )

    @action(detail=True, methods=["post"], url_path="remove-item")
    def remove_item(self, request, pk=None):
        """Remove an item from a repair kit.

        POST /repair-kits/{id}/remove-item/
        Body: { "spare_part": <id> }
        """
        kit = self.get_object()
        spare_part_id = request.data.get("spare_part")

        if not spare_part_id:
            return Response(
                {"detail": "spare_part is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            item = RepairKitItem.objects.get(
                repair_kit=kit, spare_part_id=spare_part_id
            )
        except RepairKitItem.DoesNotExist:
            return Response(
                {"detail": "Item not found in this kit."},
                status=status.HTTP_404_NOT_FOUND,
            )

        item.delete()
        return Response(
            {"detail": "Item removed from kit."},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get", "post"], url_path="availability")
    def availability(self, request, pk=None):
        """Check kit availability.

        GET  /repair-kits/{id}/availability/           — All warehouses
        POST /repair-kits/{id}/availability/           — Specific warehouse
        Body: { "warehouse_id": <int> }
        """
        kit = self.get_object()

        warehouse_id = None
        if request.method == "POST":
            warehouse_id = request.data.get("warehouse_id")

        result = RepairKitService.check_availability(
            kit, warehouse_id=warehouse_id
        )

        data = {
            "kit_id": result.kit_id,
            "kit_part_number": result.kit_part_number,
            "kit_name": result.kit_name,
            "kit_type": result.kit_type,
            "status": result.status,
            "is_available": result.is_available,
            "items": [
                {
                    "spare_part_id": i.spare_part_id,
                    "spare_part_number": i.spare_part_number,
                    "spare_part_description": i.spare_part_description,
                    "required_quantity": i.required_quantity,
                    "available_quantity": i.available_quantity,
                    "shortage": i.shortage,
                    "status": i.status,
                }
                for i in result.items
            ],
            "shortages": [
                {
                    "spare_part_id": i.spare_part_id,
                    "spare_part_number": i.spare_part_number,
                    "spare_part_description": i.spare_part_description,
                    "required_quantity": i.required_quantity,
                    "available_quantity": i.available_quantity,
                    "shortage": i.shortage,
                    "status": i.status,
                }
                for i in result.shortages
            ],
            "warehouses_checked": result.warehouses_checked,
            "total_parts_required": result.total_parts_required,
            "total_parts_available": result.total_parts_available,
            "total_shortage": result.total_shortage,
        }

        return Response(data)

    @action(detail=True, methods=["get"], url_path="shortages")
    def shortages(self, request, pk=None):
        """List items with shortages for a kit.

        GET /repair-kits/{id}/shortages/
        """
        kit = self.get_object()
        warehouse_id = request.query_params.get("warehouse_id")

        shortage_items = RepairKitService.get_shortages(
            kit, warehouse_id=warehouse_id
        )

        data = [
            {
                "spare_part_id": i.spare_part_id,
                "spare_part_number": i.spare_part_number,
                "spare_part_description": i.spare_part_description,
                "required_quantity": i.required_quantity,
                "available_quantity": i.available_quantity,
                "shortage": i.shortage,
                "status": i.status,
            }
            for i in shortage_items
        ]

        return Response({
            "kit_id": str(kit.pk),
            "kit_part_number": kit.part_number,
            "shortage_count": len(data),
            "shortages": data,
        })


class RepairKitItemViewSet(viewsets.ModelViewSet):
    """ViewSet for managing repair kit items."""

    queryset = RepairKitItem.objects.select_related(
        "repair_kit", "spare_part"
    ).all()
    serializer_class = RepairKitItemSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["repair_kit", "spare_part"]
    ordering_fields = ["required_quantity", "created_at"]
