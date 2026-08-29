"""Reports service layer.

Provides 10 report types with filtering support and export generation.
All calculations are server-side for consistency and performance.
"""
import csv
import io
from datetime import date, timedelta
from decimal import Decimal

from django.db.models import F, Q, Sum, Count, Value
from django.db.models.functions import Coalesce
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from apps.equipment.models import Equipment, EquipmentComponent
from apps.inventory.models import Inventory, InventoryTransaction
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.repair_kits.models import RepairKit, RepairKitItem
from apps.spare_parts.models import CriticalityLevel, SparePart
from apps.suppliers.models import Supplier
from apps.turbines.models import Discipline, Turbine, TurbineSystem
from apps.warehouses.models import Warehouse


class ReportFilter:
    """Applies common filters to a queryset."""

    def __init__(self, params: dict):
        self.params = params

    def apply(self, qs, model=None):
        """Apply filters based on query parameters."""
        turbine = self.params.get("turbine")
        discipline = self.params.get("discipline")
        equipment = self.params.get("equipment")
        criticality = self.params.get("criticality")
        warehouse = self.params.get("warehouse")
        supplier = self.params.get("supplier")
        stock_status = self.params.get("stock_status")

        if turbine and hasattr(qs.model, "component__equipment__system__turbine") or (
            model and hasattr(model, "component")
        ):
            # For spare parts, filter through component chain
            if hasattr(qs.model, "component") or (model and model.__name__ == "SparePart"):
                qs = qs.filter(component__equipment__system__turbine_id=turbine)

        if discipline and hasattr(qs.model, "component") or (
            model and model.__name__ == "SparePart"
        ):
            if hasattr(qs.model, "component") or (model and model.__name__ == "SparePart"):
                qs = qs.filter(component__equipment__system__discipline_id=discipline)

        if equipment and hasattr(qs.model, "component") or (
            model and model.__name__ == "SparePart"
        ):
            if hasattr(qs.model, "component") or (model and model.__name__ == "SparePart"):
                qs = qs.filter(component__equipment_id=equipment)

        if criticality and hasattr(qs.model, "criticality_level"):
            qs = qs.filter(criticality_level_id=criticality)

        if warehouse and hasattr(qs.model, "warehouse"):
            qs = qs.filter(warehouse_id=warehouse)

        if supplier and hasattr(qs.model, "preferred_supplier"):
            qs = qs.filter(preferred_supplier_id=supplier)

        return qs


class ReportsService:
    """Service class for generating all report types."""

    @staticmethod
    def spare_parts_availability(params: dict) -> dict:
        """Report 1: Spare Parts Availability.

        Shows all spare parts with their required quantity, available quantity,
        and shortage status.
        """
        spare_parts = SparePart.objects.filter(
            is_deleted=False, active=True,
        ).select_related(
            "criticality_level", "component__equipment__system__turbine",
            "component__equipment__system__discipline",
        )

        # Get inventory aggregates per spare part
        inventory_agg = {}
        for inv in Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
        ).values("spare_part_id").annotate(
            total_on_hand=Sum("quantity_on_hand"),
            total_reserved=Sum("reserved_quantity"),
            total_damaged=Sum("damaged_quantity"),
            total_quarantine=Sum("quarantine_quantity"),
        ):
            pid = inv["spare_part_id"]
            on_hand = inv["total_on_hand"] or 0
            reserved = inv["total_reserved"] or 0
            damaged = inv["total_damaged"] or 0
            quarantine = inv["total_quarantine"] or 0
            available = on_hand - reserved - damaged - quarantine
            inventory_agg[pid] = {
                "on_hand": on_hand, "reserved": reserved,
                "damaged": damaged, "quarantine": quarantine,
                "available": available,
            }

        rows = []
        for sp in spare_parts:
            inv = inventory_agg.get(sp.id, {"on_hand": 0, "available": 0})
            shortage = max(0, sp.required_quantity - inv["available"])
            rows.append({
                "part_number": sp.part_number,
                "description": sp.short_description or sp.description[:100],
                "manufacturer": sp.manufacturer,
                "criticality": sp.criticality_level.name if sp.criticality_level else "—",
                "turbine": sp.component.equipment.system.turbine.tag_number if sp.component and sp.component.equipment and sp.component.equipment.system and sp.component.equipment.system.turbine else "—",
                "discipline": sp.component.equipment.system.discipline.name if sp.component and sp.component.equipment and sp.component.equipment.system and sp.component.equipment.system.discipline else "—",
                "required": sp.required_quantity,
                "on_hand": inv["on_hand"],
                "available": inv["available"],
                "shortage": shortage,
                "status": "Out of Stock" if inv["available"] == 0 else "Shortage" if shortage > 0 else "Available",
            })

        return {"title": "Spare Parts Availability", "headers": [
            "Part Number", "Description", "Manufacturer", "Criticality",
            "Turbine", "Discipline", "Required", "On Hand", "Available", "Shortage", "Status",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def critical_spare_parts(params: dict) -> dict:
        """Report 2: Critical Spare Parts."""
        parts = SparePart.objects.filter(
            is_deleted=False, active=True, criticality_level__score=1,
        ).select_related("criticality_level", "component__equipment__system__turbine")

        inventory_agg = {}
        for inv in Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
            spare_part__criticality_level__score=1,
        ).values("spare_part_id").annotate(
            total=Sum(F("quantity_on_hand") - F("reserved_quantity") - F("damaged_quantity") - F("quarantine_quantity")),
        ):
            inventory_agg[inv["spare_part_id"]] = inv["total"] or 0

        rows = []
        for sp in parts:
            avail = inventory_agg.get(sp.id, 0)
            rows.append({
                "part_number": sp.part_number,
                "description": sp.short_description or sp.description[:100],
                "manufacturer": sp.manufacturer,
                "turbine": sp.component.equipment.system.turbine.tag_number if sp.component and sp.component.equipment and sp.component.equipment.system and sp.component.equipment.system.turbine else "—",
                "required": sp.required_quantity,
                "available": avail,
                "shortage": max(0, sp.required_quantity - avail),
                "shutdown_impact": sp.shutdown_impact.replace("_", " ").title(),
                "lead_time_days": sp.lead_time_days,
                "status": "CRITICAL" if avail == 0 else "SHORTAGE" if avail < sp.required_quantity else "OK",
            })

        return {"title": "Critical Spare Parts", "headers": [
            "Part Number", "Description", "Manufacturer", "Turbine",
            "Required", "Available", "Shortage", "Shutdown Impact", "Lead Time", "Status",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def inventory_shortage(params: dict) -> dict:
        """Report 3: Inventory Shortage."""
        inventory = Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
        ).select_related("spare_part", "warehouse")

        rows = []
        for inv in inventory:
            available = inv.available_quantity
            required = inv.spare_part.required_quantity
            shortage = max(0, required - available)
            if shortage > 0:
                rows.append({
                    "part_number": inv.spare_part.part_number,
                    "description": inv.spare_part.short_description,
                    "warehouse": inv.warehouse.code,
                    "required": required,
                    "on_hand": inv.quantity_on_hand,
                    "available": available,
                    "shortage": shortage,
                    "criticality": inv.spare_part.criticality_level.name if inv.spare_part.criticality_level else "—",
                })

        return {"title": "Inventory Shortage", "headers": [
            "Part Number", "Description", "Warehouse", "Required",
            "On Hand", "Available", "Shortage", "Criticality",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def procurement_requirements(params: dict) -> dict:
        """Report 4: Procurement Requirements."""
        requests = ProcurementRequest.objects.filter(
            is_deleted=False,
        ).exclude(status__in=["completed", "cancelled"]).select_related("requested_by")

        rows = []
        for req in requests:
            rows.append({
                "request_number": req.request_number,
                "title": req.title,
                "status": req.status.replace("_", " ").title(),
                "priority": dict(ProcurementRequest.PRIORITY_CHOICES).get(req.priority, "—") if hasattr(ProcurementRequest, "PRIORITY_CHOICES") else str(req.priority),
                "items": req.item_count,
                "total_shortage": req.total_shortage,
                "estimated_cost": float(req.total_estimated_cost),
                "needed_by": str(req.needed_by_date) if req.needed_by_date else "—",
                "requested_by": req.requested_by.get_full_name() if req.requested_by else "—",
            })

        return {"title": "Procurement Requirements", "headers": [
            "Request #", "Title", "Status", "Priority", "Items",
            "Total Shortage", "Est. Cost", "Needed By", "Requested By",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def turbine_spare_readiness(params: dict) -> dict:
        """Report 5: Turbine Spare Readiness."""
        turbines = Turbine.objects.filter(is_deleted=False)

        rows = []
        for turbine in turbines:
            spare_parts = SparePart.objects.filter(
                is_deleted=False, active=True,
                component__equipment__system__turbine=turbine,
            )
            part_ids = list(spare_parts.values_list("id", flat=True))
            inv_map = {}
            for inv in Inventory.objects.filter(spare_part_id__in=part_ids).values("spare_part_id").annotate(
                total=Sum(F("quantity_on_hand") - F("reserved_quantity") - F("damaged_quantity") - F("quarantine_quantity")),
            ):
                inv_map[inv["spare_part_id"]] = inv["total"] or 0

            total_req = sum(sp.required_quantity for sp in spare_parts)
            total_avail = sum(min(inv_map.get(sp.id, 0), sp.required_quantity) for sp in spare_parts)
            overall = round((total_avail / total_req * 100) if total_req > 0 else 100, 1)

            crit_parts = spare_parts.filter(criticality_level__score=1)
            crit_shortages = sum(1 for sp in crit_parts if inv_map.get(sp.id, 0) == 0 and sp.required_quantity > 0)

            rows.append({
                "tag_number": turbine.tag_number,
                "name": turbine.name,
                "status": turbine.status,
                "total_parts": spare_parts.count(),
                "required": total_req,
                "available": total_avail,
                "readiness_pct": overall,
                "critical_shortages": crit_shortages,
                "status_label": "CRITICAL" if crit_shortages > 0 else "AT RISK" if overall < 70 else "OK",
            })

        return {"title": "Turbine Spare Readiness", "headers": [
            "Tag", "Name", "Status", "Total Parts", "Required",
            "Available", "Readiness %", "Critical Shortages", "Status",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def repair_kit_availability(params: dict) -> dict:
        """Report 6: Repair Kit Availability."""
        from apps.repair_kits.services import RepairKitService

        kits = RepairKit.objects.filter(is_deleted=False, active=True).prefetch_related("kit_items__spare_part")

        rows = []
        for kit in kits:
            result = RepairKitService.check_availability(kit)
            rows.append({
                "part_number": kit.part_number,
                "name": kit.name,
                "kit_type": kit.get_kit_type_display(),
                "total_required": result.total_parts_required,
                "total_available": result.total_parts_available,
                "shortage": result.total_shortage,
                "status": result.status.replace("_", " ").title(),
            })

        return {"title": "Repair Kit Availability", "headers": [
            "Kit Number", "Name", "Type", "Required", "Available", "Shortage", "Status",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def low_stock(params: dict) -> dict:
        """Report 7: Low Stock Items."""
        inventory = Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
            spare_part__reorder_point__gt=0,
        ).select_related("spare_part", "warehouse")

        rows = []
        for inv in inventory:
            available = inv.available_quantity
            reorder = inv.spare_part.reorder_point
            if available < reorder:
                rows.append({
                    "part_number": inv.spare_part.part_number,
                    "description": inv.spare_part.short_description,
                    "warehouse": inv.warehouse.code,
                    "on_hand": inv.quantity_on_hand,
                    "available": available,
                    "reorder_point": reorder,
                    "minimum_stock": inv.spare_part.minimum_stock,
                    "shortage": max(0, inv.spare_part.minimum_stock - available),
                    "criticality": inv.spare_part.criticality_level.name if inv.spare_part.criticality_level else "—",
                })

        return {"title": "Low Stock Items", "headers": [
            "Part Number", "Description", "Warehouse", "On Hand", "Available",
            "Reorder Point", "Min Stock", "Shortage", "Criticality",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def inventory_valuation(params: dict) -> dict:
        """Report 8: Inventory Valuation."""
        inventory = Inventory.objects.filter(
            spare_part__is_deleted=False, spare_part__active=True,
        ).select_related("spare_part", "warehouse")

        warehouse_totals: dict[str, dict] = {}
        rows = []
        total_value = Decimal("0")

        for inv in inventory:
            value = Decimal(str(inv.quantity_on_hand)) * inv.spare_part.unit_price
            total_value += value
            wc = inv.warehouse.code
            if wc not in warehouse_totals:
                warehouse_totals[wc] = {"value": Decimal("0"), "count": 0, "qty": 0}
            warehouse_totals[wc]["value"] += value
            warehouse_totals[wc]["count"] += 1
            warehouse_totals[wc]["qty"] += inv.quantity_on_hand

            rows.append({
                "part_number": inv.spare_part.part_number,
                "description": inv.spare_part.short_description,
                "warehouse": inv.warehouse.code,
                "quantity": inv.quantity_on_hand,
                "unit_price": float(inv.spare_part.unit_price),
                "total_value": float(value),
                "currency": inv.spare_part.currency,
            })

        return {
            "title": "Inventory Valuation",
            "headers": ["Part Number", "Description", "Warehouse", "Qty", "Unit Price", "Total Value", "Currency"],
            "rows": rows,
            "count": len(rows),
            "summary": {
                "total_value": float(total_value),
                "by_warehouse": [
                    {"warehouse": k, "value": float(v["value"]), "count": v["count"], "qty": v["qty"]}
                    for k, v in sorted(warehouse_totals.items(), key=lambda x: -x[1]["value"])
                ],
            },
        }

    @staticmethod
    def warehouse_inventory(params: dict) -> dict:
        """Report 9: Warehouse Inventory."""
        warehouses = Warehouse.objects.filter(is_deleted=False)

        rows = []
        for wh in warehouses:
            inv_records = Inventory.objects.filter(warehouse=wh, spare_part__is_deleted=False, spare_part__active=True)
            total_qty = inv_records.aggregate(total=Sum("quantity_on_hand"))["total"] or 0
            total_value = inv_records.aggregate(
                total=Sum(F("quantity_on_hand") * F("spare_part__unit_price")),
            )["total"] or 0
            parts_count = inv_records.values("spare_part").distinct().count()

            rows.append({
                "warehouse_code": wh.code,
                "warehouse_name": wh.name,
                "total_parts": parts_count,
                "total_quantity": total_qty,
                "total_value": float(total_value),
            })

        return {"title": "Warehouse Inventory", "headers": [
            "Code", "Name", "Total Parts", "Total Quantity", "Total Value",
        ], "rows": rows, "count": len(rows)}

    @staticmethod
    def long_lead_time(params: dict) -> dict:
        """Report 10: Long Lead-Time Spare Parts."""
        parts = SparePart.objects.filter(
            is_deleted=False, active=True, lead_time_days__gte=30,
        ).select_related("criticality_level", "preferred_supplier")

        rows = []
        for sp in parts:
            rows.append({
                "part_number": sp.part_number,
                "description": sp.short_description,
                "manufacturer": sp.manufacturer,
                "criticality": sp.criticality_level.name if sp.criticality_level else "—",
                "lead_time_days": sp.lead_time_days,
                "supplier": sp.preferred_supplier.name if sp.preferred_supplier else "—",
                "unit_price": float(sp.unit_price),
                "required": sp.required_quantity,
            })

        return {"title": "Long Lead-Time Spare Parts", "headers": [
            "Part Number", "Description", "Manufacturer", "Criticality",
            "Lead Time (days)", "Supplier", "Unit Price", "Required",
        ], "rows": rows, "count": len(rows)}

    @classmethod
    def generate_report(cls, report_type: str, params: dict) -> dict:
        """Generate a report by type with optional filters."""
        methods = {
            "spare_parts_availability": cls.spare_parts_availability,
            "critical_spare_parts": cls.critical_spare_parts,
            "inventory_shortage": cls.inventory_shortage,
            "procurement_requirements": cls.procurement_requirements,
            "turbine_spare_readiness": cls.turbine_spare_readiness,
            "repair_kit_availability": cls.repair_kit_availability,
            "low_stock": cls.low_stock,
            "inventory_valuation": cls.inventory_valuation,
            "warehouse_inventory": cls.warehouse_inventory,
            "long_lead_time": cls.long_lead_time,
        }
        method = methods.get(report_type)
        if not method:
            return {"error": f"Unknown report type: {report_type}"}
        return method(params)


def export_csv(report_data: dict) -> str:
    """Export report data as CSV string."""
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(report_data.get("headers", []))
    for row in report_data.get("rows", []):
        writer.writerow([row.get(h.lower().replace(" ", "_").replace("(%)", "").replace("(days)", "").replace("%", ""), "") for h in report_data["headers"]])
    return output.getvalue()


def export_excel(report_data: dict) -> bytes:
    """Export report data as Excel workbook bytes."""
    wb = Workbook()
    ws = wb.active
    ws.title = report_data.get("title", "Report")[:31]

    # Header style
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    header_align = Alignment(horizontal="center", wrap_text=True)
    thin_border = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    headers = report_data.get("headers", [])
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_align
        cell.border = thin_border

    # Data rows
    for row_idx, row_data in enumerate(report_data.get("rows", []), 2):
        for col, header in enumerate(headers, 1):
            key = header.lower().replace(" ", "_").replace("(%)", "").replace("(days)", "").replace("%", "")
            value = row_data.get(key, "")
            cell = ws.cell(row=row_idx, column=col, value=value)
            cell.border = thin_border
            cell.alignment = Alignment(wrap_text=True)

            # Color-code status cells
            if key == "status" and isinstance(value, str):
                if "CRITICAL" in value or "Out of Stock" in value:
                    cell.fill = PatternFill(start_color="FEE2E2", end_color="FEE2E2", fill_type="solid")
                elif "SHORTAGE" in value or "Partial" in value:
                    cell.fill = PatternFill(start_color="FEF3C7", end_color="FEF3C7", fill_type="solid")
                elif value == "OK" or value == "Available":
                    cell.fill = PatternFill(start_color="D1FAE5", end_color="D1FAE5", fill_type="solid")

    # Auto-width columns
    for col in range(1, len(headers) + 1):
        max_length = max(
            len(str(ws.cell(row=r, column=col).value or ""))
            for r in range(1, min(ws.max_row + 1, 100))
        )
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = min(max_length + 2, 40)

    # Title row
    ws.insert_rows(1)
    ws.cell(row=1, column=1, value=report_data.get("title", "Report"))
    ws.cell(row=1, column=1).font = Font(bold=True, size=14)

    output = io.BytesIO()
    wb.save(output)
    return output.getvalue()
