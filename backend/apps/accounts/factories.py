"""Factory classes for accounts app test data."""
import factory
from django.contrib.auth import get_user_model

from apps.accounts.models import Role, UserRole

User = get_user_model()


class UserFactory(factory.django.DjangoModelFactory):
    """Factory for creating test users."""

    class Meta:
        """Meta options."""

        model = User
        django_get_or_create = ("username",)

    username = factory.Sequence(lambda n: f"user_{n}")
    email = factory.LazyAttribute(lambda o: f"{o.username}@example.com")
    first_name = factory.Faker("first_name")
    last_name = factory.Faker("last_name")
    employee_id = factory.Sequence(lambda n: f"EMP-{n:04d}")
    department = "Engineering"
    is_active = True
    is_active_employee = True

    @factory.post_generation
    def password(self, create: bool, extracted: str, **kwargs) -> None:
        """Set user password."""
        password = extracted or "testpass123"
        self.set_password(password)
        self.save()


class RoleFactory(factory.django.DjangoModelFactory):
    """Factory for creating test roles."""

    class Meta:
        """Meta options."""

        model = Role
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Role {n}")
    description = factory.Faker("sentence")
    active = True


class UserRoleFactory(factory.django.DjangoModelFactory):
    """Factory for creating test user-role assignments."""

    class Meta:
        """Meta options."""

        model = UserRole

    user = factory.SubFactory(UserFactory)
    role = factory.SubFactory(RoleFactory)
