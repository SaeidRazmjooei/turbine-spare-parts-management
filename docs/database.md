# Database Design – Turbine Spare Parts & Inventory Management System

## Overview

The database uses **PostgreSQL 16** with a normalized relational design. The schema is managed via Django migrations, with shared abstract base models providing consistent behavior across all entities.

## Design Principles

1. **Normalization**: 3NF minimum; avoid data duplication
2. **Referential Integrity**: Enforced via foreign keys, unique constraints, and check constraints
3. **Soft Deletion**: Critical business entities use `is_deleted` + `deleted_at` instead of hard deletes
4. **Audit Trail**: All records track `created_by`, `last_modified_by`, `created_at`, `updated_at`
5. **UUID Primary Keys**: Used for public-facing entities to prevent enumeration
6. **Indexing**: Strategic indexes on frequently queried fields and foreign keys

## Abstract Base Models (`apps.core.models`)

All domain models inherit from one of these base classes:

```
TimeStampedModel
├── created_at (DateTime, auto, indexed)
└── updated_at (DateTime, auto)

SoftDeleteModel
├── is_deleted (Boolean, indexed)
└── deleted_at (DateTime, nullable)

UUIDModel
└── id (UUID, primary key)

AuditableModel(TimeStampedModel)
├── created_by (FK → User, nullable)
└── last_modified_by (FK → User, nullable)

BaseModel(AuditableModel, SoftDeleteModel)  ← most common
BaseModelUUID(UUIDModel, AuditableModel, SoftDeleteModel)
```

## Entity Relationship Summary

### Core Entities

| Entity | PK Type | Key Relationships |
|--------|---------|-------------------|
| **User** | UUID | roles (M2M → Role) |
| **Role** | UUID | permissions (M2M → auth.Permission) |
| **Turbine** | UUID | systems (FK), equipment (FK) |
| **TurbineSystem** | UUID | turbine (FK) |
| **Equipment** | UUID | turbine (FK), components (FK) |
| **EquipmentComponent** | UUID | equipment (FK) |
| **Discipline** | UUID | — (lookup table) |
| **Category** | UUID | parent (self-FK) |
| **Subcategory** | UUID | category (FK) |
| **SparePart** | UUID | category (FK), subcategory (FK), discipline (FK) |
| **SparePartAlternative** | UUID | spare_part (FK), alternative (FK → SparePart) |
| **CriticalityLevel** | UUID | — (lookup table) |
| **FailureMode** | UUID | spare_part (FK) |
| **Redundancy** | UUID | equipment (FK) |
| **RepairKit** | UUID | items (M2M → RepairKitItem) |
| **RepairKitItem** | UUID | repair_kit (FK), spare_part (FK) |
| **Warehouse** | UUID | locations (FK) |
| **WarehouseLocation** | UUID | warehouse (FK) |
| **Inventory** | UUID | spare_part (FK), warehouse (FK), location (FK) |
| **InventoryTransaction** | UUID | inventory (FK), created_by (FK → User) |
| **Supplier** | UUID | parts (FK) |
| **SupplierPart** | UUID | supplier (FK), spare_part (FK) |
| **ProcurementRequest** | UUID | items (FK), requested_by (FK → User) |
| **ProcurementRequestItem** | UUID | procurement_request (FK), spare_part (FK) |
| **MaintenanceRecord** | UUID | equipment (FK), turbine (FK) |
| **Document** | UUID | content_type + object_id (generic FK) |
| **Notification** | UUID | user (FK → User) |
| **AuditLog** | UUID | user (FK → User) |

## Implemented Tables (Phase 2)

### accounts.User
```sql
-- Extends Django's AbstractUser
CREATE TABLE accounts_user (
    id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username    VARCHAR(150) UNIQUE NOT NULL,
    email       VARCHAR(254) UNIQUE NOT NULL,
    employee_id VARCHAR(50) UNIQUE,
    department  VARCHAR(100) DEFAULT '',
    phone       VARCHAR(20) DEFAULT '',
    shift       VARCHAR(50) DEFAULT '',
    is_active_employee BOOLEAN DEFAULT TRUE,
    avatar      VARCHAR(100),
    -- All AbstractUser fields included
    INDEX idx_user_employee_id (employee_id),
    INDEX idx_user_department (department)
);
```

### turbines.Turbine
```sql
CREATE TABLE turbines_turbine (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name            VARCHAR(200) NOT NULL,
    serial_number   VARCHAR(100) UNIQUE NOT NULL,
    model           VARCHAR(100) NOT NULL,
    manufacturer    VARCHAR(200),
    location        VARCHAR(200),
    installed_date  DATE,
    status          VARCHAR(50) DEFAULT 'active',
    criticality     INT DEFAULT 3,  -- FK to CriticalityLevel
    -- Audit fields
    created_by      UUID REFERENCES accounts_user(id),
    last_modified_by UUID REFERENCES accounts_user(id),
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW(),
    is_deleted      BOOLEAN DEFAULT FALSE,
    deleted_at      TIMESTAMP,
    INDEX idx_turbine_serial (serial_number),
    INDEX idx_turbine_status (status)
);
```

### spare_parts.SparePart
```sql
CREATE TABLE spare_parts_sparepart (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    part_number     VARCHAR(100) UNIQUE NOT NULL,
    name            VARCHAR(200) NOT NULL,
    description     TEXT DEFAULT '',
    category_id     UUID REFERENCES spare_parts_category(id),
    subcategory_id  UUID REFERENCES spare_parts_subcategory(id),
    discipline_id   UUID REFERENCES spare_parts_discipline(id),
    criticality_id  UUID REFERENCES spare_parts_criticalitylevel(id),
    unit_of_measure VARCHAR(20) DEFAULT 'ea',
    min_stock_level INT DEFAULT 0,
    max_stock_level INT DEFAULT 0,
    reorder_point   INT DEFAULT 0,
    lead_time_days  INT DEFAULT 0,
    unit_cost       DECIMAL(12, 2) DEFAULT 0,
    -- Audit fields
    created_at      TIMESTAMP DEFAULT NOW(),
    updated_at      TIMESTAMP DEFAULT NOW(),
    is_deleted      BOOLEAN DEFAULT FALSE,
    INDEX idx_spare_part_number (part_number),
    INDEX idx_spare_part_category (category_id)
);
```

### inventory.Inventory
```sql
CREATE TABLE inventory_inventory (
    id                UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    spare_part_id     UUID REFERENCES spare_parts_sparepart(id),
    warehouse_id      UUID REFERENCES warehouses_warehouse(id),
    location_id       UUID REFERENCES warehouses_warehouselocation(id),
    quantity_on_hand  INT DEFAULT 0,
    quantity_reserved INT DEFAULT 0,
    quantity_available INT GENERATED ALWAYS AS (quantity_on_hand - quantity_reserved) STORED,
    last_count_date   TIMESTAMP,
    UNIQUE(spare_part_id, warehouse_id, location_id),
    INDEX idx_inventory_part (spare_part_id),
    INDEX idx_inventory_warehouse (warehouse_id)
);
```

### inventory.InventoryTransaction
```sql
CREATE TABLE inventory_inventorytransaction (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    inventory_id    UUID REFERENCES inventory_inventory(id),
    transaction_type VARCHAR(20) NOT NULL,  -- receipt, issue, transfer, adjustment, etc.
    quantity        INT NOT NULL,
    reference_number VARCHAR(100),
    notes           TEXT DEFAULT '',
    created_by      UUID REFERENCES accounts_user(id),
    created_at      TIMESTAMP DEFAULT NOW(),
    CONSTRAINT chk_qty_positive CHECK (quantity > 0),
    INDEX idx_txn_type (transaction_type),
    INDEX idx_txn_date (created_at)
);
```

## Indexing Strategy

- **Primary Keys**: UUID with default `gen_random_uuid()`
- **Foreign Keys**: Automatic index via Django
- **Search Fields**: Explicit indexes on `serial_number`, `part_number`, `employee_id`
- **Filter Fields**: Indexes on `status`, `is_active`, `is_deleted`, `department`
- **Date Fields**: Indexes on `created_at` for time-range queries
- **Composite Unique**: `Inventory(spare_part, warehouse, location)` prevents duplicate stock records

## Soft Deletion Pattern

Critical business entities (spare parts, equipment, turbines, suppliers) use soft deletion:

1. Record is never physically deleted from the database
2. `is_deleted` is set to `True` and `deleted_at` is populated
3. Default queryset filters out soft-deleted records
4. Admin can view and restore deleted records
5. Referential integrity is preserved (no orphaned FKs)

## Migration Strategy

- All schema changes go through Django migrations
- Migrations are version-controlled and reviewed before deployment
- Data migrations use `RunPython` with reversible operations
- Zero-downtime migrations for production:
  - Add column → Deploy → Populate → Add constraint → Remove old column
