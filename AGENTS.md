# AGENTS.md

## Project Name

Turbine Spare Parts & Inventory Management System

## Project Purpose

This project is a professional enterprise web application for managing turbine spare parts, turbine equipment, auxiliary systems, warehouse inventory, repair kits, procurement requirements, criticality, redundancy, and turbine spare-part readiness.

The target users are:

* Maintenance Engineers
* Mechanical Engineers
* Instrumentation Engineers
* Piping Engineers
* Warehouse Managers
* Procurement Engineers
* Maintenance Managers
* System Administrators

The application is intended for industrial environments such as:

* Power Plants
* Refineries
* Petrochemical Plants
* Industrial Facilities

---

# 1. Technology Stack

## Backend

* Python 3.12+
* Django
* Django REST Framework
* PostgreSQL
* JWT Authentication

## Frontend

* Vue 3
* TypeScript
* Vite
* Pinia
* Vue Router
* Tailwind CSS

## Infrastructure

* Docker
* Docker Compose
* PostgreSQL

---

# 2. Architecture Rules

The project must use a clean modular architecture.

Backend and frontend must remain clearly separated.

```text
/
├── backend/
├── frontend/
├── docs/
├── docker-compose.yml
├── .env.example
├── AGENTS.md
└── README.md
```

The backend must be responsible for:

* Business logic
* Database operations
* Authentication
* Authorization
* Validation
* Inventory calculations
* Criticality calculations
* Procurement calculations
* REST APIs

The frontend must be responsible for:

* User interface
* User interaction
* State management
* API communication
* Data visualization
* Forms
* Tables
* Dashboards

Do not move business-critical calculations into the frontend.

---

# 3. Backend Rules

Use Django and Django REST Framework.

Organize Django applications by business domain.

Expected applications include:

```text
accounts
turbines
equipment
spare_parts
inventory
warehouses
repair_kits
procurement
suppliers
maintenance
documents
reports
notifications
audit_logs
core
```

Each application must have a clear responsibility.

Avoid creating one giant Django application containing the entire system.

Use:

* Models
* Serializers
* ViewSets
* Routers
* Permissions
* Services
* Validators
* Filters
* Pagination

Business logic that is reused by multiple API endpoints should be implemented in service/domain layers rather than duplicated inside views.

---

# 4. Frontend Rules

Use Vue 3 with TypeScript.

Use Composition API.

Use Pinia for global state.

Use Vue Router for navigation.

Use reusable components.

Avoid putting large amounts of business logic directly inside Vue components.

Expected structure:

```text
frontend/src/
├── assets/
├── components/
├── layouts/
├── views/
├── router/
├── stores/
├── services/
├── composables/
├── types/
├── utils/
└── modules/
```

The UI must be professional and suitable for industrial users.

---

# 5. Database Rules

Use PostgreSQL.

Use Django ORM.

Use normalized relational database design.

Use:

* Foreign Keys
* Unique Constraints
* Check Constraints
* Indexes
* Proper relationships
* Created timestamps
* Updated timestamps

Avoid unnecessary duplication.

Do not store derived values permanently unless there is a strong technical reason.

Database migrations must always be created when models change.

Never modify production database structure manually without a migration.

---

# 6. Core Domain Hierarchy

The main domain hierarchy is:

```text
Turbine
    ↓
System
    ↓
Equipment
    ↓
Component
    ↓
Spare Part
    ↓
Warehouse Inventory
```

Example:

```text
GT-101
│
├── Mechanical
│   ├── Bearings
│   ├── Pumps
│   └── Couplings
│
├── Instrumentation
│   ├── Pressure
│   ├── Temperature
│   ├── Vibration
│   └── Control Valves
│
└── Piping
    ├── Valves
    ├── Flanges
    └── Fittings
```

The system must support custom systems, equipment and categories.

Do not hard-code turbine structures.

---

# 7. Spare Part Rules

Every spare part must be associated with the appropriate equipment/component.

A spare part should support:

* Part Number
* Description
* Manufacturer
* OEM
* Specification
* Unit
* Required Quantity
* Minimum Stock
* Maximum Stock
* Current Stock
* Reserved Stock
* Available Stock
* Lead Time
* Supplier
* Criticality
* Shutdown Impact
* Redundancy
* Repairability
* Repair Kit
* Alternative Part Number

A spare part may have multiple alternative/compatible parts.

---

# 8. Inventory Rules

Inventory must be transaction-based.

Never directly change stock without recording an inventory transaction.

Inventory transactions should include:

* Receipt
* Issue
* Reservation
* Release
* Adjustment
* Transfer
* Return
* Damaged
* Quarantine

The system must maintain an auditable inventory history.

Available stock is:

```text
Available Stock =
Current Stock - Reserved Stock
```

Shortage is:

```text
Shortage =
max(Required Quantity - Available Stock, 0)
```

---

# 9. Criticality Rules

Spare parts must have configurable criticality.

Minimum levels:

```text
Critical
High
Medium
Low
```

Criticality may depend on:

* Shutdown impact
* Safety impact
* Production impact
* Redundancy
* Repair time
* Spare part lead time
* Failure consequence

Criticality calculation must be configurable.

Do not hard-code business weights.

---

# 10. Redundancy Rules

The system must support equipment redundancy.

Example:

```text
Installed Units = 3
Required Units = 2
Standby Units = 1
```

This means failure of one unit may not cause an immediate shutdown.

Compare this with:

```text
Installed Units = 1
Required Units = 1
Standby Units = 0
```

This equipment is much more critical.

Redundancy must influence criticality and turbine spare readiness.

---

# 11. Shutdown Impact

Spare parts must support shutdown impact classification.

Examples:

```text
Immediate Shutdown
Shutdown Within Hours
Production Reduction
No Immediate Impact
Safety Critical
Environmental Critical
```

A critical shutdown spare must receive higher procurement priority.

---

# 12. Repair Kit Rules

Some components should be repairable instead of completely replaced.

Support:

```text
Replace Completely
Repair
Repair Kit
Overhaul Kit
Consumable Kit
```

A repair kit may contain multiple spare parts.

Example:

```text
Pump Overhaul Kit
├── Mechanical Seal × 1
├── Bearing × 2
├── O-Ring × 4
└── Gasket × 3
```

The system must calculate whether the warehouse contains enough items to execute the repair kit.

---

# 13. Procurement Rules

Procurement requirements must be generated based on actual inventory availability.

Basic rule:

```text
If Available Stock < Required Quantity
    Procurement may be required
```

Procurement priority must consider:

* Criticality
* Shutdown impact
* Shortage quantity
* Lead time
* Redundancy
* Equipment importance

A missing critical spare must have higher priority than a missing low-criticality spare.

---

# 14. Turbine Spare Readiness

The system must calculate spare readiness for each turbine.

Example:

```text
GT-101

Overall Readiness: 84%

Mechanical: 91%
Instrumentation: 76%
Piping: 88%

Critical Spare Readiness: 72%

Critical Shortages: 4
Procurement Required: 12

Status: AT RISK
```

A turbine must NOT be considered fully ready simply because overall inventory availability is high.

Missing one extremely critical shutdown component may make the turbine "AT RISK".

Critical spare availability must have greater weight than low-priority spare availability.

---

# 15. Security Rules

Implement:

* JWT authentication
* Role-Based Access Control
* Permission validation
* Secure file uploads
* Input validation
* API throttling where appropriate
* Environment variables for secrets
* Audit logging

Never hard-code:

* Passwords
* API keys
* Database passwords
* JWT secrets
* Credentials

Use `.env`.

Never commit `.env` to Git.

---

# 16. Audit Rules

Important changes must be recorded.

Audit logs should capture:

* User
* Action
* Object
* Object ID
* Old value
* New value
* Date/time

Examples:

```text
User changed spare part stock.
User changed criticality.
User changed required quantity.
User changed supplier.
User created procurement request.
User issued warehouse stock.
```

---

# 17. API Rules

Use RESTful APIs.

API URLs should be consistent.

Example:

```text
/api/turbines/
/api/equipment/
/api/spare-parts/
/api/inventory/
/api/warehouses/
/api/repair-kits/
/api/procurement/
/api/suppliers/
/api/reports/
```

Implement:

* Pagination
* Filtering
* Searching
* Ordering
* Validation
* Authentication
* Authorization

Do not expose sensitive database information.

---

# 18. UI/UX Rules

The UI must look like a professional enterprise industrial application.

Required characteristics:

* Responsive
* Clean
* Modern
* Fast
* Professional
* Accessible

Important UI elements:

* Dashboard
* Data tables
* Advanced filters
* Tree views
* Status badges
* Criticality indicators
* Inventory indicators
* Charts
* Notifications
* Search
* Breadcrumbs
* Forms
* Confirmation dialogs
* Empty states
* Loading states
* Error states

The UI should prioritize usability for engineers and warehouse personnel.

---

# 19. Coding Rules

Always:

* Write clean code.
* Prefer readable code over clever code.
* Use meaningful variable names.
* Keep functions small.
* Avoid duplication.
* Add validation.
* Handle errors properly.
* Add tests for important business logic.
* Keep modules independent.
* Document complex business rules.

Never:

* Rewrite unrelated files.
* Delete existing functionality without approval.
* Replace the selected technology stack.
* Introduce unnecessary dependencies.
* Create fake implementations for production features.
* Use hard-coded business logic when configuration is required.

---

# 20. Testing

Important business logic must have automated tests.

At minimum test:

* Inventory calculations
* Available stock
* Shortage calculation
* Criticality
* Redundancy
* Repair kit availability
* Procurement priority
* Turbine spare readiness
* User permissions

Do not consider a feature complete until its critical business logic is tested.

---

# 21. Development Workflow

Before implementing a new feature:

1. Inspect the existing architecture.
2. Identify affected modules.
3. Check existing models and services.
4. Reuse existing components where possible.
5. Implement backend logic.
6. Implement API.
7. Implement frontend.
8. Add tests.
9. Run migrations.
10. Run tests.
11. Verify the feature manually.
12. Update documentation.

Do not implement large features blindly.

---

# 22. Important Agent Behavior

Before making architectural changes, explain what will change and why.

If a requirement is ambiguous, inspect the existing project first.

Do not replace the architecture simply because another approach is easier.

Preserve existing functionality.

Prefer incremental changes.

Keep the project deployable after every major phase.

---

# 23. Project Development Phases

Build the system in these phases:

### Phase 1

Architecture and project foundation.

### Phase 2

Database and domain models.

### Phase 3

Authentication and RBAC.

### Phase 4

Turbine and equipment hierarchy.

### Phase 5

Spare parts management.

### Phase 6

Warehouse and inventory.

### Phase 7

Criticality and redundancy engine.

### Phase 8

Repair kits.

### Phase 9

Procurement.

### Phase 10

Dashboard and reporting.

### Phase 11

UI/UX refinement.

### Phase 12

Testing, security and production hardening.

Do not skip phases unnecessarily.

---

# 24. Critical Instruction

This is an industrial asset management application.

Data integrity is more important than rapid implementation.

Never silently make assumptions about:

* Inventory
* Criticality
* Equipment redundancy
* Required quantities
* Shutdown impact
* Procurement requirements

When business rules are unclear, make them configurable rather than hard-coded.

The goal is a maintainable, scalable and production-ready enterprise system.
