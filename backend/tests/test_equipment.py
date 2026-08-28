"""Tests for the equipment app API."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.equipment.factories import EquipmentComponentFactory, EquipmentFactory
from apps.equipment.models import Equipment, EquipmentComponent
from apps.turbines.factories import TurbineFactory, TurbineSystemFactory

User = get_user_model()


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
def system(db):
    """Create a test turbine system."""
    turbine = TurbineFactory(tag_number="GT-101", name="Unit 1")
    return TurbineSystemFactory(turbine=turbine, name="Compressor System")


@pytest.fixture
def equipment(db, system):
    """Create a test equipment."""
    return EquipmentFactory(
        system=system,
        equipment_tag="P-101",
        name="Main Pump",
        equipment_type="Pump",
        manufacturer="Flowserve",
        quantity_installed=2,
        quantity_required=1,
        standby_quantity=1,
        redundancy_enabled=True,
    )


@pytest.fixture
def child_equipment(db, equipment):
    """Create a child equipment."""
    return EquipmentFactory(
        system=equipment.system,
        parent_equipment=equipment,
        equipment_tag="M-101",
        name="Pump Motor",
        equipment_type="Motor",
    )


@pytest.fixture
def component(db, equipment):
    """Create a test component."""
    return EquipmentComponentFactory(
        equipment=equipment,
        component_number="BRG-001",
        name="Pump Bearing",
        component_type="Bearing",
        quantity_installed=2,
        quantity_required=2,
    )


# ---------------------------------------------------------------------------
# Equipment Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipment:
    """Tests for Equipment model."""

    def test_create_equipment(self):
        equipment = EquipmentFactory()
        assert equipment.pk is not None
        assert equipment.equipment_tag

    def test_parent_child_hierarchy(self):
        parent = EquipmentFactory(equipment_tag="P-100")
        child = EquipmentFactory(equipment_tag="C-100", system=parent.system, parent_equipment=parent)
        assert child.parent_equipment == parent
        assert child in parent.child_equipment.all()

    def test_standby_ratio(self):
        eq = EquipmentFactory(quantity_installed=3, quantity_required=2, standby_quantity=1)
        assert eq.total_standby_ratio == 0.5

    def test_standby_ratio_zero(self):
        eq = EquipmentFactory(quantity_required=0, standby_quantity=0)
        assert eq.total_standby_ratio == 0.0

    def test_circular_hierarchy_detection(self):
        parent = EquipmentFactory(equipment_tag="P-001")
        child = EquipmentFactory(equipment_tag="C-001", system=parent.system, parent_equipment=parent)
        parent.parent_equipment = child
        with pytest.raises(Exception):
            parent.full_clean()


# ---------------------------------------------------------------------------
# EquipmentComponent Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentComponent:
    """Tests for EquipmentComponent model."""

    def test_create_component(self):
        c = EquipmentComponentFactory()
        assert c.pk is not None
        assert c.component_number

    def test_component_equipment_relationship(self):
        eq = EquipmentFactory()
        c = EquipmentComponentFactory(equipment=eq)
        assert c.equipment == eq
        assert c in eq.components.all()

    def test_multiple_components(self):
        eq = EquipmentFactory()
        EquipmentComponentFactory(equipment=eq)
        EquipmentComponentFactory(equipment=eq)
        assert eq.components.count() == 2


# ---------------------------------------------------------------------------
# Equipment API Tests — CRUD
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentAPI:
    """Tests for Equipment REST API endpoints."""

    def test_list_equipment(self, auth_client, equipment):
        resp = auth_client.get("/api/v1/equipment/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_equipment(self, auth_client, system):
        resp = auth_client.post(
            "/api/v1/equipment/",
            {"system": system.id, "equipment_tag": "V-101", "name": "Valve", "quantity_installed": 1, "quantity_required": 1},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["equipment_tag"] == "V-101"

    def test_retrieve_equipment(self, auth_client, equipment):
        resp = auth_client.get(f"/api/v1/equipment/{equipment.id}/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["equipment_tag"] == "P-101"

    def test_update_equipment(self, auth_client, equipment):
        resp = auth_client.patch(
            f"/api/v1/equipment/{equipment.id}/",
            {"name": "Updated Pump"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["name"] == "Updated Pump"

    def test_deactivate_equipment(self, auth_client, equipment):
        resp = auth_client.patch(
            f"/api/v1/equipment/{equipment.id}/",
            {"active": False},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["active"] is False

    def test_delete_equipment(self, auth_client, equipment):
        resp = auth_client.delete(f"/api/v1/equipment/{equipment.id}/")
        assert resp.status_code == status.HTTP_204_NO_CONTENT

    def test_unauthenticated_list(self, api_client, equipment):
        resp = api_client.get("/api/v1/equipment/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Equipment Validation Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentValidation:
    """Tests for Equipment API validation."""

    def test_circular_parent_via_api(self, auth_client, equipment, child_equipment):
        resp = auth_client.patch(
            f"/api/v1/equipment/{equipment.id}/",
            {"parent_equipment": child_equipment.id},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_parent_different_system(self, auth_client):
        s1 = TurbineSystemFactory()
        s2 = TurbineSystemFactory()
        parent = EquipmentFactory(system=s1, equipment_tag="P-100")
        child = EquipmentFactory(system=s2, equipment_tag="C-100")
        resp = auth_client.patch(
            f"/api/v1/equipment/{child.id}/",
            {"parent_equipment": parent.id},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_installed_less_than_required(self, auth_client, system):
        resp = auth_client.post(
            "/api/v1/equipment/",
            {"system": system.id, "equipment_tag": "BAD", "name": "Bad", "quantity_installed": 1, "quantity_required": 5},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_standby_exceeds_installed(self, auth_client, system):
        resp = auth_client.post(
            "/api/v1/equipment/",
            {"system": system.id, "equipment_tag": "BAD2", "name": "Bad2", "quantity_installed": 1, "quantity_required": 1, "standby_quantity": 5},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# Equipment Search & Filter Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentSearchFilter:
    """Tests for Equipment search and filtering."""

    def test_search_by_tag(self, auth_client, equipment):
        resp = auth_client.get("/api/v1/equipment/?search=P-101")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_search_by_name(self, auth_client, equipment):
        resp = auth_client.get("/api/v1/equipment/?search=Main+Pump")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_system(self, auth_client, equipment, system):
        resp = auth_client.get(f"/api/v1/equipment/?system={system.id}")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_ordering(self, auth_client):
        s = TurbineSystemFactory()
        EquipmentFactory(system=s, equipment_tag="Z-001")
        EquipmentFactory(system=s, equipment_tag="A-001")
        resp = auth_client.get("/api/v1/equipment/?ordering=equipment_tag")
        assert resp.status_code == status.HTTP_200_OK
        tags = [e["equipment_tag"] for e in resp.data["results"]]
        assert tags == sorted(tags)


# ---------------------------------------------------------------------------
# Equipment Hierarchy API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentHierarchyAPI:
    """Tests for equipment hierarchy navigation endpoints."""

    def test_components_endpoint(self, auth_client, equipment, component):
        resp = auth_client.get(f"/api/v1/equipment/{equipment.id}/components/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) >= 1
        assert resp.data[0]["component_number"] == "BRG-001"

    def test_children_endpoint(self, auth_client, equipment, child_equipment):
        resp = auth_client.get(f"/api/v1/equipment/{equipment.id}/children/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) >= 1
        assert resp.data[0]["equipment_tag"] == "M-101"

    def test_hierarchy_endpoint(self, auth_client, equipment, child_equipment, component):
        resp = auth_client.get(f"/api/v1/equipment/{equipment.id}/hierarchy/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["equipment_tag"] == "P-101"
        assert "children" in resp.data
        assert "components_count" in resp.data


# ---------------------------------------------------------------------------
# Equipment Component API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestEquipmentComponentAPI:
    """Tests for EquipmentComponent REST API endpoints."""

    def test_list_components(self, auth_client, component):
        resp = auth_client.get("/api/v1/equipment/components/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_component(self, auth_client, equipment):
        resp = auth_client.post(
            "/api/v1/equipment/components/",
            {"equipment": equipment.id, "component_number": "SEAL-001", "name": "Seal", "quantity_installed": 1, "quantity_required": 1},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED

    def test_filter_by_equipment(self, auth_client, equipment, component):
        resp = auth_client.get(f"/api/v1/equipment/components/?equipment={equipment.id}")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_component_search(self, auth_client, component):
        resp = auth_client.get("/api/v1/equipment/components/?search=BRG-001")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1
