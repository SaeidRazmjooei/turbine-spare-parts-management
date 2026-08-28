"""Tests for the turbines app API."""
import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.turbines.factories import (
    DisciplineFactory,
    TurbineFactory,
    TurbineSystemFactory,
)
from apps.turbines.models import Discipline, Turbine, TurbineSystem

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
def turbine(db):
    """Create a test turbine."""
    return TurbineFactory(
        tag_number="GT-101",
        name="Gas Turbine Unit 1",
        manufacturer="GE",
        serial_number="SN-GT-101",
        turbine_type="gas",
        status="active",
    )


@pytest.fixture
def discipline(db):
    """Create a test discipline."""
    return DisciplineFactory(name="Mechanical", code="MECH")


@pytest.fixture
def system(db, turbine, discipline):
    """Create a test turbine system."""
    return TurbineSystemFactory(
        turbine=turbine,
        discipline=discipline,
        name="Compressor System",
        tag_number="SYS-001",
    )


# ---------------------------------------------------------------------------
# Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbine:
    """Tests for Turbine model."""

    def test_create_turbine(self):
        """Test basic turbine creation."""
        turbine = TurbineFactory()
        assert turbine.pk is not None
        assert turbine.status == "active"

    def test_turbine_tag_unique(self):
        """Test tag_number uniqueness."""
        TurbineFactory(tag_number="GT-001")
        with pytest.raises(Exception):
            Turbine.objects.create(
                tag_number="GT-001", name="Duplicate", serial_number="SN-DUP-001"
            )

    def test_turbine_str(self):
        """Test string representation."""
        turbine = TurbineFactory(tag_number="GT-101", name="Unit 1")
        assert "GT-101" in str(turbine)
        assert "Unit 1" in str(turbine)


@pytest.mark.django_db
class TestDiscipline:
    """Tests for Discipline model."""

    def test_create_discipline(self):
        """Test basic discipline creation."""
        d = DisciplineFactory(name="Mechanical", code="MECH")
        assert d.pk is not None
        assert d.code == "MECH"

    def test_discipline_unique_name(self):
        """Test name uniqueness."""
        DisciplineFactory(name="Electrical", code="ELEC")
        with pytest.raises(Exception):
            Discipline.objects.create(name="Electrical", code="ELEC2")

    def test_discipline_str(self):
        """Test string representation."""
        d = DisciplineFactory(name="Piping", code="PIPE")
        assert "PIPE" in str(d)


@pytest.mark.django_db
class TestTurbineSystem:
    """Tests for TurbineSystem model."""

    def test_create_system(self):
        """Test basic turbine system creation."""
        system = TurbineSystemFactory()
        assert system.pk is not None

    def test_system_turbine_relationship(self):
        """Test system belongs to a turbine."""
        turbine = TurbineFactory()
        system = TurbineSystemFactory(turbine=turbine)
        assert system.turbine == turbine
        assert system in turbine.systems.all()

    def test_system_str(self):
        """Test string representation."""
        turbine = TurbineFactory(tag_number="GT-101")
        system = TurbineSystemFactory(turbine=turbine, name="Compressor")
        assert "GT-101" in str(system)


# ---------------------------------------------------------------------------
# Turbine API Tests — CRUD
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbineAPI:
    """Tests for Turbine REST API endpoints."""

    def test_list_turbines(self, auth_client, turbine):
        """Test listing turbines."""
        resp = auth_client.get("/api/v1/turbines/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_turbine(self, auth_client):
        """Test creating a turbine."""
        resp = auth_client.post(
            "/api/v1/turbines/",
            {"tag_number": "GT-NEW", "name": "New", "serial_number": "SN-NEW", "turbine_type": "gas"},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["tag_number"] == "GT-NEW"

    def test_retrieve_turbine(self, auth_client, turbine):
        """Test retrieving a single turbine."""
        resp = auth_client.get(f"/api/v1/turbines/{turbine.id}/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["tag_number"] == "GT-101"

    def test_update_turbine(self, auth_client, turbine):
        """Test updating a turbine."""
        resp = auth_client.patch(
            f"/api/v1/turbines/{turbine.id}/",
            {"name": "Updated"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["name"] == "Updated"

    def test_deactivate_turbine(self, auth_client, turbine):
        """Test deactivating a turbine via status change."""
        resp = auth_client.patch(
            f"/api/v1/turbines/{turbine.id}/",
            {"status": "inactive"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["status"] == "inactive"

    def test_delete_turbine(self, auth_client, turbine):
        """Test deleting a turbine."""
        resp = auth_client.delete(f"/api/v1/turbines/{turbine.id}/")
        assert resp.status_code == status.HTTP_204_NO_CONTENT

    def test_unauthenticated_list(self, api_client, turbine):
        """Test unauthenticated access is rejected."""
        resp = api_client.get("/api/v1/turbines/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Turbine Validation Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbineValidation:
    """Tests for Turbine API validation."""

    def test_duplicate_tag_number(self, auth_client, turbine):
        """Test duplicate tag_number is rejected."""
        resp = auth_client.post(
            "/api/v1/turbines/",
            {"tag_number": "GT-101", "name": "Dup", "serial_number": "SN-X"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_duplicate_serial_number(self, auth_client, turbine):
        """Test duplicate serial_number is rejected."""
        resp = auth_client.post(
            "/api/v1/turbines/",
            {"tag_number": "GT-NEW", "name": "Dup SN", "serial_number": "SN-GT-101"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_missing_required_fields(self, auth_client):
        """Test missing required fields returns 400."""
        resp = auth_client.post("/api/v1/turbines/", {}, format="json")
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_negative_operating_hours(self, auth_client):
        """Test negative operating hours is rejected."""
        resp = auth_client.post(
            "/api/v1/turbines/",
            {"tag_number": "GT-NEG", "name": "Neg", "serial_number": "SN-NEG", "operating_hours": -100},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# Turbine Search & Filter Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbineSearchFilter:
    """Tests for Turbine search and filtering."""

    def test_search_by_tag(self, auth_client, turbine):
        resp = auth_client.get("/api/v1/turbines/?search=GT-101")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_search_by_name(self, auth_client, turbine):
        resp = auth_client.get("/api/v1/turbines/?search=Gas+Turbine")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_status(self, auth_client, turbine):
        resp = auth_client.get("/api/v1/turbines/?status=active")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_filter_by_type(self, auth_client, turbine):
        resp = auth_client.get("/api/v1/turbines/?turbine_type=gas")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_ordering(self, auth_client):
        TurbineFactory(tag_number="GT-003", name="Third")
        TurbineFactory(tag_number="GT-001", name="First")
        resp = auth_client.get("/api/v1/turbines/?ordering=tag_number")
        assert resp.status_code == status.HTTP_200_OK
        tags = [t["tag_number"] for t in resp.data["results"]]
        assert tags == sorted(tags)

    def test_pagination(self, auth_client):
        for i in range(30):
            TurbineFactory(tag_number=f"GT-PAG-{i:03d}", name=f"T {i}")
        resp = auth_client.get("/api/v1/turbines/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] == 30


# ---------------------------------------------------------------------------
# Turbine Hierarchy API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbineHierarchyAPI:
    """Tests for turbine hierarchy navigation endpoints."""

    def test_turbine_systems_endpoint(self, auth_client, turbine, system):
        resp = auth_client.get(f"/api/v1/turbines/{turbine.id}/systems/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) >= 1
        assert resp.data[0]["name"] == "Compressor System"

    def test_turbine_hierarchy_endpoint(self, auth_client, turbine, system):
        resp = auth_client.get(f"/api/v1/turbines/{turbine.id}/hierarchy/")
        assert resp.status_code == status.HTTP_200_OK
        assert "turbine" in resp.data
        assert "systems" in resp.data
        assert resp.data["turbine"]["tag_number"] == "GT-101"

    def test_system_equipment_endpoint(self, auth_client, system):
        from apps.equipment.factories import EquipmentFactory

        EquipmentFactory(system=system, equipment_tag="P-101")
        resp = auth_client.get(f"/api/v1/turbines/systems/{system.id}/equipment/")
        assert resp.status_code == status.HTTP_200_OK
        assert len(resp.data) >= 1


# ---------------------------------------------------------------------------
# Discipline API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestDisciplineAPI:
    """Tests for Discipline REST API endpoints."""

    def test_list_disciplines(self, auth_client, discipline):
        resp = auth_client.get("/api/v1/turbines/disciplines/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_discipline(self, auth_client):
        resp = auth_client.post(
            "/api/v1/turbines/disciplines/",
            {"name": "Electrical", "code": "ELEC"},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED
        assert resp.data["code"] == "ELEC"

    def test_update_discipline(self, auth_client, discipline):
        resp = auth_client.patch(
            f"/api/v1/turbines/disciplines/{discipline.id}/",
            {"description": "Updated"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK

    def test_duplicate_discipline_name(self, auth_client, discipline):
        resp = auth_client.post(
            "/api/v1/turbines/disciplines/",
            {"name": "Mechanical", "code": "MECH2"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# TurbineSystem API Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTurbineSystemAPI:
    """Tests for TurbineSystem REST API endpoints."""

    def test_list_systems(self, auth_client, system):
        resp = auth_client.get("/api/v1/turbines/systems/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_create_system(self, auth_client, turbine, discipline):
        resp = auth_client.post(
            "/api/v1/turbines/systems/",
            {"turbine": turbine.id, "discipline": discipline.id, "name": "Lube Oil", "tag_number": "SYS-002"},
            format="json",
        )
        assert resp.status_code == status.HTTP_201_CREATED

    def test_system_filter_by_turbine(self, auth_client, turbine, system):
        resp = auth_client.get(f"/api/v1/turbines/systems/?turbine={turbine.id}")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1

    def test_system_filter_by_discipline(self, auth_client, discipline, system):
        resp = auth_client.get(f"/api/v1/turbines/systems/?discipline={discipline.id}")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["count"] >= 1
