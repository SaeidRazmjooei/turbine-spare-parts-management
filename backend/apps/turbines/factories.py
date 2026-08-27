"""Factory classes for turbines app test data."""
import factory

from apps.turbines.models import Discipline, Turbine, TurbineSystem


class DisciplineFactory(factory.django.DjangoModelFactory):
    """Factory for creating test disciplines."""

    class Meta:
        """Meta options."""

        model = Discipline
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Discipline {n}")
    code = factory.Sequence(lambda n: f"DIS{n:03d}")
    description = factory.Faker("sentence")
    active = True


class TurbineFactory(factory.django.DjangoModelFactory):
    """Factory for creating test turbines."""

    class Meta:
        """Meta options."""

        model = Turbine
        django_get_or_create = ("tag_number",)

    tag_number = factory.Sequence(lambda n: f"GT-{n:03d}")
    name = factory.LazyAttribute(lambda o: f"{o.tag_number} Turbine")
    manufacturer = "GE"
    model = "Frame 7FA"
    serial_number = factory.Sequence(lambda n: f"SN-{n:06d}")
    turbine_type = "gas"
    rated_power = 180.0
    rated_speed = 3600.0
    installation_location = "Plant A, Building 1"
    status = "active"
    operating_hours = 50000.0


class TurbineSystemFactory(factory.django.DjangoModelFactory):
    """Factory for creating test turbine systems."""

    class Meta:
        """Meta options."""

        model = TurbineSystem

    turbine = factory.SubFactory(TurbineFactory)
    discipline = factory.SubFactory(DisciplineFactory)
    name = factory.Sequence(lambda n: f"System {n}")
    tag_number = factory.Sequence(lambda n: f"SYS-{n:03d}")
    description = factory.Faker("sentence")
    criticality = 3
    active = True
