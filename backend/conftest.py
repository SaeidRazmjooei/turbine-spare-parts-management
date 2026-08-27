"""Shared pytest fixtures for all tests."""
import pytest
from django.contrib.auth import get_user_model

from apps.accounts.factories import RoleFactory, UserFactory, UserRoleFactory

User = get_user_model()


@pytest.fixture
def user(db):
    """Create a standard test user."""
    return UserFactory()


@pytest.fixture
def admin_user(db):
    """Create an admin test user."""
    return UserFactory(is_staff=True, is_superuser=True)


@pytest.fixture
def role(db):
    """Create a test role."""
    return RoleFactory(name="Engineer")


@pytest.fixture
def user_with_role(db, role):
    """Create a user with a role."""
    user = UserFactory()
    UserRoleFactory(user=user, role=role)
    return user
