"""Views for the inventory app.

Provides CRUD for inventory records plus stock operation endpoints:
receive, issue, reserve, release, transfer, return, adjust, damage, quarantine.
All operations go through the service layer for atomicity.
"""
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from apps.inventory.models import Inventory, InventoryTransaction
from apps.inventory.serializers import (
    AdjustStockSerializer,
    DamageStockSerializer,
    InventoryListSerializer,
    InventorySerializer,
    InventoryTransactionSerializer,
    IssueStockSerializer,
    QuarantineStockSerializer,
    ReceiveStockSerializer,
    ReleaseStockSerializer,
    ReserveStockSerializer,
    ReturnStockSerializer,
    TransferStockSerializer,
)
from apps.inventory.services import InsufficientStockError, InventoryService


class InventoryViewSet(viewsets.ModelViewSet):
    """ViewSet for managing inventory records.

    Provides CRUD plus stock operation endpoints:
    - POST /inventory/{id}/receive/      → Receive stock
    - POST /inventory/{id}/issue/        → Issue stock
    - POST /inventory/{id}/reserve/      → Reserve stock
    - POST /inventory/{id}/release/      → Release reservation
    - POST /inventory/{id}/transfer/     → Transfer to another inventory
    - POST /inventory/{id}/return/       → Return issued stock
    - POST /inventory/{id}/adjust/       → Manual adjustment
    - POST /inventory/{id}/damage/       → Mark as damaged
    - POST /inventory/{id}/quarantine/   → Quarantine stock
    - GET  /inventory/{id}/history/      → Transaction history
    - GET  /inventory/{id}/stock-status/ → Required vs Available comparison
    """

    queryset = Inventory.objects.select_related(
        "spare_part", "warehouse", "location"
    ).all()
    serializer_class = InventorySerializer
    search_fields = [
        "spare_part__part_number",
        "spare_part__short_description",
        "warehouse__name",
        "warehouse__code",
    ]
    filterset_fields = ["spare_part", "warehouse", "location"]
    ordering_fields = [
        "quantity_on_hand",
        "reserved_quantity",
        "available_quantity",
        "last_count_date",
        "created_at",
    ]
    permission_classes = [permissions.IsAuthenticated]

    def get_serializer_class(self):  # type: ignore[override]
        """Use lightweight serializer for list actions."""
        if self.action == "list":
            return InventoryListSerializer
        return InventorySerializer

    # ----- Stock Operations -----

    @action(detail=True, methods=["post"], url_path="receive")
    def receive(self, request, pk=None):
        """Receive stock into inventory.

        POST /api/v1/inventory/{id}/receive/
        """
        serializer = ReceiveStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.receive(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            InventorySerializer(inventory).data,
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], url_path="issue")
    def issue(self, request, pk=None):
        """Issue stock from inventory.

        POST /api/v1/inventory/{id}/issue/
        """
        serializer = IssueStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.issue(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="reserve")
    def reserve(self, request, pk=None):
        """Reserve stock (makes it unavailable for issue).

        POST /api/v1/inventory/{id}/reserve/
        """
        serializer = ReserveStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.reserve(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="release")
    def release(self, request, pk=None):
        """Release a reservation (makes stock available again).

        POST /api/v1/inventory/{id}/release/
        """
        serializer = ReleaseStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.release(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="transfer")
    def transfer(self, request, pk=None):
        """Transfer stock to another inventory record.

        POST /api/v1/inventory/{id}/transfer/
        """
        serializer = TransferStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            from_inv, to_inv = InventoryService.transfer(
                from_inventory_id=pk,
                to_inventory_id=serializer.validated_data["to_inventory"],
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except Inventory.DoesNotExist:
            return Response(
                {"success": False, "detail": "Destination inventory not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            "from_inventory": InventorySerializer(from_inv).data,
            "to_inventory": InventorySerializer(to_inv).data,
        })

    @action(detail=True, methods=["post"], url_path="return")
    def return_stock(self, request, pk=None):
        """Return previously issued stock.

        POST /api/v1/inventory/{id}/return/
        """
        serializer = ReturnStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.return_stock(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="adjust")
    def adjust(self, request, pk=None):
        """Manual adjustment of quantity_on_hand.

        POST /api/v1/inventory/{id}/adjust/
        """
        serializer = AdjustStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.adjust(
                inventory_id=pk,
                new_quantity=serializer.validated_data["new_quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="damage")
    def damage(self, request, pk=None):
        """Mark stock as damaged.

        POST /api/v1/inventory/{id}/damage/
        """
        serializer = DamageStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.mark_damaged(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    @action(detail=True, methods=["post"], url_path="quarantine")
    def quarantine(self, request, pk=None):
        """Quarantine stock pending inspection.

        POST /api/v1/inventory/{id}/quarantine/
        """
        serializer = QuarantineStockSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            inventory = InventoryService.quarantine(
                inventory_id=pk,
                quantity=serializer.validated_data["quantity"],
                reference_number=serializer.validated_data.get("reference_number", ""),
                notes=serializer.validated_data.get("notes", ""),
                created_by=request.user,
            )
        except InsufficientStockError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )
        except ValueError as e:
            return Response(
                {"success": False, "detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(InventorySerializer(inventory).data)

    # ----- History & Status -----

    @action(detail=True, methods=["get"], url_path="history")
    def history(self, request, pk=None):
        """Get transaction history for an inventory record.

        GET /api/v1/inventory/{id}/history/
        """
        inventory = self.get_object()
        transactions = inventory.transactions.select_related("created_by").all()
        page = self.paginate_queryset(transactions)
        if page is not None:
            serializer = InventoryTransactionSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = InventoryTransactionSerializer(transactions, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=["get"], url_path="stock-status")
    def stock_status(self, request, pk=None):
        """Get stock comparison (required vs available).

        GET /api/v1/inventory/{id}/stock-status/
        """
        inventory = self.get_object()
        status_data = InventoryService.get_stock_status(inventory)
        return Response(status_data)


class InventoryTransactionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for viewing inventory transactions (read-only)."""

    queryset = InventoryTransaction.objects.select_related(
        "inventory__spare_part", "inventory__warehouse", "created_by"
    ).all()
    serializer_class = InventoryTransactionSerializer
    search_fields = [
        "reference_number",
        "notes",
        "inventory__spare_part__part_number",
    ]
    filterset_fields = ["inventory", "transaction_type", "created_by"]
    ordering_fields = ["created_at", "transaction_type", "quantity"]
    permission_classes = [permissions.IsAuthenticated]
