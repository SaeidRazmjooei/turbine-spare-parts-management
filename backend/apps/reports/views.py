"""Reports API views.

Provides dashboard, report generation, export (CSV/Excel),
and validated Excel import endpoints.
"""
import csv
import io

from django.db.models import (
    Avg,
    BooleanField,
    Case,
    Count,
    F,
    IntegerField,
    Q,
    Sum,
    Value,
    When,
)
from django.db.models.functions import Coalesce
from django.http import HttpResponse
from rest_framework import status
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.equipment.models import Equipment, EquipmentComponent
from apps.inventory.models import Inventory, InventoryTransaction
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.repair_kits.models import RepairKit
from apps.reports.import_service import ImportService, get_import_history
from apps.reports.models import ImportHistory
from apps.reports.services import ReportsService, export_csv, export_excel
from apps.spare_parts.models import CriticalityLevel, SparePart
from apps.turbines.models import Discipline, Turbine, TurbineSystem
from apps.warehouses.models import Warehouse


class DashboardView(APIView):
    """Executive dashboard endpoint.

    GET /api/v1/reports/dashboard/

    Returns:
        - kpis: Global KPIs
        - turbine_readiness: Per-turbine spare readiness scores
        - critical_warnings: Turbines at risk due to critical spare shortages
        - chart_data: Data for dashboard visualizations
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        kpis = self._get_kpis()
        turbine_readiness = self._get_turbine_readiness()
        critical_warnings = self._get_critical_warnings(turbine_readiness)
        chart_data = self._get_chart_data()

        return Response({
            "kpis": kpis,
            "turbine_readiness": turbine_readiness,
            "critical_warnings": critical_warnings,
            "chart_data": chart_data,
        })

    def _get_kpis(self) -> dict:
        """Calculate global KPIs across all domains."""
        total_turbines = Turbine.objects.filter(is_deleted=False).count()
        total_equipment = Equipment.objects.filter(is_deleted=False, active=True).count()
        total_spare_parts = SparePart.objects.filter(is_deleted=False, active=True).count()

        # Critical spare parts
        critical_spare_parts = SparePart.objects.filter(
            is_deleted=False, active=True,
            criticality_level__score=1,
        ).count()

        # Inventory metrics
        inventory_agg = Inventory.objects.filter(
            spare_part__is_deleted=False,
            spare_part__active=True,
        ).aggregate(
            total_on_hand=Sum("quantity_on_hand"),
            total_value=Sum(F("quantity_on_hand") * F("spare_part__unit_price")),
        )

        total_inventory_value = float(inventory_agg["total_value"] or 0)
        total_on_hand = inventory_agg["total_on_hand"] or 0

        # Out of stock (inventory records with 0 available and required > 0)
        out_of_stock = Inventory.objects.filter(
            spare_part__is_deleted=False,
            spare_part__active=True,
            spare_part__required_quantity__gt=0,
            quantity_on_hand=0,
        ).values("spare_part").distinct().count()

        # Critical shortages (critical parts with 0 available)
        critical_shortages = Inventory.objects.filter(
            spare_part__is_deleted=False,
            spare_part__active=True,
            spare_part__criticality_level__score=1,
            spare_part__required_quantity__gt=0,
        ).annotate(
            available=F("quantity_on_hand") - F("reserved_quantity") - F("damaged_quantity") - F("quarantine_quantity"),
        ).filter(available__lte=0).values("spare_part").distinct().count()

        # Low stock items (available < reorder_point)
        low_stock = Inventory.objects.filter(
            spare_part__is_deleted=False,
            spare_part__active=True,
            spare_part__reorder_point__gt=0,
        ).annotate(
            available=F("quantity_on_hand") - F("reserved_quantity") - F("damaged_quantity") - F("quarantine_quantity"),
        ).filter(available__lt=F("spare_part__reorder_point")).values("spare_part").distinct().count()

        # Procurement requirements
        procurement_requirements = ProcurementRequest.objects.filter(
            is_deleted=False,
        ).exclude(
            status__in=["completed", "cancelled"],
        ).count()

        # Repair kits
        repair_kits = RepairKit.objects.filter(is_deleted=False, active=True).count()

        return {
            "total_turbines": total_turbines,
            "total_equipment": total_equipment,
            "total_spare_parts": total_spare_parts,
            "critical_spare_parts": critical_spare_parts,
            "total_inventory_value": round(total_inventory_value, 2),
            "total_on_hand": total_on_hand,
            "out_of_stock": out_of_stock,
            "critical_shortages": critical_shortages,
            "procurement_requirements": procurement_requirements,
            "repair_kits": repair_kits,
            "low_stock_items": low_stock,
        }

    def _get_turbine_readiness(self) -> list[dict]:
        """Calculate spare readiness scores per turbine.

        For each turbine, calculates:
        - overall: % of required spare parts that are available
        - mechanical, instrumentation, piping: discipline-specific readiness
        - critical_spare_readiness: % of critical spares available
        - critical_shortages: count of critical parts with 0 stock
        - status: OK, AT RISK, or CRITICAL
        """
        turbines = Turbine.objects.filter(
            is_deleted=False
        ).prefetch_related("systems", "systems__equipment", "systems__equipment__components")

        results = []

        for turbine in turbines:
            # Get all spare parts traceable to this turbine
            spare_parts = SparePart.objects.filter(
                is_deleted=False,
                active=True,
                component__equipment__system__turbine=turbine,
            ).select_related("criticality_level", "component__equipment__system__discipline")

            if not spare_parts.exists():
                results.append({
                    "id": str(turbine.id),
                    "tag_number": turbine.tag_number,
                    "name": turbine.name,
                    "status": turbine.status,
                    "overall": 100,
                    "mechanical": 100,
                    "instrumentation": 100,
                    "piping": 100,
                    "critical_spare_readiness": 100,
                    "critical_shortages": 0,
                    "readiness_status": "ok",
                })
                continue

            # Get inventory for all these spare parts
            part_ids = list(spare_parts.values_list("id", flat=True))
            inventory_map = {}
            for inv in Inventory.objects.filter(
                spare_part_id__in=part_ids,
            ).values("spare_part_id").annotate(
                total_available=Sum(
                    F("quantity_on_hand") - F("reserved_quantity") - F("damaged_quantity") - F("quarantine_quantity")
                ),
            ):
                inventory_map[inv["spare_part_id"]] = inv["total_available"] or 0

            # Calculate overall readiness
            total_required = 0
            total_available = 0
            for sp in spare_parts:
                req = sp.required_quantity
                avail = inventory_map.get(sp.id, 0)
                total_required += req
                total_available += min(avail, req)

            overall = round((total_available / total_required * 100) if total_required > 0 else 100, 1)

            # Discipline-specific readiness
            discipline_scores = {}
            for sp in spare_parts:
                disc = sp.component.equipment.system.discipline
                disc_name = disc.name if disc else "Other"
                if disc_name not in discipline_scores:
                    discipline_scores[disc_name] = {"required": 0, "available": 0}
                req = sp.required_quantity
                avail = inventory_map.get(sp.id, 0)
                discipline_scores[disc_name]["required"] += req
                discipline_scores[disc_name]["available"] += min(avail, req)

            def calc_score(data: dict) -> float:
                if data["required"] == 0:
                    return 100
                return round(data["available"] / data["required"] * 100, 1)

            mechanical = 100
            instrumentation = 100
            piping = 100
            for disc_name, data in discipline_scores.items():
                score = calc_score(data)
                dl = disc_name.lower()
                if "mechanical" in dl:
                    mechanical = score
                elif "instrument" in dl:
                    instrumentation = score
                elif "piping" in dl or "pipe" in dl:
                    piping = score

            # Critical spare readiness
            critical_parts = spare_parts.filter(criticality_level__score=1)
            critical_required = 0
            critical_available = 0
            critical_shortages = 0
            for sp in critical_parts:
                req = sp.required_quantity
                avail = inventory_map.get(sp.id, 0)
                critical_required += req
                critical_available += min(avail, req)
                if avail == 0 and req > 0:
                    critical_shortages += 1

            critical_readiness = round(
                (critical_available / critical_required * 100) if critical_required > 0 else 100, 1
            )

            # Determine status
            if critical_shortages > 0:
                readiness_status = "critical"
            elif overall < 70:
                readiness_status = "at_risk"
            elif overall < 90:
                readiness_status = "warning"
            else:
                readiness_status = "ok"

            results.append({
                "id": str(turbine.id),
                "tag_number": turbine.tag_number,
                "name": turbine.name,
                "status": turbine.status,
                "overall": overall,
                "mechanical": mechanical,
                "instrumentation": instrumentation,
                "piping": piping,
                "critical_spare_readiness": critical_readiness,
                "critical_shortages": critical_shortages,
                "readiness_status": readiness_status,
            })

        return results

    def _get_critical_warnings(self, turbine_readiness: list[dict]) -> list[dict]:
        """Extract turbines with critical spare shortages."""
        return [
            {
                "id": t["id"],
                "tag_number": t["tag_number"],
                "name": t["name"],
                "critical_shortages": t["critical_shortages"],
                "critical_spare_readiness": t["critical_spare_readiness"],
            }
            for t in turbine_readiness
            if t["critical_shortages"] > 0
        ]

    def _get_chart_data(self) -> dict:
        """Generate data for dashboard charts."""
        # Spare parts by discipline
        spare_by_discipline = (
            SparePart.objects.filter(is_deleted=False, active=True)
            .values("discipline__name")
            .annotate(count=Count("id"))
            .order_by("-count")
        )

        # Criticality distribution
        criticality_dist = (
            SparePart.objects.filter(is_deleted=False, active=True)
            .values("criticality_level__name", "criticality_level__score")
            .annotate(count=Count("id"))
            .order_by("criticality_level__score")
        )

        # Stock availability summary
        stock_agg = Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
        ).aggregate(
            total_on_hand=Sum("quantity_on_hand"),
            total_reserved=Sum("reserved_quantity"),
            total_damaged=Sum("damaged_quantity"),
            total_quarantine=Sum("quarantine_quantity"),
        )

        # Inventory value by warehouse
        inventory_value_by_warehouse = (
            Inventory.objects.filter(
                spare_part__is_deleted=False, spare_part__active=True,
            )
            .values("warehouse__code")
            .annotate(
                value=Sum(F("quantity_on_hand") * F("spare_part__unit_price")),
                count=Count("id"),
            )
            .order_by("-value")
        )

        # Procurement by status
        procurement_by_status = (
            ProcurementRequest.objects.filter(is_deleted=False)
            .values("status")
            .annotate(count=Count("id"))
            .order_by("status")
        )

        return {
            "spare_parts_by_discipline": [
                {"label": item["discipline__name"] or "Unassigned", "value": item["count"]}
                for item in spare_by_discipline
            ],
            "criticality_distribution": [
                {"label": item["criticality_level__name"] or "Unclassified", "value": item["count"]}
                for item in criticality_dist
            ],
            "stock_availability": {
                "on_hand": stock_agg["total_on_hand"] or 0,
                "reserved": stock_agg["total_reserved"] or 0,
                "damaged": stock_agg["total_damaged"] or 0,
                "quarantine": stock_agg["total_quarantine"] or 0,
            },
            "inventory_value_by_warehouse": [
                {"label": item["warehouse__code"] or "Unknown", "value": round(float(item["value"] or 0), 2), "count": item["count"]}
                for item in inventory_value_by_warehouse
            ],
            "procurement_by_status": [
                {"label": item["status"].replace("_", " ").title(), "value": item["count"]}
                for item in procurement_by_status
            ],
        }


class ReportListView(APIView):
    """List available report types.

    GET /api/v1/reports/list/
    """

    permission_classes = [IsAuthenticated]

    REPORT_TYPES = [
        {"key": "spare_parts_availability", "title": "Spare Parts Availability", "category": "spare_parts"},
        {"key": "critical_spare_parts", "title": "Critical Spare Parts", "category": "spare_parts"},
        {"key": "inventory_shortage", "title": "Inventory Shortage", "category": "inventory"},
        {"key": "low_stock", "title": "Low Stock Items", "category": "inventory"},
        {"key": "inventory_valuation", "title": "Inventory Valuation", "category": "inventory"},
        {"key": "warehouse_inventory", "title": "Warehouse Inventory", "category": "warehouse"},
        {"key": "procurement_requirements", "title": "Procurement Requirements", "category": "procurement"},
        {"key": "turbine_spare_readiness", "title": "Turbine Spare Readiness", "category": "assets"},
        {"key": "repair_kit_availability", "title": "Repair Kit Availability", "category": "repair_kits"},
        {"key": "long_lead_time", "title": "Long Lead-Time Spare Parts", "category": "procurement"},
    ]

    def get(self, request):
        return Response({"reports": self.REPORT_TYPES})


class ReportGenerateView(APIView):
    """Generate a report by type.

    GET /api/v1/reports/generate/?type=<report_type>&format=csv|excel|json
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        report_type = request.query_params.get("type", "")
        export_format = request.query_params.get("format", "json")

        if not report_type:
            return Response(
                {"detail": "Report type is required. Use ?type=<report_type>"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        params = dict(request.query_params)
        report_data = ReportsService.generate_report(report_type, params)

        if "error" in report_data:
            return Response(report_data, status=status.HTTP_400_BAD_REQUEST)

        if export_format == "csv":
            csv_content = export_csv(report_data)
            response = HttpResponse(csv_content, content_type="text/csv")
            response["Content-Disposition"] = f'attachment; filename="{report_type}.csv"'
            return response

        if export_format == "excel":
            excel_bytes = export_excel(report_data)
            response = HttpResponse(
                excel_bytes,
                content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )
            response["Content-Disposition"] = f'attachment; filename="{report_type}.xlsx"'
            return response

        return Response(report_data)


class ImportSparePartsView(APIView):
    """Upload and validate an Excel file for spare parts import.

    POST /api/v1/reports/import/spare-parts/

    Accepts multipart/form-data with a file field 'file'.
    Returns validation results without committing data.
    """

    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def post(self, request):
        uploaded = request.FILES.get("file")
        if not uploaded:
            return Response(
                {"detail": "No file uploaded. Send as multipart form with 'file' field."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Validate file type
        if not uploaded.name.endswith((".xlsx", ".xls")):
            return Response(
                {"detail": "Only .xlsx and .xls files are supported."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        file_content = uploaded.read()
        history = ImportService.validate_spare_parts_import(
            file_content, uploaded.name, user=request.user
        )

        return Response({
            "id": str(history.id),
            "status": history.status,
            "filename": history.filename,
            "total_rows": history.total_rows,
            "valid_rows": history.valid_rows,
            "invalid_rows": history.invalid_rows,
            "validation_errors": history.validation_errors,
            "error_log": history.error_log,
        })


class ImportConfirmView(APIView):
    """Confirm and execute a previously validated import.

    POST /api/v1/reports/import/confirm/
    Body: { "history_id": "<uuid>", "allow_partial": true }
    """

    permission_classes = [IsAuthenticated]

    def post(self, request):
        history_id = request.data.get("history_id")
        allow_partial = request.data.get("allow_partial", False)

        if not history_id:
            return Response(
                {"detail": "history_id is required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            history = ImportService.import_spare_parts(history_id, allow_partial)
        except ImportHistory.DoesNotExist:
            return Response(
                {"detail": "Import history not found."},
                status=status.HTTP_404_NOT_FOUND,
            )
        except ValueError as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({
            "id": str(history.id),
            "status": history.status,
            "imported_rows": history.imported_rows,
            "skipped_rows": history.skipped_rows,
        })


class ImportHistoryView(APIView):
    """List import history records.

    GET /api/v1/reports/import/history/
    """

    permission_classes = [IsAuthenticated]

    def get(self, request):
        import_type = request.query_params.get("type")
        history_qs = get_import_history(user=None, import_type=import_type)

        history_list = []
        for h in history_qs[:50]:
            history_list.append({
                "id": str(h.id),
                "filename": h.filename,
                "import_type": h.import_type,
                "status": h.status,
                "total_rows": h.total_rows,
                "valid_rows": h.valid_rows,
                "invalid_rows": h.invalid_rows,
                "imported_rows": h.imported_rows,
                "skipped_rows": h.skipped_rows,
                "created_at": h.created_at.isoformat() if h.created_at else None,
                "imported_by": h.imported_by.get_full_name() if h.imported_by else None,
            })

        return Response({"history": history_list})
