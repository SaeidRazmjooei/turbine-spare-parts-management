"""Tests for core base models."""
import pytest

from apps.accounts.factories import UserFactory
from apps.turbines.factories import TurbineFactory


@pytest.mark.django_db
class TestBaseModel:
    """Tests for base model behavior."""

    def test_created_at_auto_set(self):
        """Test created_at is automatically set."""
        turbine = TurbineFactory()
        assert turbine.created_at is not None

    def test_updated_at_auto_set(self):
        """Test updated_at is automatically set."""
        turbine = TurbineFactory()
        assert turbine.updated_at is not None

    def test_soft_delete(self):
        """Test soft delete functionality."""
        turbine = TurbineFactory()
        turbine_id = turbine.pk
        turbine.soft_delete()
        turbine.refresh_from_db()
        assert turbine.is_deleted is True
        assert turbine.deleted_at is not None
        # Should not appear in default queryset
        from apps.turbines.models import Turbine
        assert not Turbine.objects.filter(pk=turbine_id).exists()

    def test_restore(self):
        """Test restore functionality."""
        turbine = TurbineFactory()
        turbine.soft_delete()
        turbine.restore()
        turbine.refresh_from_db()
        assert turbine.is_deleted is False
        assert turbine.deleted_at is None

    def test_created_by_field(self):
        """Test created_by audit field."""
        user = UserFactory()
        turbine = TurbineFactory(created_by=user)
        assert turbine.created_by == user

    def test_last_modified_by_field(self):
        """Test last_modified_by audit field."""
        user = UserFactory()
        turbine = TurbineFactory(last_modified_by=user)
        assert turbine.last_modified_by == user
