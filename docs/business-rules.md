# Business Rules – Turbine Spare Parts & Inventory Management System

## Overview

This document captures the core business rules that govern the turbine spare parts and inventory management domain. These rules must be enforced in both backend (Django) and frontend (Vue) implementations.

---

## 1. Spare Part Management

### 1.1 Part Number Uniqueness
- Every spare part has a **unique part number** (system-wide).
- Part numbers are case-insensitive and cannot be reused even after soft deletion.

### 1.2 Criticality Classification
Every spare part must be assigned a criticality level:
| Level | Name | Restocking Priority | Approval Required |
|-------|------|---------------------|-------------------|
| 1 | Critical | Immediate (auto-reorder) | Manager + Engineering |
| 2 | High | Within 24 hours | Manager |
| 3 | Medium | Within 1 week | Standard |
| 4 | Low | As available | None |

### 1.3 Stock Levels
- **min_stock_level**: Minimum quantity before reorder alert triggers
- **max_stock_level**: Maximum capacity; no more stock can be received
- **reorder_point**: Quantity threshold that triggers a procurement suggestion
- Constraint: `min_stock_level ≤ reorder_point ≤ max_stock_level`

### 1.4 Alternative Parts
- A spare part can have multiple alternatives (substitutes).
- Alternatives must be of the same category and compatible discipline.
- Circular references are not allowed (A ↔ B alternates).

---

## 2. Inventory Management

### 2.1 Stock Transactions
All stock changes MUST go through `InventoryTransaction`:
| Type | Direction | Effect |
|------|-----------|--------|
| Receipt | In | `quantity_on_hand += quantity` |
| Issue | Out | `quantity_on_hand -= quantity` |
| Transfer | Between warehouses | Decrements source, increments destination |
| Adjustment | Manual | Directly sets new `quantity_on_hand` |
| Return | In | `quantity_on_hand += quantity` |
| Write-Off | Out | `quantity_on_hand -= quantity` (with reason required) |
| Count | Audit | Compares physical vs. recorded, creates adjustment if different |

### 2.2 Stock Availability
- `quantity_available = quantity_on_hand - quantity_reserved`
- Stock **cannot be issued** if `quantity_available < requested_quantity`
- Reserved stock is held for approved procurement or maintenance requests

### 2.3 Stock Locking
- Write transactions (`issue`, `transfer`, `write_off`) use database-level row locking to prevent double-spending.
- Optimistic concurrency: `updated_at` is checked on write.

### 2.4 Negative Stock Prevention
- At no point may `quantity_on_hand` go below zero.
- Database check constraint: `quantity_on_hand >= 0`
- Application-level check before transaction commit.

### 2.5 Stock Alerts
Low-stock alerts trigger when:
1. `quantity_on_hand ≤ reorder_point` → Reorder suggestion
2. `quantity_on_hand ≤ min_stock_level` → Low stock warning
3. `quantity_on_hand = 0` → Out of stock alert

---

## 3. Warehouse Management

### 3.1 Warehouse Hierarchy
```
Warehouse
└── WarehouseLocation (aisle/bay/shelf/bin)
```
- Each warehouse has named locations for precise stock tracking.
- A spare part's inventory is tracked per warehouse + location combination.
- A unique constraint prevents duplicate inventory records for the same part, warehouse, and location.

### 3.2 Transfers
- Inter-warehouse transfers create two linked transactions (issue from source, receipt at destination).
- Both transactions must succeed atomically (database transaction).
- Transfers require a reference number and notes.

---

## 4. Procurement

### 4.1 Request Lifecycle
```
Draft → Pending Approval → Approved → In Progress → Completed
         ↓                  ↓
      Rejected           Cancelled
```

### 4.2 Approval Rules
| Total Value | Approval Required |
|-------------|-------------------|
| < $1,000 | Team Lead |
| $1,000 – $10,000 | Department Manager |
| $10,000 – $50,000 | Director |
| > $50,000 | VP + Finance |

### 4.3 Auto-Approval
- Procurement requests for **Critical** spare parts under $500 auto-approve (if configured).

### 4.4 Reorder Suggestions
- The system generates reorder suggestions when stock falls below `reorder_point`.
- Suggestions include: part details, current stock, preferred supplier, estimated cost.

---

## 5. Supplier Management

### 5.1 Preferred Suppliers
- Each spare part can have a preferred supplier.
- When auto-generating procurement requests, the preferred supplier is used.

### 5.2 Supplier Rating
- Suppliers are rated on: quality, delivery time, price competitiveness.
- Rating affects procurement suggestion ordering.

---

## 6. Maintenance

### 6.1 Maintenance Types
- **Preventive**: Scheduled based on time or operating hours
- **Corrective**: Triggered by equipment failure
- **Predictive**: Based on condition monitoring data

### 6.2 Spare Part Consumption
- Maintenance records track which spare parts were consumed.
- Consumption creates `Issue` transactions in inventory.
- Parts are reserved when maintenance is scheduled; released if cancelled.

---

## 7. Repair Kits

### 7.1 Kit Definition
- A repair kit groups spare parts needed for a specific repair procedure.
- Each kit has a name, description, and target equipment/discipline.

### 7.2 Kit Contents
- Kit items reference spare parts with required quantities.
- When a kit is "used," all items are issued from inventory atomically.
- If any item is out of stock, the kit cannot be used (all-or-nothing).

---

## 8. Documents

### 8.1 File Storage
- Documents are attached to any entity via generic relations (content_type + object_id).
- Supported types: drawings, manuals, specifications, certificates, photos, reports.

### 8.2 Access Control
- Documents inherit the permissions of their parent entity.
- Confidential documents (e.g., supplier contracts) require elevated permissions.

---

## 9. Audit Trail

### 9.1 What is Audited
Every create, update, delete, and significant action is logged:
- **User**: Who performed the action
- **Action**: create, update, delete, view, export, approve, reject
- **Entity**: Which record was affected
- **Changes**: Before/after values for updates
- **Timestamp**: When the action occurred
- **IP Address**: Client IP for security

### 9.2 Immutability
- Audit logs are append-only; they cannot be edited or deleted.
- Audit records use UUID primary keys and no soft deletion.

---

## 10. Notifications

### 10.1 Trigger Events
| Event | Notification Type | Recipients |
|-------|-------------------|------------|
| Low stock alert | Warning | Warehouse Manager, Procurement |
| Procurement approval needed | Task | Approver |
| Maintenance scheduled | Reminder | Technician, Supervisor |
| Stock received | Info | Requester |
| Document uploaded | Info | Entity owner |

### 10.2 Notification Preferences
- Users can configure which notifications they receive.
- Critical alerts cannot be disabled.

---

## 11. Access Control Rules

| Role | Permissions |
|------|-------------|
| **Admin** | Full access to everything |
| **Manager** | Approve procurement, manage users, view reports |
| **Engineer** | Manage turbines/equipment, view inventory, request procurement |
| **Warehouse Manager** | Full inventory management, receive/issue stock |
| **Technician** | View inventory, request parts, log maintenance |
| **Procurement Officer** | Manage suppliers, create/approve procurement |
| **Viewer** | Read-only access to all modules |
