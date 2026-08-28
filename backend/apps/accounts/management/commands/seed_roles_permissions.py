"""Management command to seed initial roles and permissions."""
from django.contrib.auth.models import Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand

from apps.accounts.models import Role

# Permission definitions grouped by domain
PERMISSION_GROUPS = {
    "turbines": [
        "view_turbine",
        "create_turbine",
        "update_turbine",
        "delete_turbine",
    ],
    "equipment": [
        "view_equipment",
        "create_equipment",
        "update_equipment",
        "delete_equipment",
    ],
    "spare_parts": [
        "view_sparepart",
        "create_sparepart",
        "update_sparepart",
        "delete_sparepart",
    ],
    "inventory": [
        "view_inventory",
        "receive_inventory",
        "issue_inventory",
        "transfer_inventory",
        "adjust_inventory",
    ],
    "warehouses": [
        "view_warehouse",
        "create_warehouse",
        "update_warehouse",
        "delete_warehouse",
    ],
    "procurement": [
        "view_procurementrequest",
        "create_procurementrequest",
        "update_procurementrequest",
        "delete_procurementrequest",
        "approve_procurementrequest",
    ],
    "suppliers": [
        "view_supplier",
        "create_supplier",
        "update_supplier",
        "delete_supplier",
    ],
    "maintenance": [
        "view_maintenancerecord",
        "create_maintenancerecord",
        "update_maintenancerecord",
        "delete_maintenancerecord",
    ],
    "repair_kits": [
        "view_repairkit",
        "create_repairkit",
        "update_repairkit",
        "delete_repairkit",
    ],
    "reports": [
        "view_reports",
        "export_reports",
    ],
    "documents": [
        "view_document",
        "create_document",
        "update_document",
        "delete_document",
    ],
    "accounts": [
        "view_user",
        "create_user",
        "update_user",
        "delete_user",
    ],
}

# Role → list of permission codenames
ROLE_PERMISSIONS = {
    "Administrator": "all",  # Special: gets everything
    "Maintenance Manager": [
        # Turbines & equipment full CRUD
        "view_turbine", "create_turbine", "update_turbine", "delete_turbine",
        "view_equipment", "create_equipment", "update_equipment", "delete_equipment",
        # Spare parts
        "view_sparepart", "create_sparepart", "update_sparepart", "delete_sparepart",
        # Inventory
        "view_inventory", "receive_inventory", "issue_inventory", "transfer_inventory", "adjust_inventory",
        # Warehouses
        "view_warehouse", "create_warehouse", "update_warehouse", "delete_warehouse",
        # Repair kits
        "view_repairkit", "create_repairkit", "update_repairkit", "delete_repairkit",
        # Maintenance
        "view_maintenancerecord", "create_maintenancerecord", "update_maintenancerecord", "delete_maintenancerecord",
        # Reports
        "view_reports", "export_reports",
        # Documents
        "view_document", "create_document", "update_document", "delete_document",
    ],
    "Maintenance Engineer": [
        "view_turbine", "create_turbine", "update_turbine",
        "view_equipment", "create_equipment", "update_equipment",
        "view_sparepart", "create_sparepart", "update_sparepart",
        "view_maintenancerecord", "create_maintenancerecord", "update_maintenancerecord",
        "view_repairkit", "create_repairkit", "update_repairkit",
        "view_reports",
        "view_document", "create_document",
    ],
    "Mechanical Engineer": [
        "view_turbine", "update_turbine",
        "view_equipment", "create_equipment", "update_equipment",
        "view_sparepart", "create_sparepart", "update_sparepart",
        "view_reports",
        "view_document",
    ],
    "Instrumentation Engineer": [
        "view_turbine", "update_turbine",
        "view_equipment", "create_equipment", "update_equipment",
        "view_sparepart", "create_sparepart", "update_sparepart",
        "view_reports",
        "view_document",
    ],
    "Piping Engineer": [
        "view_turbine", "update_turbine",
        "view_equipment", "create_equipment", "update_equipment",
        "view_sparepart", "create_sparepart", "update_sparepart",
        "view_reports",
        "view_document",
    ],
    "Warehouse Manager": [
        "view_warehouse", "create_warehouse", "update_warehouse", "delete_warehouse",
        "view_inventory", "receive_inventory", "issue_inventory", "transfer_inventory", "adjust_inventory",
        "view_sparepart",
        "view_reports",
        "view_document", "create_document",
    ],
    "Procurement Officer": [
        "view_procurementrequest", "create_procurementrequest", "update_procurementrequest",
        "view_supplier", "create_supplier", "update_supplier",
        "view_sparepart",
        "view_reports",
        "view_document", "create_document",
    ],
    "Viewer": [
        "view_turbine",
        "view_equipment",
        "view_sparepart",
        "view_inventory",
        "view_warehouse",
        "view_procurementrequest",
        "view_supplier",
        "view_maintenancerecord",
        "view_repairkit",
        "view_reports",
        "view_document",
        "view_user",
    ],
}

# Role descriptions
ROLE_DESCRIPTIONS = {
    "Administrator": "Full system access. Manages users, configuration, and all modules.",
    "Maintenance Manager": "Manages maintenance operations, turbines, equipment, inventory, and reports.",
    "Maintenance Engineer": "Creates and updates maintenance records, turbines, equipment, and spare parts.",
    "Mechanical Engineer": "Manages mechanical equipment and associated spare parts.",
    "Instrumentation Engineer": "Manages instrumentation equipment and associated spare parts.",
    "Piping Engineer": "Manages piping equipment and associated spare parts.",
    "Warehouse Manager": "Manages warehouses, inventory levels, receiving, issuing, and transfers.",
    "Procurement Officer": "Manages procurement requests, supplier relationships, and purchase orders.",
    "Viewer": "Read-only access to all modules. Cannot create, update, or delete records.",
}


class Command(BaseCommand):
    """Seed initial roles and permissions."""

    help = "Create initial RBAC roles and ensure all expected permissions exist."

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be created without making changes.",
        )

    def handle(self, *args, **options):
        """Execute the command."""
        dry_run = options["dry_run"]

        if dry_run:
            self.stdout.write(self.style.WARNING("DRY RUN — no changes will be made."))

        # Ensure all permissions exist
        created_perms = self._ensure_permissions(dry_run)

        # Create/update roles
        created_roles = self._create_roles(dry_run)

        self.stdout.write(
            self.style.SUCCESS(
                f"\nDone! Created {created_roles} roles, {created_perms} permissions."
            )
        )

    def _ensure_permissions(self, dry_run: bool) -> int:
        """Ensure all expected permissions exist in the auth_permission table."""
        count = 0
        for domain, perms in PERMISSION_GROUPS.items():
            # Use a generic content type for app-level permissions
            content_type, _ = ContentType.objects.get_or_create(
                app_label=domain,
                model="permission",
                defaults={"name": f"{domain} permissions"},
            )
            for codename in perms:
                exists = Permission.objects.filter(codename=codename).exists()
                if not exists:
                    if not dry_run:
                        Permission.objects.create(
                            codename=codename,
                            name=codename.replace("_", " ").title(),
                            content_type=content_type,
                        )
                    self.stdout.write(f"  + Permission: {codename}")
                    count += 1
        return count

    def _create_roles(self, dry_run: bool) -> int:
        """Create or update roles with their permissions."""
        count = 0
        for role_name, perm_list in ROLE_PERMISSIONS.items():
            role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={"description": ROLE_DESCRIPTIONS.get(role_name, ""), "active": True},
            )
            if created:
                count += 1
                self.stdout.write(f"  + Role: {role_name}")
            else:
                self.stdout.write(f"  ~ Role exists: {role_name}")

            if not dry_run:
                # Update description
                role.description = ROLE_DESCRIPTIONS.get(role_name, "")
                role.save(update_fields=["description"])

                if perm_list == "all":
                    # Administrator gets all permissions
                    all_perms = Permission.objects.all()
                else:
                    all_perms = Permission.objects.filter(codename__in=perm_list)

                role.permissions.set(all_perms, clear=True)

        return count
