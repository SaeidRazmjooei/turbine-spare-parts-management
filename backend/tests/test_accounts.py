"""Tests for the accounts app."""
import pytest

from apps.accounts.factories import RoleFactory, UserFactory, UserRoleFactory
from apps.accounts.models import User


@pytest.mark.django_db
class TestUser:
    """Tests for User model."""

    def test_create_user(self):
        """Test basic user creation."""
        user = UserFactory()
        assert user.pk is not None
        assert user.username
        assert user.email

    def test_user_str(self):
        """Test string representation."""
        user = UserFactory(first_name="John", last_name="Doe")
        assert "John" in str(user)
        assert "Doe" in str(user)

    def test_user_employee_fields(self):
        """Test employee-specific fields."""
        user = UserFactory(
            employee_id="EMP-001",
            department="Engineering",
            phone="555-0100",
            shift="Day",
        )
        assert user.employee_id == "EMP-001"
        assert user.department == "Engineering"

    def test_user_with_role(self):
        """Test user-role relationship."""
        user = UserFactory()
        role = RoleFactory(name="Engineer")
        UserRoleFactory(user=user, role=role)
        assert user.user_roles.count() == 1
        assert user.user_roles.first().role == role


@pytest.mark.django_db
class TestRole:
    """Tests for Role model."""

    def test_create_role(self):
        """Test basic role creation."""
        role = RoleFactory(name="Admin")
        assert role.pk is not None
        assert role.name == "Admin"

    def test_role_str(self):
        """Test string representation."""
        role = RoleFactory(name="Warehouse Manager")
        assert "Warehouse Manager" in str(role)
