"""Tests for authentication and authorization (Phase 3)."""
import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.models import Role, UserRole
from apps.accounts.views_auth import get_tokens_for_user

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def api_client():
    """Return an unauthenticated DRF APIClient."""
    return APIClient()


@pytest.fixture
def admin_user(db):
    """Create a superuser for admin tests."""
    return User.objects.create_superuser(
        username="admin",
        email="admin@example.com",
        password="Admin@123456",
    )


@pytest.fixture
def regular_user(db):
    """Create a regular active user."""
    return User.objects.create_user(
        username="engineer",
        email="engineer@example.com",
        password="Engineer@123456",
        is_staff=False,
        is_superuser=False,
    )


def _ensure_custom_permissions():
    """Create all custom permissions used by the RBAC seed command.

    Django auto-generates add/change/delete/view per model, but our
    custom codenames (create_*, update_*, receive_*, etc.) must be
    created explicitly.
    """
    from apps.accounts.management.commands.seed_roles_permissions import PERMISSION_GROUPS

    for domain, codenames in PERMISSION_GROUPS.items():
        ct, _ = ContentType.objects.get_or_create(
            app_label=domain, model="permission"
        )
        for codename in codenames:
            Permission.objects.get_or_create(
                codename=codename,
                content_type=ct,
                defaults={"name": codename.replace("_", " ").title()},
            )


@pytest.fixture
def viewer_role(db):
    """Create a Viewer role with read-only permissions."""
    _ensure_custom_permissions()
    role = Role.objects.create(name="Viewer", description="Read-only access")
    view_perms = Permission.objects.filter(codename__startswith="view_")
    role.permissions.set(view_perms)
    return role


@pytest.fixture
def warehouse_role(db):
    """Create a Warehouse Manager role."""
    _ensure_custom_permissions()
    role = Role.objects.create(name="Warehouse Manager", description="Warehouse management")
    perms = Permission.objects.filter(
        codename__in=[
            "view_warehouse", "create_warehouse", "update_warehouse",
            "view_inventory", "receive_inventory", "issue_inventory",
        ]
    )
    role.permissions.set(perms)
    return role


@pytest.fixture
def procurement_role(db):
    """Create a Procurement Officer role."""
    _ensure_custom_permissions()
    role = Role.objects.create(name="Procurement Officer", description="Procurement management")
    perms = Permission.objects.filter(
        codename__in=[
            "view_procurementrequest", "create_procurementrequest",
            "view_supplier", "create_supplier",
        ]
    )
    role.permissions.set(perms)
    return role


@pytest.fixture
def viewer_user(db, viewer_role):
    """Create a user with Viewer role."""
    user = User.objects.create_user(
        username="viewer",
        email="viewer@example.com",
        password="Viewer@123456",
    )
    UserRole.objects.create(user=user, role=viewer_role)
    return user


@pytest.fixture
def warehouse_user(db, warehouse_role):
    """Create a user with Warehouse Manager role."""
    user = User.objects.create_user(
        username="warehouse_mgr",
        email="warehouse@example.com",
        password="Warehouse@123456",
    )
    UserRole.objects.create(user=user, role=warehouse_role)
    return user


@pytest.fixture
def procurement_user(db, procurement_role):
    """Create a user with Procurement Officer role."""
    user = User.objects.create_user(
        username="procurement_officer",
        email="procurement@example.com",
        password="Procurement@123456",
    )
    UserRole.objects.create(user=user, role=procurement_role)
    return user


# ---------------------------------------------------------------------------
# Login Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestLogin:
    """Tests for POST /api/v1/accounts/login/."""

    def test_login_success(self, api_client):
        """Valid credentials return access + refresh tokens."""
        User.objects.create_user(
            username="testuser", password="Test@123456"
        )
        resp = api_client.post(
            "/api/v1/accounts/login/",
            {"username": "testuser", "password": "Test@123456"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        data = resp.data["data"]
        assert "access" in data
        assert "refresh" in data
        assert "user" in data
        assert data["user"]["username"] == "testuser"

    def test_login_invalid_password(self, api_client):
        """Wrong password returns 401."""
        User.objects.create_user(
            username="testuser", password="Test@123456"
        )
        resp = api_client.post(
            "/api/v1/accounts/login/",
            {"username": "testuser", "password": "WrongPassword"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_nonexistent_user(self, api_client):
        """Non-existent user returns 401."""
        resp = api_client.post(
            "/api/v1/accounts/login/",
            {"username": "nobody", "password": "Test@123456"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    def test_login_inactive_user(self, api_client):
        """Inactive user returns 403."""
        User.objects.create_user(
            username="inactive", password="Test@123456", is_active=False
        )
        resp = api_client.post(
            "/api/v1/accounts/login/",
            {"username": "inactive", "password": "Test@123456"},
            format="json",
        )
        assert resp.status_code == status.HTTP_403_FORBIDDEN

    def test_login_missing_fields(self, api_client):
        """Missing fields return 400."""
        resp = api_client.post(
            "/api/v1/accounts/login/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# Token Refresh Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestTokenRefresh:
    """Tests for POST /api/v1/accounts/token/refresh/."""

    def test_refresh_token_success(self, api_client):
        """Valid refresh token returns new access token."""
        user = User.objects.create_user(
            username="testuser", password="Test@123456"
        )
        tokens = get_tokens_for_user(user)
        resp = api_client.post(
            "/api/v1/accounts/token/refresh/",
            {"refresh": tokens["refresh"]},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert "access" in resp.data

    def test_refresh_token_invalid(self, api_client):
        """Invalid refresh token returns 401."""
        resp = api_client.post(
            "/api/v1/accounts/token/refresh/",
            {"refresh": "invalid-token"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Logout Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestLogout:
    """Tests for POST /api/v1/accounts/logout/."""

    def test_logout_success(self, api_client, admin_user):
        """Valid refresh token gets blacklisted."""
        tokens = get_tokens_for_user(admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.post(
            "/api/v1/accounts/logout/",
            {"refresh": tokens["refresh"]},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK

    def test_logout_without_token(self, api_client, admin_user):
        """Missing refresh token returns 400."""
        tokens = get_tokens_for_user(admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.post(
            "/api/v1/accounts/logout/",
            {},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_logout_unauthenticated(self, api_client):
        """Unauthenticated logout returns 401."""
        resp = api_client.post(
            "/api/v1/accounts/logout/",
            {"refresh": "some-token"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Profile Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestProfile:
    """Tests for GET/PATCH /api/v1/accounts/profile/."""

    def test_get_profile(self, api_client, admin_user):
        """Authenticated user can view their profile."""
        tokens = get_tokens_for_user(admin_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.get("/api/v1/accounts/profile/")
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["data"]["user"]["username"] == "admin"

    def test_update_profile(self, api_client, regular_user):
        """User can update their own profile."""
        tokens = get_tokens_for_user(regular_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.patch(
            "/api/v1/accounts/profile/",
            {"first_name": "Updated", "phone": "123-456-7890"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        assert resp.data["data"]["user"]["first_name"] == "Updated"

    def test_profile_unauthenticated(self, api_client):
        """Unauthenticated access returns 401."""
        resp = api_client.get("/api/v1/accounts/profile/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# Change Password Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestChangePassword:
    """Tests for POST /api/v1/accounts/change-password/."""

    def test_change_password_success(self, api_client, regular_user):
        """Valid old password + new password changes the password."""
        tokens = get_tokens_for_user(regular_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.post(
            "/api/v1/accounts/change-password/",
            {"old_password": "Engineer@123456", "new_password": "NewSecure@123456"},
            format="json",
        )
        assert resp.status_code == status.HTTP_200_OK
        # Verify the new password works
        regular_user.refresh_from_db()
        assert regular_user.check_password("NewSecure@123456")

    def test_change_password_wrong_old(self, api_client, regular_user):
        """Wrong old password returns 400."""
        tokens = get_tokens_for_user(regular_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.post(
            "/api/v1/accounts/change-password/",
            {"old_password": "WrongPassword", "new_password": "NewSecure@123456"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST

    def test_change_password_too_short(self, api_client, regular_user):
        """Too-short new password returns 400."""
        tokens = get_tokens_for_user(regular_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        resp = api_client.post(
            "/api/v1/accounts/change-password/",
            {"old_password": "Engineer@123456", "new_password": "short"},
            format="json",
        )
        assert resp.status_code == status.HTTP_400_BAD_REQUEST


# ---------------------------------------------------------------------------
# Role Permission Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestRolePermissions:
    """Tests for role-based access control."""

    def test_admin_has_all_permissions(self, admin_user):
        """Superuser has all permissions."""
        assert admin_user.is_superuser
        assert admin_user.has_perm_from_role("view_turbine")  # via is_superuser bypass

    def test_viewer_user_read_access(self, api_client, viewer_user):
        """Viewer can access read-only endpoints."""
        tokens = get_tokens_for_user(viewer_user)
        api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        # Viewer should be able to access profile
        resp = api_client.get("/api/v1/accounts/profile/")
        assert resp.status_code == status.HTTP_200_OK

    def test_viewer_user_no_delete_permission(self, viewer_user):
        """Viewer should not have delete permissions on any model."""
        assert not viewer_user.has_perm_from_role("delete_turbine")
        assert not viewer_user.has_perm_from_role("delete_equipment")
        assert not viewer_user.has_perm_from_role("delete_sparepart")
        assert not viewer_user.has_perm_from_role("delete_warehouse")
        assert not viewer_user.has_perm_from_role("delete_procurementrequest")

    def test_warehouse_user_inventory_permissions(self, warehouse_user):
        """Warehouse Manager has correct inventory permissions."""
        assert warehouse_user.has_perm_from_role("view_warehouse")
        assert warehouse_user.has_perm_from_role("create_warehouse")
        assert warehouse_user.has_perm_from_role("update_warehouse")
        assert warehouse_user.has_perm_from_role("view_inventory")
        assert warehouse_user.has_perm_from_role("receive_inventory")
        assert warehouse_user.has_perm_from_role("issue_inventory")

    def test_procurement_user_permissions(self, procurement_user):
        """Procurement Officer has correct procurement/supplier permissions."""
        assert procurement_user.has_perm_from_role("view_procurementrequest")
        assert procurement_user.has_perm_from_role("create_procurementrequest")
        assert procurement_user.has_perm_from_role("view_supplier")
        assert procurement_user.has_perm_from_role("create_supplier")

    def test_procurement_user_no_inventory_access(self, procurement_user):
        """Procurement Officer should NOT have inventory permissions."""
        assert not procurement_user.has_perm_from_role("receive_inventory")
        assert not procurement_user.has_perm_from_role("issue_inventory")

    def test_warehouse_user_no_procurement_access(self, warehouse_user):
        """Warehouse Manager should NOT have procurement permissions."""
        assert not warehouse_user.has_perm_from_role("create_procurementrequest")
        assert not warehouse_user.has_perm_from_role("approve_procurementrequest")


# ---------------------------------------------------------------------------
# Unauthorized API Access Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestUnauthorizedAccess:
    """Tests for unauthenticated access to protected endpoints."""

    def test_profile_unauthenticated(self, api_client):
        """Profile requires authentication."""
        resp = api_client.get("/api/v1/accounts/profile/")
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    def test_change_password_unauthenticated(self, api_client):
        """Change password requires authentication."""
        resp = api_client.post(
            "/api/v1/accounts/change-password/",
            {"old_password": "x", "new_password": "y"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED

    def test_logout_unauthenticated(self, api_client):
        """Logout requires authentication."""
        resp = api_client.post(
            "/api/v1/accounts/logout/",
            {"refresh": "x"},
            format="json",
        )
        assert resp.status_code == status.HTTP_401_UNAUTHORIZED


# ---------------------------------------------------------------------------
# User Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestUserModel:
    """Tests for the custom User model methods."""

    def test_user_role_names(self, admin_user, viewer_role):
        """role_names returns assigned role names."""
        UserRole.objects.create(user=admin_user, role=viewer_role)
        # Need to clear cached_property
        if "role_names" in admin_user.__dict__:
            del admin_user.__dict__["role_names"]
        assert "Viewer" in admin_user.role_names

    def test_user_has_role(self, admin_user, viewer_role):
        """has_role checks for assigned roles."""
        UserRole.objects.create(user=admin_user, role=viewer_role)
        assert admin_user.has_role("Viewer")
        assert not admin_user.has_role("Administrator")

    def test_user_get_all_permissions_flat(self, viewer_user):
        """get_all_permissions_flat returns a set of permission codenames."""
        perms = viewer_user.get_all_permissions_flat()
        assert isinstance(perms, set)
        assert len(perms) > 0
        assert "view_turbine" in perms


# ---------------------------------------------------------------------------
# Role Model Tests
# ---------------------------------------------------------------------------

@pytest.mark.django_db
class TestRoleModel:
    """Tests for the Role model."""

    def test_role_str(self, viewer_role):
        """Role __str__ returns the name."""
        assert str(viewer_role) == "Viewer"

    def test_role_has_permission(self, viewer_role):
        """has_permission checks for specific permission."""
        assert viewer_role.has_permission("view_turbine")
        assert not viewer_role.has_permission("delete_turbine")

    def test_role_unique_name(self, db):
        """Role names must be unique."""
        Role.objects.create(name="TestRole")
        with pytest.raises(Exception):
            Role.objects.create(name="TestRole")
