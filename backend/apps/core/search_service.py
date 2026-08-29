"""
Global search service.

Searches across all major domain models and returns grouped results.
"""
from typing import Any

from django.db.models import Q, QuerySet

from apps.equipment.models import Equipment, EquipmentComponent
from apps.procurement.models import ProcurementRequest
from apps.spare_parts.models import SparePart
from apps.suppliers.models import Supplier
from apps.turbines.models import Turbine, TurbineSystem
from apps.warehouses.models import Warehouse


def _build_turbine_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search turbines by tag, name, manufacturer, serial number."""
    qs = Turbine.objects.filter(
        Q(tag_number__icontains=query)
        | Q(name__icontains=query)
        | Q(manufacturer__icontains=query)
        | Q(serial_number__icontains=query)
    )[:limit]
    return [
        {
            "type": "turbine",
            "id": str(t.id),
            "title": f"{t.tag_number} — {t.name}",
            "subtitle": f"{t.manufacturer} {t.model}".strip(),
            "detail": t.serial_number,
            "url": f"/turbines/{t.id}",
            "status": t.status,
        }
        for t in qs
    ]


def _build_system_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search turbine systems."""
    qs = TurbineSystem.objects.select_related("turbine").filter(
        Q(name__icontains=query)
        | Q(tag_number__icontains=query)
        | Q(description__icontains=query)
    )[:limit]
    return [
        {
            "type": "system",
            "id": str(s.id),
            "title": f"{s.name}",
            "subtitle": f"Turbine: {s.turbine.tag_number}",
            "detail": s.tag_number or "",
            "url": f"/turbines/{s.turbine.id}",
            "status": "active",
        }
        for s in qs
    ]


def _build_equipment_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search equipment by tag, name, manufacturer, serial number."""
    qs = Equipment.objects.select_related("system", "system__turbine").filter(
        Q(equipment_tag__icontains=query)
        | Q(name__icontains=query)
        | Q(manufacturer__icontains=query)
        | Q(serial_number__icontains=query)
        | Q(description__icontains=query)
    )[:limit]
    return [
        {
            "type": "equipment",
            "id": str(e.id),
            "title": f"{e.equipment_tag} — {e.name}",
            "subtitle": f"System: {e.system.name if e.system else '—'}",
            "detail": e.manufacturer or "",
            "url": f"/equipment/{e.id}",
            "status": "active" if e.active else "inactive",
        }
        for e in qs
    ]


def _build_component_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search equipment components."""
    qs = EquipmentComponent.objects.select_related("equipment").filter(
        Q(name__icontains=query)
        | Q(component_number__icontains=query)
        | Q(manufacturer__icontains=query)
        | Q(description__icontains=query)
    )[:limit]
    return [
        {
            "type": "component",
            "id": str(c.id),
            "title": f"{c.component_number} — {c.name}",
            "subtitle": f"Equipment: {c.equipment.equipment_tag}",
            "detail": c.manufacturer or "",
            "url": f"/equipment/{c.equipment.id}",
            "status": "active",
        }
        for c in qs
    ]


def _build_spare_part_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search spare parts by part number, description, manufacturer, OEM."""
    qs = SparePart.objects.select_related(
        "equipment", "discipline", "criticality_level"
    ).filter(
        Q(part_number__icontains=query)
        | Q(description__icontains=query)
        | Q(short_description__icontains=query)
        | Q(manufacturer__icontains=query)
        | Q(oem__icontains=query)
        | Q(manufacturer_part_number__icontains=query)
    )[:limit]
    return [
        {
            "type": "spare_part",
            "id": str(sp.id),
            "title": f"{sp.part_number} — {sp.short_description or sp.description[:50]}",
            "subtitle": f"{sp.manufacturer or ''} | {sp.discipline.name if sp.discipline else ''}",
            "detail": f"Criticality: {sp.criticality_level.name if sp.criticality_level else '—'}",
            "url": f"/spare-parts/{sp.id}",
            "status": "active" if sp.active else ("obsolete" if sp.is_obsolete else "inactive"),
        }
        for sp in qs
    ]


def _build_supplier_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search suppliers by name, code, contact person."""
    qs = Supplier.objects.filter(
        Q(name__icontains=query)
        | Q(code__icontains=query)
        | Q(contact_person__icontains=query)
    )[:limit]
    return [
        {
            "type": "supplier",
            "id": str(s.id),
            "title": f"{s.code} — {s.name}",
            "subtitle": f"Contact: {s.contact_person or '—'}",
            "detail": "",
            "url": f"/suppliers/{s.id}",
            "status": "active" if s.active else "inactive",
        }
        for s in qs
    ]


def _build_warehouse_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search warehouses."""
    qs = Warehouse.objects.filter(
        Q(name__icontains=query)
        | Q(code__icontains=query)
        | Q(description__icontains=query)
    )[:limit]
    return [
        {
            "type": "warehouse",
            "id": str(w.id),
            "title": f"{w.code} — {w.name}",
            "subtitle": w.description or "",
            "detail": "",
            "url": "/warehouses",
            "status": "active" if w.active else "inactive",
        }
        for w in qs
    ]


def _build_procurement_results(query: str, limit: int) -> list[dict[str, Any]]:
    """Search procurement requests."""
    qs = ProcurementRequest.objects.filter(
        Q(request_number__icontains=query)
        | Q(title__icontains=query)
        | Q(description__icontains=query)
    )[:limit]
    return [
        {
            "type": "procurement",
            "id": str(pr.id),
            "title": f"#{pr.request_number} — {pr.title}",
            "subtitle": f"Status: {pr.status} | Priority: {pr.priority}",
            "detail": "",
            "url": f"/procurement/{pr.id}",
            "status": pr.status,
        }
        for pr in qs
    ]


def global_search(query: str, limit_per_group: int = 5) -> dict[str, list[dict[str, Any]]]:
    """Search across all major domain models.

    Args:
        query: The search string.
        limit_per_group: Max results per entity group.

    Returns:
        Dictionary with grouped search results.
    """
    if not query or len(query.strip()) < 2:
        return {
            "turbines": [],
            "systems": [],
            "equipment": [],
            "components": [],
            "spare_parts": [],
            "suppliers": [],
            "warehouses": [],
            "procurement": [],
        }

    q = query.strip()

    return {
        "turbines": _build_turbine_results(q, limit_per_group),
        "systems": _build_system_results(q, limit_per_group),
        "equipment": _build_equipment_results(q, limit_per_group),
        "components": _build_component_results(q, limit_per_group),
        "spare_parts": _build_spare_part_results(q, limit_per_group),
        "suppliers": _build_supplier_results(q, limit_per_group),
        "warehouses": _build_warehouse_results(q, limit_per_group),
        "procurement": _build_procurement_results(q, limit_per_group),
    }


def get_total_count(results: dict[str, list[dict[str, Any]]]) -> int:
    """Count total results across all groups."""
    return sum(len(v) for v in results.values())
