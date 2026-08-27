"""Factory classes for equipment app test data."""
import factory

from apps.equipment.models import Equipment, EquipmentComponent
from apps.turbines.factories import TurbineSystemFactory


class EquipmentFactory(factory.django.DjangoModelFactory):
    """Factory for creating test equipment."""

    class Meta:
        """Meta options."""

        model = Equipment

    system = factory.SubFactory(TurbineSystemFactory)
    equipment_tag = factory.Sequence(lambda n: f"P-{n:03d}")
    name = factory.LazyAttribute(lambda o: f"Equipment {o.equipment_tag}")
    equipment_type = "Pump"
    manufacturer = "Sulzer"
    model = "CPE 20-1"
    serial_number = factory.Sequence(lambda n: f"EQ-SN-{n:06d}")
    quantity_installed = 1
    quantity_required = 1
    standby_quantity = 0
    redundancy_enabled = False
    criticality = 3
    active = True


class EquipmentComponentFactory(factory.django.DjangoModelFactory):
    """Factory for creating test equipment components."""

    class Meta:
        """Meta options."""

        model = EquipmentComponent

    equipment = factory.SubFactory(EquipmentFactory)
    component_number = factory.Sequence(lambda n: f"CMP-{n:03d}")
    name = factory.LazyAttribute(lambda o: f"Component {o.component_number}")
    component_type = "Bearing"
    manufacturer = "SKF"
    model = "6310-2RS"
    serial_number = factory.Sequence(lambda n: f"CMP-SN-{n:06d}")
    quantity_installed = 2
    quantity_required = 2
    criticality = 3
    repairable = True
    active = True
