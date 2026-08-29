# Changelog — Turbine Spare Parts & Inventory Management System

All notable changes to this project are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/).

---

## [1.0.0] — 2026-08-29

### Phase 1: Architecture & Foundation
- Django backend with 16 modular apps
- Vue 3 frontend with TypeScript, Vite, Pinia, Tailwind CSS
- Docker Compose with PostgreSQL 16, Nginx, MailHog
- Base models (timestamps, soft delete, UUID, audit trail)
- Shared enums, pagination, permissions, exception handler
- JWT authentication flow
- User and Role models with RBAC
- Frontend auth store, API service layer, router with guards

### Phase 2: Core Domain Models & CRUD APIs
- All 16 domain model sets with full relationships
- DRF serializers, viewsets, URLs for all apps
- django-filter FilterSets
- Backend tests with pytest + factory-boy

### Phase 3: Authentication & RBAC
- JWT login/logout/token refresh with rotation + blacklist
- Custom User model with employee fields
- 9 predefined roles (Administrator → Viewer)
- 25+ granular permissions
- Password change, reset request, profile management
- Login throttling (20/min), user enumeration prevention

### Phase 4: Turbine & Equipment Management API
- Turbine CRUD with search, filter, ordering, pagination
- Hierarchy navigation (Turbine → System → Equipment → Component)
- Equipment parent/child relationships, circular prevention
- Discipline classification (Mechanical, I&C, Piping, Electrical, Other)

### Phase 5: Spare Parts Management
- 30+ spare part fields per part
- Criticality levels with configurable scoring
- Alternative/compatible parts with approval workflow
- Full hierarchy traceability from Turbine to Spare Part

### Phase 6: Warehouse & Inventory Engine
- Warehouse hierarchy (Warehouse → Zone → Rack → Shelf → Bin)
- 9 inventory transaction types (receipt, issue, reserve, release, transfer, return, adjust, damage, quarantine)
- Atomic operations with SELECT FOR UPDATE
- Deadlock prevention via sorted row locking
- Available stock calculation (On Hand − Reserved − Damaged − Quarantine)
- Negative stock prevention

### Phase 7: Criticality & Risk Engine
- Configurable weighted scoring engine
- 4 criticality levels (Critical, High, Medium, Low)
- Redundancy calculation
- Operational risk, spare risk, procurement risk
- Critical spare shortage detection

### Phase 8: Repair Kit Management
- 4 kit types (Repair, Overhaul, Maintenance, Consumable)
- Kit availability across all warehouses
- Shortage calculation with per-part breakdown
- All-or-nothing availability check

### Phase 9: Procurement Management
- 8-status workflow (Draft → Submitted → Approved → Ordered → Received)
- Priority calculation (criticality + shortage + lead time)
- Automatic shortage-based procurement requirement generation
- Status transition validation

### Phase 10: Vue Frontend Foundation
- Enterprise sidebar layout with navigation sections
- Reusable components (DataTable, Modal, Pagination, StatusBadge, etc.)
- Light/dark theme support
- Responsive design
- Auth flow with route guards

### Phase 11: Turbine & Equipment Management UI
- Turbine list with search, filters, sorting, pagination
- Turbine detail with tabbed interface
- Interactive hierarchy tree view
- Equipment and component forms with validation

### Phase 12: Spare Parts & Inventory Management UI
- Advanced data table with 10 columns
- Spare part detail with tabs (Overview, Inventory, Alternatives, Hierarchy)
- Inventory list with stock status badges (icons + text)
- 8 stock action modals with confirmation

### Phase 13: Executive Dashboard
- 10 global KPI cards with drill-down navigation
- Turbine spare readiness grid (6 scores per turbine)
- Critical spare shortage warning banners
- 5 chart types (discipline, criticality, stock, procurement, value)

### Phase 14: Repair Kits & Procurement UI
- Repair kit list with type badges
- Kit detail with visual readiness indicator
- Procurement dashboard with 6 KPIs
- Priority badges (5 levels)
- Status transition with approval actions
- Supplier list and detail pages

### Phase 15: Reporting, Excel Import & Export
- 10 report types with server-side calculation
- CSV and Excel export with styled headers
- Excel import with 7-type validation
- Import history with audit trail

### Phase 16: Notifications & Audit Trail
- 8 notification generators (stock, procurement, maintenance, risk)
- NotificationCenter component with unread count, mark read
- Priority-based visual indicators
- Immutable audit log with filtering and search

### Phase 17: Global Search & Advanced Filtering
- Cross-entity search across 8 entity groups
- ⌘K / Ctrl+K keyboard shortcut
- Grouped results with keyboard navigation
- Advanced combinable filters with operators

### Phase 18: Comprehensive Testing & Security
- Admin-only access on user/role/audit management
- Login throttling and user enumeration prevention
- JWT security (rotation, blacklist, short-lived tokens)
- No SQL injection, XSS, or v-html
- 438 backend tests passing

### Phase 19: Performance & Production Hardening
- N+1 query prevention (select_related/prefetch_related)
- Database connection pooling (CONN_MAX_AGE=600)
- Redis caching with locmem fallback
- Structured JSON logging
- Nginx rate limiting and caching
- Docker production config with Gunicorn
- Non-root Docker user, health checks

### Phase 20: Final QA & Production Deployment
- Complete workflow verification (20-step chain)
- All 438 tests passing, 0 TypeScript errors
- No pending migrations
- Deployment documentation created
- Production Docker configuration verified
