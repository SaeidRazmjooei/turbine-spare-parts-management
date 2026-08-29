"""Tests for the spare_parts app — model + API."""
import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.test import APIClient

from apps.equipment.factories import EquipmentComponentFactory, EquipmentFactory
from apps.spare_parts.factories import (
    CriticalityLevelFactory,
    SparePartAlternativeFactory,
    SparePartFactory,
)
from apps.spare_parts.models import (
    CriticalityLevel,
    SparePart,
    SparePartAlternative,
)
from apps.turbines.factories import TurbineFactory, TurbineSystemFactory

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def api_client():
    """Return an unauthenticated DRF APIClient."""
    return APIClient()


@pytest.fixture
def auth_client(db):
    """Return an authenticated DRF APIClient."""
    user = User.objects.create_user(username="testuser", password="Test@123456")
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def hierarchy(db):
    """Create a full turbine→system→equipment→component hierarchy."""
    turbine = TurbineFactory(tag_number="GT-101", name="Gas Turbine 1")
    system = TurbineSystemFactory(turbine=turbine, name="Compressor System")
    equipment = EquipmentFactory(system=system, equipment_tag="P-101", name="Main Pump")
    component = EquipmentComponentFactory(
        equipment=equipment, component_number="BRG-001", name="Pump Bearing"
    )
    return {
        "turbine": turbine,
        "system": system,
        "equipment": equipment,
        "component": component,
    }


@pytest.fixture
def spare_part(db, hierarchy):
    """Create a spare part linked to the hierarchy."""
    return SparePartFactory(
        part_number="BRG-001",
        short_description="Main Bearing",
        manufacturer="SKF",
        component=hierarchy["component"],
    )


@pytest.fixture
def criticality_level(db):
    """Create a criticality level."""
    return CriticalityLevelFactory(name="Critical", code="CRIT", score=1)


# ---------------------------------------------------------------------------
# Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePart:
    """Tests for SparePart model."""

    def test_create_spare_part(self):
        part = SparePartFactory()
        assert part.pk is not None
        assert part.part_number

    def test_spare_part_identification(self):
        part = SparePartFactory(
            part_number="BRG-001",
            manufacturer="SKF",
            oem="SKF",
            manufacturer_part_number="SKF-6310",
            unit="ea",
        )
        assert part.part_number == "BRG-001"
        assert part.manufacturer == "SKF"

    def test_spare_part_stock_requirements(self):
        part = SparePartFactory(
            required_quantity=10, minimum_stock=5, maximum_stock=20,
            safety_stock=3, reorder_point=7,
        )
        assert part.required_quantity == 10
        assert part.maximum_stock == 20

    def test_spare_part_procurement(self):
        part = SparePartFactory(lead_time_days=14, unit_price=1500.00, currency="USD")
        assert part.lead_time_days == 14
        assert part.unit_price == 1500.00

    def test_spare_part_criticality(self, criticality_level):
        part = SparePartFactory(criticality_level=criticality_level)
        assert part.criticality_level == criticality_level

    def test_spare_part_repairable(self):
        part = SparePartFactory(repairable=True, replacement_strategy="refurbish")
        assert part.repairable is True
        assert part.replacement_strategy == "refurbish"

    def test_spare_part_status_flags(self):
        part = SparePartFactory(active=True, obsolete=False, discontinued=False)
        assert part.active is True
        assert part.obsolete is False

    def test_spare_part_str(self):
        part = SparePartFactory(part_number="BRG-001", short_description="Bearing")
        assert "BRG-001" in str(part)


@pytest.mark.django_db
class TestCriticalityLevel:
    """Tests for CriticalityLevel model."""

    def test_create_level(self):
        level = CriticalityLevelFactory(name="Critical", code="CRIT", score=1)
        assert level.pk is not None
        assert level.score == 1

    def test_levels_ordered_by_score(self):
        CriticalityLevelFactory(name="Low", code="LOW", score=4)
        CriticalityLevelFactory(name="High", code="HIGH", score=2)
        CriticalityLevelFactory(name="Critical", code="CRIT", score=1)
        scores = list(CriticalityLevel.objects.values_list("score", flat=True))
        assert scores == [1, 2, 4]

    def test_unique_code(self):
        CriticalityLevelFactory(code="CRIT")
        with pytest.raises(Exception):
            CriticalityLevelFactory(code="CRIT")


@pytest.mark.django_db
class TestSparePartAlternative:
    """Tests for SparePartAlternative model."""

    def test_create_alternative(self):
        alt = SparePartAlternativeFactory()
        assert alt.pk is not None
        assert alt.original_part != alt.alternative_part

    def test_alternative_not_approved_by_default(self):
        alt = SparePartAlternativeFactory()
        assert alt.approved is False

    def test_no_self_reference(self):
        part = SparePartFactory()
        alt = SparePartAlternativeFactory.build(
            original_part=part, alternative_part=part
        )
        with pytest.raises(ValidationError):
            alt.clean()

    def test_str(self):
        original = SparePartFactory(part_number="BRG-001")
        alternative = SparePartFactory(part_number="XYZ-001")
        alt = SparePartAlternativeFactory(
            original_part=original, alternative_part=alternative
        )
        assert "BRG-001" in str(alt)
        assert "XYZ-001" in str(alt)


# ---------------------------------------------------------------------------
# SparePart API — CRUD Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartAPI:
    """Tests for SparePart REST API endpoints."""

    def test_list_spare_parts(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_spare_part(self, auth_client, hierarchy):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {
                "part_number": "SEAL-001",
                "short_description": "Mechanical Seal",
                "manufacturer": "John Crane",
                "component": hierarchy["component"].id,
                "required_quantity": 2,
                "minimum_stock": 1,
                "maximum_stock": 5,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["part_number"] == "SEAL-001"

    def test_retrieve_spare_part(self, auth_client, spare_part):
        resp = auth_client.get(f"/api/v1/spare-parts/{spare_part.id}/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["part_number"] == "BRG-001"
        assert "alternatives" in resp.data
        assert "equipment_tag" in resp.data

    def test_update_spare_part(self, auth_client, spare_part):
        resp = auth_client.patch(
            f"/api/v1/spare-parts/{spare_part.id}/",
            {"short_description": "Updated Bearing"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["short_description"] == "Updated Bearing"

    def test_delete_spare_part(self, auth_client, spare_part):
        resp = auth_client.delete(f"/api/v1/spare-parts/{spare_part.id}/")
        assert resp.status_code == status.HTTP_204_NO_CONTENT

    def test_unauthenticated_list(self, api_client, spare_part):
        resp = api_client.get("/api/v1/spare-parts/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# SparePart API — Deactivation / Obsolete
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartStatusActions:
    """Tests for deactivate and mark-obsolete actions."""

    def test_deactivate(self, auth_client, spare_part):
        resp = auth_client.post(f"/api/v1/spare-parts/{spare_part.id}/deactivate/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["active"] is False

    def test_mark_obsolete(self, auth_client, spare_part):
        resp = auth_client.post(f"/api/v1/spare-parts/{spare_part.id}/mark-obsolete/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["obsolete"] is True
        assert resp.data["active"] is False


# ---------------------------------------------------------------------------
# SparePart API — Validation Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartValidation:
    """Tests for SparePart API validation."""

    def test_duplicate_part_number(self, auth_client, spare_part):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {
                "part_number": "BRG-001",
                "short_description": "Dup",
                "manufacturer": "SKF",
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_missing_part_number(self, auth_client):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {"short_description": "No part number"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_min_exceeds_max_stock(self, auth_client):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {
                "part_number": "BAD-001",
                "minimum_stock": 20,
                "maximum_stock": 10,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_safety_exceeds_max_stock(self, auth_client):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {
                "part_number": "BAD-002",
                "safety_stock": 100,
                "maximum_stock": 10,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_reorder_exceeds_max_stock(self, auth_client):
        resp = auth_client.post(
            "/api/v1/spare-parts/",
            {
                "part_number": "BAD-003",
                "reorder_point": 100,
                "maximum_stock": 10,
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# SparePart API — Search & Filter Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartSearchFilter:
    """Tests for SparePart search and filtering."""

    def test_search_by_part_number(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/?search=BRG-001")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_search_by_manufacturer(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/?search=SKF")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_active(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/?active=true")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_repairable(self, auth_client):
        SparePartFactory(repairable=True)
        SparePartFactory(repairable=False)
        resp = auth_client.get("/api/v1/spare-parts/?repairable=true")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_manufacturer_param(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/?manufacturer=SKF")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_oem_param(self, auth_client, spare_part):
        resp = auth_client.get("/api/v1/spare-parts/?oem=SKF")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_turbine(self, auth_client, spare_part, hierarchy):
        resp = auth_client.get(
            f"/api/v1/spare-parts/?turbine={hierarchy['turbine'].id}"
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_system(self, auth_client, spare_part, hierarchy):
        resp = auth_client.get(
            f"/api/v1/spare-parts/?system={hierarchy['system'].id}"
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_equipment(self, auth_client, spare_part, hierarchy):
        resp = auth_client.get(
            f"/api/v1/spare-parts/?equipment={hierarchy['equipment'].id}"
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_ordering(self, auth_client):
        SparePartFactory(part_number="Z-001")
        SparePartFactory(part_number="A-001")
        resp = auth_client.get("/api/v1/spare-parts/?ordering=part_number")
        assert resp.status_code == status.HTTP_200_OK
        numbers = [p["part_number"] for p in resp.data["results"]]
        assert numbers == sorted(numbers)

    def test_pagination(self, auth_client):
        for i in range(30):
            SparePartFactory(part_number=f"SP-{i:03d}")
        resp = auth_client.get("/api/v1/spare-parts/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] == 30


# ---------------------------------------------------------------------------
# SparePart Hierarchy API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartHierarchyAPI:
    """Tests for spare part hierarchy navigation."""

    def test_hierarchy_endpoint(self, auth_client, spare_part, hierarchy):
        resp = auth_client.get(f"/api/v1/spare-parts/{spare_part.id}/hierarchy/")
        assert resp.status_code == status.HTTP_200_OK
        data = resp.data
        assert "part" in data
        assert "component" in data
        assert "equipment" in data
        assert "system" in data
        assert "turbine" in data
        assert data["turbine"]["tag_number"] == "GT-101"
        assert data["system"]["name"] == "Compressor System"
        assert data["equipment"]["equipment_tag"] == "P-101"
        assert data["component"]["component_number"] == "BRG-001"

    def test_hierarchy_without_component(self, auth_client):
        """Spare part without component returns null for hierarchy levels."""
        part = SparePartFactory(component=None)
        resp = auth_client.get(f"/api/v1/spare-parts/{part.id}/hierarchy/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["component"] is None
        assert resp.data["equipment"] is None
        assert resp.data["system"] is None
        assert resp.data["turbine"] is None

    def test_alternatives_endpoint(self, auth_client, spare_part):
        SparePartAlternativeFactory(original_part=spare_part)
        SparePartAlternativeFactory(original_part=spare_part)
        resp = auth_client.get(f"/api/v1/spare-parts/{spare_part.id}/alternatives/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) == 2


# ---------------------------------------------------------------------------
# SparePartAlternative API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestSparePartAlternativeAPI:
    """Tests for SparePartAlternative REST API endpoints."""

    def test_list_alternatives(self, auth_client):
        SparePartAlternativeFactory()
        resp = auth_client.get("/api/v1/spare-parts/alternatives/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_alternative(self, auth_client):
        part1 = SparePartFactory(part_number="A-001")
        part2 = SparePartFactory(part_number="B-001")
        resp = auth_client.post(
            "/api/v1/spare-parts/alternatives/",
            {
                "original_part": part1.id,
                "alternative_part": part2.id,
                "compatibility_notes": "Direct replacement",
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["approved"] is False

    def test_self_reference_rejected(self, auth_client):
        part = SparePartFactory(part_number="SELF-001")
        resp = auth_client.post(
            "/api/v1/spare-parts/alternatives/",
            {
                "original_part": part.id,
                "alternative_part": part.id,
                "compatibility_notes": "Self-ref",
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_duplicate_alternative_rejected(self, auth_client):
        part1 = SparePartFactory(part_number="C-001")
        part2 = SparePartFactory(part_number="D-001")
        SparePartAlternativeFactory(original_part=part1, alternative_part=part2)
        resp = auth_client.post(
            "/api/v1/spare-parts/alternatives/",
            {
                "original_part": part1.id,
                "alternative_part": part2.id,
                "compatibility_notes": "Dup",
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_approved_requires_date_and_approver(self, auth_client):
        part1 = SparePartFactory(part_number="E-001")
        part2 = SparePartFactory(part_number="F-001")
        resp = auth_client.post(
            "/api/v1/spare-parts/alternatives/",
            {
                "original_part": part1.id,
                "alternative_part": part2.id,
                "approved": True,
                # Missing approval_date and approved_by
            },
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_filter_by_original_part(self, auth_client):
        part = SparePartFactory(part_number="G-001")
        SparePartAlternativeFactory(original_part=part)
        resp = auth_client.get(
            f"/api/v1/spare-parts/alternatives/?original_part={part.id}"
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1


# ---------------------------------------------------------------------------
# CriticalityLevel API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestCriticalityLevelAPI:
    """Tests for CriticalityLevel REST API endpoints."""

    def test_list_levels(self, auth_client, criticality_level):
        resp = auth_client.get("/api/v1/spare-parts/criticality-levels/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_level(self, auth_client):
        resp = auth_client.post(
            "/api/v1/spare-parts/criticality-levels/",
            {"name": "High", "code": "HIGH", "score": 2},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["code"] == "HIGH"

    def test_update_level(self, auth_client, criticality_level):
        resp = auth_client.patch(
            f"/api/v1/spare-parts/criticality-levels/{criticality_level.id}/",
            {"description": "Updated"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK

    def test_delete_level(self, auth_client, criticality_level):
        resp = auth_client.delete(
            f"/api/v1/spare-parts/criticality-levels/{criticality_level.id}/"
        )
        assert resp.status_code == status.HTTP_204_NO_CONTENT
