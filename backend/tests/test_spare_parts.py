"""Tests for the spare_parts app."""
import pytest
from django.core.exceptions import ValidationError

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


@pytest.mark.django_db
class TestSparePart:
    """Tests for SparePart model."""

    def test_create_spare_part(self):
        """Test basic spare part creation."""
        part = SparePartFactory()
        assert part.pk is not None
        assert part.part_number
        assert part.description

    def test_spare_part_identification(self):
        """Test spare part identification fields."""
        part = SparePartFactory(
            part_number="BRG-001",
            description="Main bearing",
            short_description="Bearing",
            manufacturer="SKF",
            oem="SKF",
            manufacturer_part_number="SKF-6310",
            material="Steel",
            unit="ea",
        )
        assert part.part_number == "BRG-001"
        assert part.manufacturer == "SKF"
        assert part.unit == "ea"

    def test_spare_part_stock_requirements(self):
        """Test stock requirement fields."""
        part = SparePartFactory(
            required_quantity=10,
            minimum_stock=5,
            maximum_stock=20,
            safety_stock=3,
            reorder_point=7,
        )
        assert part.required_quantity == 10
        assert part.minimum_stock == 5
        assert part.maximum_stock == 20
        assert part.safety_stock == 3
        assert part.reorder_point == 7

    def test_spare_part_procurement_fields(self):
        """Test procurement-related fields."""
        part = SparePartFactory(
            lead_time_days=14,
            unit_price=1500.00,
            currency="USD",
        )
        assert part.lead_time_days == 14
        assert part.unit_price == 1500.00
        assert part.currency == "USD"

    def test_spare_part_criticality(self):
        """Test criticality level relationship."""
        level = CriticalityLevelFactory(name="Critical", score=1)
        part = SparePartFactory(criticality_level=level)
        assert part.criticality_level == level

    def test_spare_part_repairable(self):
        """Test repairable and replacement strategy."""
        part = SparePartFactory(
            repairable=True,
            replacement_strategy="refurbish",
        )
        assert part.repairable is True
        assert part.replacement_strategy == "refurbish"

    def test_spare_part_status_flags(self):
        """Test status flags."""
        part = SparePartFactory(
            active=True,
            obsolete=False,
            discontinued=False,
        )
        assert part.active is True
        assert part.obsolete is False
        assert part.discontinued is False

    def test_spare_part_str(self):
        """Test string representation."""
        part = SparePartFactory(
            part_number="BRG-001", short_description="Main Bearing"
        )
        assert "BRG-001" in str(part)


@pytest.mark.django_db
class TestCriticalityLevel:
    """Tests for CriticalityLevel model."""

    def test_create_criticality_level(self):
        """Test basic criticality level creation."""
        level = CriticalityLevelFactory(name="Critical", code="CRIT", score=1)
        assert level.pk is not None
        assert level.name == "Critical"
        assert level.score == 1

    def test_criticality_levels_ordered_by_score(self):
        """Test ordering by score."""
        CriticalityLevelFactory(name="Low", code="LOW", score=4)
        CriticalityLevelFactory(name="High", code="HIGH", score=2)
        CriticalityLevelFactory(name="Critical", code="CRIT", score=1)
        levels = list(CriticalityLevel.objects.values_list("score", flat=True))
        assert levels == [1, 2, 4]

    def test_criticality_unique_code(self):
        """Test code uniqueness."""
        CriticalityLevelFactory(code="CRIT")
        with pytest.raises(Exception):
            CriticalityLevelFactory(code="CRIT")


@pytest.mark.django_db
class TestSparePartAlternative:
    """Tests for SparePartAlternative model."""

    def test_create_alternative(self):
        """Test basic alternative creation."""
        alt = SparePartAlternativeFactory()
        assert alt.pk is not None
        assert alt.original_part != alt.alternative_part

    def test_alternative_approved(self):
        """Test approval workflow."""
        alt = SparePartAlternativeFactory(
            approved=False,
            compatibility_notes="Direct replacement",
        )
        assert alt.approved is False

    def test_alternative_no_self_reference(self):
        """Test that a part cannot be an alternative to itself."""
        part = SparePartFactory()
        alt = SparePartAlternativeFactory.build(
            original_part=part,
            alternative_part=part,
        )
        with pytest.raises(ValidationError):
            alt.clean()

    def test_alternative_str(self):
        """Test string representation."""
        original = SparePartFactory(part_number="BRG-001")
        alternative = SparePartFactory(part_number="XYZ-001")
        alt = SparePartAlternativeFactory(
            original_part=original,
            alternative_part=alternative,
        )
        assert "BRG-001" in str(alt)
        assert "XYZ-001" in str(alt)
