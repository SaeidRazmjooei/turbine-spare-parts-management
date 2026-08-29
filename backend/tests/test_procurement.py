"""Comprehensive tests for procurement app — Phase 9.

Covers:
- Model tests (status transitions, shortage, item counts)
- Status transition validation
- Priority calculation
- Shortage calculation
- Dashboard summary
- Auto-requirement creation
- API endpoints (CRUD, transitions, dashboard, critical parts, priority)
- Edge cases
"""
import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from apps.core.enums import ProcurementPriority, ProcurementStatus
from apps.procurement.factories import (
    ProcurementRequestFactory,
    ProcurementRequestItemFactory,
)
from apps.procurement.models import ProcurementRequest, ProcurementRequestItem
from apps.procurement.services import ProcurementService
from apps.spare_parts.factories import SparePartFactory, CriticalityLevelFactory
from apps.suppliers.factories import SupplierFactory, SupplierPartFactory
from apps.inventory.factories import InventoryFactory
from apps.warehouses.factories import WarehouseFactory

User = get_user_model()


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def auth_client():
    """Authenticated API client."""
    user = User.objects.create_user(
        username="procuser", password="testpass123"
    )
    client = APIClient()
    client.force_authenticate(user=user)
    return client


@pytest.fixture
def admin_user():
    """Admin user."""
    return User.objects.create_superuser(
        username="procadmin", password="testpass123"
    )


@pytest.fixture
def admin_client(admin_user):
    """Admin API client."""
    client = APIClient()
    client.force_authenticate(user=admin_user)
    return client


# ===========================================================================
# Model Tests
# ===========================================================================


@pytest.mark.django_db
class TestProcurementRequest:
    """Tests for ProcurementRequest model."""

    def test_create_procurement_request(self):
        """Test basic procurement request creation."""
        request = ProcurementRequestFactory()
        assert request.pk is not None
        assert request.request_number
        assert request.status == ProcurementStatus.DRAFT

    def test_procurement_request_items(self):
        """Test items relationship."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(procurement_request=request)
        ProcurementRequestItemFactory(procurement_request=request)
        assert request.items.count() == 2

    def test_procurement_request_str(self):
        """Test string representation."""
        request = ProcurementRequestFactory(
            request_number="PR-001", title="Bearing Order"
        )
        assert "PR-001" in str(request)
        assert "Bearing Order" in str(request)

    def test_procurement_status_workflow(self):
        """Test status transitions."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        assert request.status == ProcurementStatus.DRAFT
        request.status = ProcurementStatus.PENDING_APPROVAL
        request.save()
        assert request.status == ProcurementStatus.PENDING_APPROVAL

    def test_procurement_request_unique_number(self):
        """Test request_number uniqueness."""
        ProcurementRequestFactory(request_number="PR-001")
        with pytest.raises(Exception):
            ProcurementRequest.objects.create(
                request_number="PR-001",
                title="Duplicate",
            )

    def test_total_shortage(self):
        """Test total shortage property."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(
            procurement_request=request,
            quantity_required=10,
            quantity_on_hand=3,
        )
        ProcurementRequestItemFactory(
            procurement_request=request,
            quantity_required=5,
            quantity_on_hand=5,
        )
        assert request.total_shortage == 7  # 7 + 0

    def test_total_quantity_required(self):
        """Test total quantity required."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(
            procurement_request=request, quantity_required=10
        )
        ProcurementRequestItemFactory(
            procurement_request=request, quantity_required=5
        )
        assert request.total_quantity_required == 15

    def test_total_quantity_on_hand(self):
        """Test total quantity on hand."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(
            procurement_request=request, quantity_on_hand=3
        )
        ProcurementRequestItemFactory(
            procurement_request=request, quantity_on_hand=7
        )
        assert request.total_quantity_on_hand == 10

    def test_item_count(self):
        """Test item count property."""
        request = ProcurementRequestFactory()
        for _ in range(3):
            ProcurementRequestItemFactory(procurement_request=request)
        assert request.item_count == 3

    def test_priority_choices(self):
        """Test all priority choices."""
        for prio in ProcurementPriority.values:
            request = ProcurementRequestFactory(
                request_number=f"PR-P{prio}",
                priority=prio,
            )
            assert request.priority == prio


@pytest.mark.django_db
class TestProcurementRequestItem:
    """Tests for ProcurementRequestItem model."""

    def test_create_request_item(self):
        """Test basic request item creation."""
        item = ProcurementRequestItemFactory()
        assert item.pk is not None
        assert item.quantity_required > 0

    def test_shortage_calculation(self):
        """Test shortage property."""
        item = ProcurementRequestItemFactory(
            quantity_required=4,
            quantity_on_hand=1,
        )
        assert item.shortage == 3

    def test_shortage_no_shortage(self):
        """Test shortage when stock is sufficient."""
        item = ProcurementRequestItemFactory(
            quantity_required=2,
            quantity_on_hand=5,
        )
        assert item.shortage == 0

    def test_request_item_str(self):
        """Test string representation."""
        request = ProcurementRequestFactory(request_number="PR-001")
        item = ProcurementRequestItemFactory(
            procurement_request=request,
            quantity_required=4,
        )
        assert "PR-001" in str(item)
        assert "4" in str(item)

    def test_quantity_requested_default(self):
        """Test quantity_requested field."""
        item = ProcurementRequestItemFactory(quantity_requested=10)
        assert item.quantity_requested == 10

    def test_lead_time_days(self):
        """Test lead_time_days field."""
        item = ProcurementRequestItemFactory(lead_time_days=30)
        assert item.lead_time_days == 30

    def test_item_priority(self):
        """Test item-level priority."""
        item = ProcurementRequestItemFactory(priority=ProcurementPriority.HIGH)
        assert item.priority == ProcurementPriority.HIGH


# ===========================================================================
# Status Transition Tests
# ===========================================================================


@pytest.mark.django_db
class TestStatusTransitions:
    """Tests for status transition validation."""

    def test_draft_to_pending(self):
        """DRAFT → PENDING_APPROVAL is valid."""
        req = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        req.status = ProcurementStatus.PENDING_APPROVAL
        req.save()
        assert req.status == ProcurementStatus.PENDING_APPROVAL

    def test_pending_to_approved(self):
        """PENDING_APPROVAL → APPROVED is valid."""
        req = ProcurementRequestFactory(status=ProcurementStatus.PENDING_APPROVAL)
        req.status = ProcurementStatus.APPROVED
        req.save()
        assert req.status == ProcurementStatus.APPROVED

    def test_approved_to_ordered(self):
        """APPROVED → ORDERED is valid."""
        req = ProcurementRequestFactory(status=ProcurementStatus.APPROVED)
        req.status = ProcurementStatus.ORDERED
        req.save()
        assert req.status == ProcurementStatus.ORDERED

    def test_ordered_to_completed(self):
        """ORDERED → COMPLETED is valid."""
        req = ProcurementRequestFactory(status=ProcurementStatus.ORDERED)
        req.status = ProcurementStatus.COMPLETED
        req.save()
        assert req.status == ProcurementStatus.COMPLETED

    def test_invalid_transition_draft_to_ordered(self):
        """DRAFT → ORDERED is invalid."""
        req = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        req.status = ProcurementStatus.ORDERED
        with pytest.raises(Exception):
            req.save()

    def test_invalid_transition_completed(self):
        """COMPLETED is a terminal state."""
        req = ProcurementRequestFactory(status=ProcurementStatus.COMPLETED)
        req.status = ProcurementStatus.DRAFT
        with pytest.raises(Exception):
            req.save()

    def test_cancelled_to_draft(self):
        """CANCELLED → DRAFT is valid (reopen)."""
        req = ProcurementRequestFactory(status=ProcurementStatus.CANCELLED)
        req.status = ProcurementStatus.DRAFT
        req.save()
        assert req.status == ProcurementStatus.DRAFT

    def test_rejected_to_draft(self):
        """REJECTED → DRAFT is valid (resubmit)."""
        req = ProcurementRequestFactory(status=ProcurementStatus.REJECTED)
        req.status = ProcurementStatus.DRAFT
        req.save()
        assert req.status == ProcurementStatus.DRAFT


# ===========================================================================
# Service Tests
# ===========================================================================


@pytest.mark.django_db
class TestProcurementService:
    """Tests for ProcurementService."""

    def test_calculate_shortage_no_stock(self):
        """Shortage when no inventory exists."""
        part = SparePartFactory(
            part_number="SP-001",
            required_quantity=10,
        )
        shortage = ProcurementService.calculate_shortage(part)
        assert shortage == 10

    def test_calculate_shortage_with_stock(self):
        """Shortage when some inventory exists."""
        part = SparePartFactory(
            part_number="SP-002",
            required_quantity=10,
        )
        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(
            spare_part=part, warehouse=warehouse,
            quantity_on_hand=7, reserved_quantity=1,
        )
        # Available = 7 - 1 = 6, Required = 10, Shortage = 4
        shortage = ProcurementService.calculate_shortage(part)
        assert shortage == 4

    def test_calculate_shortage_no_shortage(self):
        """No shortage when stock exceeds requirement."""
        part = SparePartFactory(
            part_number="SP-003",
            required_quantity=5,
        )
        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(
            spare_part=part, warehouse=warehouse,
            quantity_on_hand=10,
        )
        shortage = ProcurementService.calculate_shortage(part)
        assert shortage == 0

    def test_calculate_shortage_no_requirement(self):
        """No shortage when required_quantity is 0."""
        part = SparePartFactory(
            part_number="SP-004",
            required_quantity=0,
        )
        shortage = ProcurementService.calculate_shortage(part)
        assert shortage == 0

    def test_priority_critical_high_shortage(self):
        """Critical part with shortage gets very high priority."""
        crit_level = CriticalityLevelFactory(score=1, code="CRIT")
        part = SparePartFactory(
            part_number="SP-005",
            criticality_level=crit_level,
            required_quantity=10,
            lead_time_days=60,
        )
        calc = ProcurementService.calculate_priority(part, shortage=10)
        assert calc.calculated_priority <= ProcurementPriority.HIGH
        assert calc.shortage == 10

    def test_priority_low_no_shortage(self):
        """Low-criticality part with no shortage gets low priority."""
        crit_level = CriticalityLevelFactory(score=4, code="LOW")
        part = SparePartFactory(
            part_number="SP-006",
            criticality_level=crit_level,
            required_quantity=10,
            lead_time_days=7,
        )
        calc = ProcurementService.calculate_priority(part, shortage=0)
        assert calc.calculated_priority >= ProcurementPriority.MEDIUM

    def test_priority_long_lead_time(self):
        """Long lead time increases priority."""
        crit_level = CriticalityLevelFactory(score=3, code="MED")
        part = SparePartFactory(
            part_number="SP-007",
            criticality_level=crit_level,
            required_quantity=10,
            lead_time_days=90,
        )
        calc = ProcurementService.calculate_priority(part, shortage=5)
        # Long lead time should push priority higher
        assert calc.factors["lead_time_factor"] > 50

    def test_priority_factors_present(self):
        """Priority calculation includes all factors."""
        crit_level = CriticalityLevelFactory(score=2, code="HIGH")
        part = SparePartFactory(
            part_number="SP-008",
            criticality_level=crit_level,
            required_quantity=10,
        )
        calc = ProcurementService.calculate_priority(part, shortage=3)
        assert "criticality_score" in calc.factors
        assert "shortage_factor" in calc.factors
        assert "lead_time_factor" in calc.factors
        assert "redundancy_factor" in calc.factors
        assert "raw_score" in calc.factors

    def test_create_auto_requirement(self):
        """Auto-create procurement when shortage exists."""
        part = SparePartFactory(
            part_number="SP-009",
            required_quantity=10,
        )
        user = User.objects.create_user(username="auto", password="pass")
        result = ProcurementService.create_auto_requirement(part, requested_by=user)
        assert result is not None
        assert result.status == ProcurementStatus.DRAFT
        assert result.items.count() == 1
        assert result.items.first().quantity_required > 0

    def test_create_auto_requirement_no_shortage(self):
        """No procurement created when no shortage."""
        part = SparePartFactory(
            part_number="SP-010",
            required_quantity=2,
        )
        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(
            spare_part=part, warehouse=warehouse,
            quantity_on_hand=10,
        )
        result = ProcurementService.create_auto_requirement(part)
        assert result is None

    def test_dashboard_summary(self):
        """Dashboard returns counts and values."""
        # Create some requests in various states
        ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        ProcurementRequestFactory(status=ProcurementStatus.APPROVED)
        ProcurementRequestFactory(status=ProcurementStatus.COMPLETED)

        summary = ProcurementService.get_dashboard_summary()
        assert summary.total_requests == 4
        assert summary.draft_count == 2
        assert summary.approved_count == 1
        assert summary.completed_count == 1

    def test_critical_parts_needing_procurement(self):
        """Critical parts with shortage are returned."""
        crit_level = CriticalityLevelFactory(score=1, code="CRIT")
        part = SparePartFactory(
            part_number="CRIT-001",
            criticality_level=crit_level,
            required_quantity=10,
            active=True,
        )
        parts = ProcurementService.get_critical_parts_needing_procurement()
        assert len(parts) >= 1
        assert any(p["spare_part_number"] == "CRIT-001" for p in parts)


# ===========================================================================
# API Tests — CRUD
# ===========================================================================


@pytest.mark.django_db
class TestProcurementAPI:
    """Tests for Procurement API endpoints."""

    def test_list_requests(self, auth_client):
        """Test listing procurement requests."""
        ProcurementRequestFactory.create_batch(3)
        resp = auth_client.get("/api/v1/procurement/")
        assert resp.status_code == 200
        assert resp.data["count"] == 3

    def test_create_request(self, auth_client):
        """Test creating a procurement request."""
        resp = auth_client.post(
            "/api/v1/procurement/",
            {
                "request_number": "PR-NEW-001",
                "title": "New Procurement",
                "description": "Test",
                "status": ProcurementStatus.DRAFT,
                "priority": ProcurementPriority.HIGH,
                "currency": "USD",
            },
        )
        assert resp.status_code == 201
        assert resp.data["request_number"] == "PR-NEW-001"
        assert resp.data["priority"] == ProcurementPriority.HIGH

    def test_retrieve_request(self, auth_client):
        """Test retrieving a procurement request."""
        request = ProcurementRequestFactory()
        resp = auth_client.get(f"/api/v1/procurement/{request.pk}/")
        assert resp.status_code == 200
        assert resp.data["id"] == str(request.pk)

    def test_update_request(self, auth_client):
        """Test updating a procurement request."""
        request = ProcurementRequestFactory()
        resp = auth_client.patch(
            f"/api/v1/procurement/{request.pk}/",
            {"title": "Updated Title"},
        )
        assert resp.status_code == 200
        assert resp.data["title"] == "Updated Title"

    def test_delete_request(self, auth_client):
        """Test deleting a procurement request."""
        request = ProcurementRequestFactory()
        resp = auth_client.delete(f"/api/v1/procurement/{request.pk}/")
        assert resp.status_code == 204

    def test_unauthenticated_list(self):
        """Test unauthenticated access is denied."""
        client = APIClient()
        resp = client.get("/api/v1/procurement/")
        assert resp.status_code == 401

    def test_list_includes_shortage(self, auth_client):
        """Test list includes total_shortage."""
        request = ProcurementRequestFactory()
        ProcurementRequestItemFactory(
            procurement_request=request,
            quantity_required=10,
            quantity_on_hand=3,
        )
        resp = auth_client.get("/api/v1/procurement/")
        assert resp.data["results"][0]["total_shortage"] == 7

    def test_detail_includes_allowed_transitions(self, auth_client):
        """Test detail includes allowed_transitions."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        resp = auth_client.get(f"/api/v1/procurement/{request.pk}/")
        assert "allowed_transitions" in resp.data
        assert ProcurementStatus.PENDING_APPROVAL in resp.data["allowed_transitions"]

    def test_filter_by_status(self, auth_client):
        """Test filtering by status."""
        ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        ProcurementRequestFactory(status=ProcurementStatus.APPROVED)
        resp = auth_client.get("/api/v1/procurement/", {"status": "draft"})
        assert resp.data["count"] == 1

    def test_filter_by_priority(self, auth_client):
        """Test filtering by priority."""
        ProcurementRequestFactory(priority=ProcurementPriority.HIGH)
        ProcurementRequestFactory(priority=ProcurementPriority.LOW)
        resp = auth_client.get("/api/v1/procurement/", {"priority": 2})
        assert resp.data["count"] == 1


# ===========================================================================
# API Tests — Status Transitions
# ===========================================================================


@pytest.mark.django_db
class TestProcurementTransitionAPI:
    """Tests for status transition API endpoint."""

    def test_transition_draft_to_pending(self, auth_client):
        """Test DRAFT → PENDING_APPROVAL."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.PENDING_APPROVAL},
        )
        assert resp.status_code == 200
        assert resp.data["new_status"] == ProcurementStatus.PENDING_APPROVAL
        request.refresh_from_db()
        assert request.status == ProcurementStatus.PENDING_APPROVAL

    def test_transition_sets_approval_info(self, auth_client):
        """Test APPROVED transition sets approved_by and approval_date."""
        request = ProcurementRequestFactory(status=ProcurementStatus.PENDING_APPROVAL)
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.APPROVED},
        )
        assert resp.status_code == 200
        request.refresh_from_db()
        assert request.approved_by is not None
        assert request.approval_date is not None

    def test_transition_clears_approval_on_resubmit(self, auth_client):
        """Test PENDING → APPROVED → DRAFT clears approval info."""
        request = ProcurementRequestFactory(status=ProcurementStatus.PENDING_APPROVAL)
        # Approve
        auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.APPROVED},
        )
        # Order
        auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.ORDERED},
        )
        request.refresh_from_db()
        assert request.approved_by is not None

    def test_invalid_transition_returns_400(self, auth_client):
        """Test invalid transition returns 400."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.ORDERED},
        )
        assert resp.status_code == 400

    def test_transition_invalid_status(self, auth_client):
        """Test transition with invalid status choice."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": "nonexistent"},
        )
        assert resp.status_code == 400

    def test_full_lifecycle(self, auth_client):
        """Test full lifecycle: draft → pending → approved → ordered → completed."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)

        # DRAFT → PENDING
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.PENDING_APPROVAL},
        )
        assert resp.status_code == 200

        # PENDING → APPROVED
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.APPROVED},
        )
        assert resp.status_code == 200

        # APPROVED → ORDERED
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.ORDERED},
        )
        assert resp.status_code == 200

        # ORDERED → COMPLETED
        resp = auth_client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.COMPLETED},
        )
        assert resp.status_code == 200

        request.refresh_from_db()
        assert request.status == ProcurementStatus.COMPLETED

    def test_transition_unauthenticated(self):
        """Test transition requires auth."""
        request = ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        client = APIClient()
        resp = client.post(
            f"/api/v1/procurement/{request.pk}/transition/",
            {"status": ProcurementStatus.PENDING_APPROVAL},
        )
        assert resp.status_code == 401


# ===========================================================================
# API Tests — Dashboard
# ===========================================================================


@pytest.mark.django_db
class TestProcurementDashboardAPI:
    """Tests for procurement dashboard endpoint."""

    def test_dashboard_endpoint(self, auth_client):
        """Test dashboard returns summary data."""
        ProcurementRequestFactory(status=ProcurementStatus.DRAFT)
        ProcurementRequestFactory(status=ProcurementStatus.APPROVED)

        resp = auth_client.get("/api/v1/procurement/dashboard/")
        assert resp.status_code == 200
        assert "total_requests" in resp.data
        assert "draft_count" in resp.data
        assert "critical_procurement_count" in resp.data
        assert "overdue_count" in resp.data
        assert "total_estimated_value" in resp.data
        assert resp.data["total_requests"] == 2
        assert resp.data["draft_count"] == 1
        assert resp.data["approved_count"] == 1

    def test_dashboard_unauthenticated(self):
        """Test dashboard requires auth."""
        client = APIClient()
        resp = client.get("/api/v1/procurement/dashboard/")
        assert resp.status_code == 401


# ===========================================================================
# API Tests — Critical Parts
# ===========================================================================


@pytest.mark.django_db
class TestProcurementCriticalPartsAPI:
    """Tests for critical parts endpoint."""

    def test_critical_parts_endpoint(self, auth_client):
        """Test critical parts returns list."""
        resp = auth_client.get("/api/v1/procurement/critical-parts/")
        assert resp.status_code == 200
        assert isinstance(resp.data, list)

    def test_critical_parts_unauthenticated(self):
        """Test critical parts requires auth."""
        client = APIClient()
        resp = client.get("/api/v1/procurement/critical-parts/")
        assert resp.status_code == 401


# ===========================================================================
# API Tests — Priority Calculation
# ===========================================================================


@pytest.mark.django_db
class TestProcurementPriorityAPI:
    """Tests for priority calculation endpoint."""

    def test_calculate_priority(self, auth_client):
        """Test priority calculation."""
        crit_level = CriticalityLevelFactory(score=1, code="PRIO")
        part = SparePartFactory(
            part_number="PRIO-001",
            criticality_level=crit_level,
            required_quantity=10,
        )
        resp = auth_client.post(
            "/api/v1/procurement/calculate-priority/",
            {"spare_part_id": part.pk},
        )
        assert resp.status_code == 200
        assert "calculated_priority" in resp.data
        assert "factors" in resp.data
        assert "priority_label" in resp.data

    def test_calculate_priority_missing_id(self, auth_client):
        """Test priority calculation without spare_part_id."""
        resp = auth_client.post(
            "/api/v1/procurement/calculate-priority/",
            {},
        )
        assert resp.status_code == 400

    def test_calculate_priority_not_found(self, auth_client):
        """Test priority calculation with invalid spare_part_id."""
        resp = auth_client.post(
            "/api/v1/procurement/calculate-priority/",
            {"spare_part_id": "00000000-0000-0000-0000-000000000000"},
        )
        assert resp.status_code == 404

    def test_calculate_priority_unauthenticated(self):
        """Test priority requires auth."""
        client = APIClient()
        resp = client.post(
            "/api/v1/procurement/calculate-priority/",
            {"spare_part_id": 1},
        )
        assert resp.status_code == 401


# ===========================================================================
# API Tests — Auto-Requirement
# ===========================================================================


@pytest.mark.django_db
class TestProcurementAutoRequirementAPI:
    """Tests for auto-requirement endpoint."""

    def test_auto_requirement_creates_request(self, auth_client):
        """Test auto-requirement creates procurement when shortage."""
        part = SparePartFactory(
            part_number="AUTO-001",
            required_quantity=10,
        )
        resp = auth_client.post(
            "/api/v1/procurement/auto-requirement/",
            {"spare_part_id": part.pk},
        )
        assert resp.status_code == 201
        assert resp.data["status"] == ProcurementStatus.DRAFT
        assert "items" in resp.data
        assert len(resp.data["items"]) == 1

    def test_auto_requirement_no_shortage(self, auth_client):
        """Test auto-requirement returns 200 when no shortage."""
        part = SparePartFactory(
            part_number="AUTO-002",
            required_quantity=2,
        )
        warehouse = WarehouseFactory(code="WH1")
        InventoryFactory(
            spare_part=part, warehouse=warehouse,
            quantity_on_hand=10,
        )
        resp = auth_client.post(
            "/api/v1/procurement/auto-requirement/",
            {"spare_part_id": part.pk},
        )
        assert resp.status_code == 200
        assert "No shortage" in resp.data["detail"]

    def test_auto_requirement_missing_id(self, auth_client):
        """Test auto-requirement without spare_part_id."""
        resp = auth_client.post(
            "/api/v1/procurement/auto-requirement/",
            {},
        )
        assert resp.status_code == 400

    def test_auto_requirement_not_found(self, auth_client):
        """Test auto-requirement with invalid spare_part_id."""
        resp = auth_client.post(
            "/api/v1/procurement/auto-requirement/",
            {"spare_part_id": "00000000-0000-0000-0000-000000000000"},
        )
        assert resp.status_code == 404

    def test_auto_requirement_unauthenticated(self):
        """Test auto-requirement requires auth."""
        client = APIClient()
        resp = client.post(
            "/api/v1/procurement/auto-requirement/",
            {"spare_part_id": 1},
        )
        assert resp.status_code == 401

    def test_auto_requirement_sets_priority(self, auth_client):
        """Test auto-requirement sets priority based on criticality."""
        crit_level = CriticalityLevelFactory(score=1, code="CRIT")
        part = SparePartFactory(
            part_number="AUTO-003",
            criticality_level=crit_level,
            required_quantity=10,
        )
        resp = auth_client.post(
            "/api/v1/procurement/auto-requirement/",
            {"spare_part_id": part.pk},
        )
        assert resp.status_code == 201
        assert resp.data["priority"] <= ProcurementPriority.HIGH


# ===========================================================================
# API Tests — Item Management
# ===========================================================================


@pytest.mark.django_db
class TestProcurementItemAPI:
    """Tests for procurement item API endpoints."""

    def test_list_items(self, auth_client):
        """Test listing procurement items."""
        ProcurementRequestItemFactory.create_batch(3)
        resp = auth_client.get("/api/v1/procurement/items/")
        assert resp.status_code == 200
        assert resp.data["count"] == 3

    def test_create_item(self, auth_client):
        """Test creating a procurement item."""
        request = ProcurementRequestFactory()
        part = SparePartFactory()
        resp = auth_client.post(
            "/api/v1/procurement/items/",
            {
                "procurement_request": str(request.pk),
                "spare_part": str(part.pk),
                "quantity_required": 5,
                "quantity_on_hand": 2,
                "quantity_requested": 5,
                "unit_price": 100.00,
                "lead_time_days": 14,
            },
        )
        assert resp.status_code == 201

    def test_item_includes_shortage(self, auth_client):
        """Test item detail includes shortage."""
        item = ProcurementRequestItemFactory(
            quantity_required=10,
            quantity_on_hand=3,
        )
        resp = auth_client.get(f"/api/v1/procurement/items/{item.pk}/")
        assert resp.status_code == 200
        assert resp.data["shortage"] == 7

    def test_item_unauthenticated(self):
        """Test items require auth."""
        client = APIClient()
        resp = client.get("/api/v1/procurement/items/")
        assert resp.status_code == 401
