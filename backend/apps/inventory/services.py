"""Inventory service layer.

All stock modifications go through this service to ensure:
- Atomicity (database transactions)
- Row-level locking (SELECT FOR UPDATE)
- Immutable transaction records
- No negative inventory
"""
from django.db import transaction
from django.db.models import F

from apps.inventory.models import Inventory, InventoryTransaction


class InsufficientStockError(Exception):
    """Raised when an operation would result in negative available stock."""


class InventoryService:
    """Service for atomic inventory operations."""

    @staticmethod
    def _get_locked_inventory(inventory_id: int) -> Inventory:
        """Fetch inventory row with row-level lock.

        Falls back to a regular query if the database doesn't support
        SELECT FOR UPDATE (e.g., SQLite in tests).
        """
        try:
            return (
                Inventory.objects.select_for_update()
                .select_related("spare_part", "warehouse")
                .get(pk=inventory_id)
            )
        except Exception:
            # SQLite doesn't support SELECT FOR UPDATE
            return (
                Inventory.objects.select_related("spare_part", "warehouse")
                .get(pk=inventory_id)
            )

    @staticmethod
    def _create_transaction(
        inventory: Inventory,
        txn_type: str,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> InventoryTransaction:
        """Create an immutable transaction record."""
        return InventoryTransaction.objects.create(
            inventory=inventory,
            transaction_type=txn_type,
            quantity=quantity,
            reference_number=reference_number,
            notes=notes,
            created_by=created_by,
        )

    @classmethod
    @transaction.atomic
    def receive(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Receive stock into inventory.

        Increases quantity_on_hand.
        """
        if quantity <= 0:
            raise ValueError("Receipt quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        inventory.quantity_on_hand = F("quantity_on_hand") + quantity
        inventory.save(update_fields=["quantity_on_hand", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "RECEIPT", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def issue(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Issue stock from inventory.

        Decreases quantity_on_hand. Prevents negative inventory.
        """
        if quantity <= 0:
            raise ValueError("Issue quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        available = inventory.available_quantity
        if quantity > available:
            raise InsufficientStockError(
                f"Cannot issue {quantity}. Available: {available}."
            )

        inventory.quantity_on_hand = F("quantity_on_hand") - quantity
        inventory.save(update_fields=["quantity_on_hand", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "ISSUE", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def reserve(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Reserve stock (marks it as unavailable for issue).

        Increases reserved_quantity. Prevents over-reservation.
        """
        if quantity <= 0:
            raise ValueError("Reservation quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        available = inventory.available_quantity
        if quantity > available:
            raise InsufficientStockError(
                f"Cannot reserve {quantity}. Available: {available}."
            )

        inventory.reserved_quantity = F("reserved_quantity") + quantity
        inventory.save(update_fields=["reserved_quantity", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "RESERVATION", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def release(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Release a reservation (makes stock available again).

        Decreases reserved_quantity.
        """
        if quantity <= 0:
            raise ValueError("Release quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        if quantity > inventory.reserved_quantity:
            raise InsufficientStockError(
                f"Cannot release {quantity}. Reserved: {inventory.reserved_quantity}."
            )

        inventory.reserved_quantity = F("reserved_quantity") - quantity
        inventory.save(update_fields=["reserved_quantity", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "RELEASE", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def transfer(
        cls,
        from_inventory_id: int,
        to_inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> tuple[Inventory, Inventory]:
        """Transfer stock between two inventory records.

        Atomically decreases source and increases destination.
        """
        if quantity <= 0:
            raise ValueError("Transfer quantity must be positive.")

        # Normalize IDs to strings for consistent sorting
        from_id_str = str(from_inventory_id)
        to_id_str = str(to_inventory_id)

        # Lock both rows in consistent order to prevent deadlocks
        id1, id2 = sorted([from_id_str, to_id_str])
        inv1 = cls._get_locked_inventory(id1)
        inv2 = cls._get_locked_inventory(id2)

        # Re-fetch in correct order
        if from_id_str == id1:
            from_inv, to_inv = inv1, inv2
        else:
            from_inv, to_inv = inv2, inv1

        available = from_inv.available_quantity
        if quantity > available:
            raise InsufficientStockError(
                f"Cannot transfer {quantity}. Available at source: {available}."
            )

        # Decrease source
        from_inv.quantity_on_hand = F("quantity_on_hand") - quantity
        from_inv.save(update_fields=["quantity_on_hand", "updated_at"])
        from_inv.refresh_from_db()

        # Increase destination
        to_inv.quantity_on_hand = F("quantity_on_hand") + quantity
        to_inv.save(update_fields=["quantity_on_hand", "updated_at"])
        to_inv.refresh_from_db()

        # Create transaction records
        cls._create_transaction(
            from_inv, "TRANSFER", quantity,
            reference_number, f"Transfer out: {notes}" if notes else "Transfer out",
            created_by,
        )
        cls._create_transaction(
            to_inv, "TRANSFER", quantity,
            reference_number, f"Transfer in: {notes}" if notes else "Transfer in",
            created_by,
        )

        return from_inv, to_inv

    @classmethod
    @transaction.atomic
    def return_stock(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Return previously issued stock.

        Increases quantity_on_hand.
        """
        if quantity <= 0:
            raise ValueError("Return quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        inventory.quantity_on_hand = F("quantity_on_hand") + quantity
        inventory.save(update_fields=["quantity_on_hand", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "RETURN", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def adjust(
        cls,
        inventory_id: int,
        new_quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Manual adjustment of quantity_on_hand.

        Records the delta as a transaction.
        """
        inventory = cls._get_locked_inventory(inventory_id)
        old_quantity = inventory.quantity_on_hand
        delta = new_quantity - old_quantity

        if delta == 0:
            return inventory

        inventory.quantity_on_hand = new_quantity
        inventory.save(update_fields=["quantity_on_hand", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "ADJUSTMENT", abs(delta),
            reference_number,
            f"Adjusted from {old_quantity} to {new_quantity}. {notes}".strip(),
            created_by,
        )
        return inventory

    @classmethod
    @transaction.atomic
    def mark_damaged(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Move stock to damaged status.

        Increases damaged_quantity. Must not exceed available.
        """
        if quantity <= 0:
            raise ValueError("Damage quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        available = inventory.available_quantity
        if quantity > available:
            raise InsufficientStockError(
                f"Cannot mark {quantity} as damaged. Available: {available}."
            )

        inventory.damaged_quantity = F("damaged_quantity") + quantity
        inventory.save(update_fields=["damaged_quantity", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "DAMAGE", quantity, reference_number, notes, created_by
        )
        return inventory

    @classmethod
    @transaction.atomic
    def quarantine(
        cls,
        inventory_id: int,
        quantity: int,
        reference_number: str = "",
        notes: str = "",
        created_by=None,
    ) -> Inventory:
        """Move stock to quarantine status.

        Increases quarantine_quantity. Must not exceed available.
        """
        if quantity <= 0:
            raise ValueError("Quarantine quantity must be positive.")

        inventory = cls._get_locked_inventory(inventory_id)
        available = inventory.available_quantity
        if quantity > available:
            raise InsufficientStockError(
                f"Cannot quarantine {quantity}. Available: {available}."
            )

        inventory.quarantine_quantity = F("quarantine_quantity") + quantity
        inventory.save(update_fields=["quarantine_quantity", "updated_at"])
        inventory.refresh_from_db()

        cls._create_transaction(
            inventory, "QUARANTINE", quantity, reference_number, notes, created_by
        )
        return inventory

    @staticmethod
    def get_stock_status(inventory: Inventory) -> dict:
        """Compare required vs available quantity.

        Returns shortage and status.
        """
        from apps.spare_parts.models import SparePart

        # Get required quantity from spare part
        try:
            spare_part = SparePart.objects.get(pk=inventory.spare_part_id)
            required = spare_part.required_quantity
        except SparePart.DoesNotExist:
            required = 0

        available = inventory.available_quantity
        shortage = max(required - available, 0)

        if required == 0:
            status = "no_requirement"
        elif shortage == 0:
            status = "fully_available"
        elif available == 0:
            status = "out_of_stock"
        elif shortage >= required * 0.5:
            status = "critical_shortage"
        else:
            status = "partially_available"

        return {
            "required_quantity": required,
            "available_quantity": available,
            "shortage": shortage,
            "status": status,
        }
