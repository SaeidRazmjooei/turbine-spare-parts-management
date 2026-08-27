"""Tests for the equipment app."""
import pytest

from apps.equipment.factories import (
    EquipmentComponentFactory,
    EquipmentFactory,
)
from apps.equipment.models import Equipment, EquipmentComponent
from apps.turbines.factories import TurbineSystemFactory


@pytest.mark.django_db
class TestEquipment:
    """Tests for Equipment model."""

    def test_create_equipment(self):
        """Test basic equipment creation."""
        equipment = EquipmentFactory()
        assert equipment.pk is not None
        assert equipment.equipment_tag
        assert equipment.name

    def test_equipment_system_relationship(self):
        """Test equipment belongs to a system."""
        system = TurbineSystemFactory()
        equipment = EquipmentFactory(system=system)
        assert equipment.system == system
        assert equipment in system.equipment.all()

    def test_equipment_parent_child_hierarchy(self):
        """Test hierarchical equipment structure."""
        parent = EquipmentFactory(equipment_tag="PUMP-001")
        child = EquipmentFactory(
            equipment_tag="MOTOR-001",
            system=parent.system,
            parent_equipment=parent,
        )
        assert child.parent_equipment == parent
        assert child in parent.child_equipment.all()

    def test_equipment_redundancy_data(self):
        """Test redundancy fields."""
        equipment = EquipmentFactory(
            quantity_installed=3,
            quantity_required=2,
            standby_quantity=1,
            redundancy_enabled=True,
        )
        assert equipment.quantity_installed == 3
        assert equipment.quantity_required == 2
        assert equipment.standby_quantity == 1
        assert equipment.redundancy_enabled is True

    def test_standby_ratio(self):
        """Test standby ratio calculation."""
        equipment = EquipmentFactory(
            quantity_installed=3,
            quantity_required=2,
            standby_quantity=1,
        )
        assert equipment.total_standby_ratio == 0.5

    def test_standby_ratio_zero_required(self):
        """Test standby ratio when required is zero."""
        equipment = EquipmentFactory(
            quantity_installed=1,
            quantity_required=0,
            standby_quantity=0,
        )
        assert equipment.total_standby_ratio == 0.0

    def test_equipment_str(self):
        """Test string representation."""
        equipment = EquipmentFactory(
            equipment_tag="P-101", name="Main Pump"
        )
        assert "P-101" in str(equipment)
        assert "Main Pump" in str(equipment)

    def test_equipment_criticality(self):
        """Test equipment criticality."""
        equipment = EquipmentFactory(criticality=1)
        assert equipment.criticality == 1


@pytest.mark.django_db
class TestEquipmentComponent:
    """Tests for EquipmentComponent model."""

    def test_create_component(self):
        """Test basic component creation."""
        component = EquipmentComponentFactory()
        assert component.pk is not None
        assert component.component_number
        assert component.name

    def test_component_equipment_relationship(self):
        """Test component belongs to equipment."""
        equipment = EquipmentFactory()
        component = EquipmentComponentFactory(equipment=equipment)
        assert component.equipment == equipment
        assert component in equipment.components.all()

    def test_multiple_components_per_equipment(self):
        """Test multiple components per equipment."""
        equipment = EquipmentFactory()
        EquipmentComponentFactory(equipment=equipment, component_type="Bearing")
        EquipmentComponentFactory(equipment=equipment, component_type="Seal")
        EquipmentComponentFactory(equipment=equipment, component_type="Shaft")
        assert equipment.components.count() == 3

    def test_component_repairable(self):
        """Test repairable field."""
        component = EquipmentComponentFactory(repairable=True)
        assert component.repairable is True

    def test_component_str(self):
        """Test string representation."""
        equipment = EquipmentFactory(equipment_tag="P-101")
        component = EquipmentComponentFactory(
            equipment=equipment, component_number="CMP-001"
        )
        assert "P-101" in str(component)
        assert "CMP-001" in str(component)
