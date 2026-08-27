"""Management command to create or reset the test admin user.

Usage:
    python manage.py create_test_admin
    python manage.py create_test_admin --username admin --password Admin@123456 --email admin@example.com
"""
from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandParser

User = get_user_model()


class Command(BaseCommand):
    help = "Create or reset the test admin/superuser account"

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "--username",
            default="admin",
            help="Username (default: admin)",
        )
        parser.add_argument(
            "--email",
            default="admin@example.com",
            help="Email (default: admin@example.com)",
        )
        parser.add_argument(
            "--password",
            default="Admin@123456",
            help="Password (default: Admin@123456)",
        )

    def handle(self, *args, **options) -> str:
        username = options["username"]
        email = options["email"]
        password = options["password"]

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": email,
                "is_staff": True,
                "is_superuser": True,
                "is_active": True,
            },
        )

        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Created superuser '{username}' with email '{email}'"
                )
            )
        else:
            # User exists — reset password and ensure superuser flags
            user.set_password(password)
            user.email = email
            user.is_staff = True
            user.is_superuser = True
            user.is_active = True
            user.save()
            self.stdout.write(
                self.style.SUCCESS(
                    f"✅ Updated existing user '{username}' — password reset, "
                    f"is_staff=True, is_superuser=True"
                )
            )

        self.stdout.write(
            self.style.NOTICE(
                f"\nLogin credentials:\n"
                f"  Username: {username}\n"
                f"  Password: {password}\n"
                f"  Email:    {email}\n"
            )
        )

        return f"User '{username}' ready"
