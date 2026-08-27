"""Tests for the turbines app."""
import pytest

from apps.turbines.factories import (
    DisciplineFactory,
    TurbineFactory,
    TurbineSystemFactory,
)
from apps.turbines.models import Discipline, Turbine, TurbineSystem


@pytest.mark.django_db
class TestTurbine:
    """Tests for Turbine model."""

    def test_create_turbine(self):
        """Test basic turbine creation."""
        turbine = TurbineFactory()
        assert turbine.pk is not None
        assert turbine.tag_number
        assert turbine.name
        assert turbine.status == "active"

    def test_turbine_tag_unique(self):
        """Test tag_number uniqueness constraint."""
        TurbineFactory(tag_number="GT-001")
        with pytest.raises(Exception):
            Turbine.objects.create(
                tag_number="GT-001",
                name="Duplicate",
                serial_number="SN-DUP-001",
            )

    def test_turbine_str(self):
        """Test string representation."""
        turbine = TurbineFactory(tag_number="GT-101", name="Unit 1")
        assert "GT-101" in str(turbine)
        assert "Unit 1" in str(turbine)

    def test_turbine_type_choices(self):
        """Test turbine type choices."""
        turbine = TurbineFactory(turbine_type="gas")
        assert turbine.turbine_type == "gas"

    def test_turbine_status(self):
        """Test turbine status field."""
        turbine = TurbineFactory(status="maintenance")
        assert turbine.status == "maintenance"


@pytest.mark.django_db
class TestDiscipline:
    """Tests for Discipline model."""

    def test_create_discipline(self):
        """Test basic discipline creation."""
        discipline = DisciplineFactory(name="Mechanical", code="MECH")
        assert discipline.pk is not None
        assert discipline.name == "Mechanical"
        assert discipline.code == "MECH"

    def test_discipline_unique_name(self):
        """Test name uniqueness."""
        DisciplineFactory(name="Electrical", code="ELEC")
        with pytest.raises(Exception):
            Discipline.objects.create(name="Electrical", code="ELEC2")

    def test_discipline_str(self):
        """Test string representation."""
        discipline = DisciplineFactory(name="Piping", code="PIPE")
        assert "PIPE" in str(discipline)
        assert "Piping" in str(discipline)


@pytest.mark.django_db
class TestTurbineSystem:
    """Tests for TurbineSystem model."""

    def test_create_system(self):
        """Test basic turbine system creation."""
        system = TurbineSystemFactory()
        assert system.pk is not None
        assert system.turbine is not None

    def test_system_turbine_relationship(self):
        """Test system belongs to a turbine."""
        turbine = TurbineFactory()
        system = TurbineSystemFactory(turbine=turbine)
        assert system.turbine == turbine
        assert system in turbine.systems.all()

    def test_system_discipline_relationship(self):
        """Test system belongs to a discipline."""
        discipline = DisciplineFactory(name="Mechanical")
        system = TurbineSystemFactory(discipline=discipline)
        assert system.discipline == discipline

    def test_turbine_systems_count(self):
        """Test counting systems per turbine."""
        turbine = TurbineFactory()
        TurbineSystemFactory(turbine=turbine)
        TurbineSystemFactory(turbine=turbine)
        assert turbine.systems.count() == 2

    def test_system_str(self):
        """Test string representation."""
        turbine = TurbineFactory(tag_number="GT-101")
        system = TurbineSystemFactory(turbine=turbine, name="Compressor")
        assert "GT-101" in str(system)
        assert "Compressor" in str(system)
