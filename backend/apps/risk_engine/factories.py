"""Factory classes for risk_engine app test data."""
import factory

from apps.risk_engine.models import CriticalityWeightConfig, RiskAssessment


class CriticalityWeightConfigFactory(factory.django.DjangoModelFactory):
    """Factory for creating test criticality weight configurations."""

    class Meta:
        """Meta options."""

        model = CriticalityWeightConfig
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Config {n}")
    description = factory.Faker("sentence")
    shutdown_weight = 30
    safety_weight = 25
    production_weight = 20
    redundancy_weight = 10
    lead_time_weight = 15
    critical_threshold = 75
    high_threshold = 50
    medium_threshold = 25
    active = True


class RiskAssessmentFactory(factory.django.DjangoModelFactory):
    """Factory for creating test risk assessments."""

    class Meta:
        """Meta options."""

        model = RiskAssessment

    target_type = "equipment"
    risk_type = "overall"
    risk_level = "medium"
    score = 45.0
    factors = factory.LazyFunction(lambda: {"note": "test"})
