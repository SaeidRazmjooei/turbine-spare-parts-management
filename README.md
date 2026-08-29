# Turbine Spare Parts & Inventory Management System

> Enterprise-grade web application for managing turbine spare parts, inventory, procurement, warehouses, and maintenance operations. Built for industrial organizations operating turbine fleets that need rigorous parts management.

## Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Backend** | Python 3.12+, Django 4.2+, Django REST Framework | 3.14+ |
| **Frontend** | Vue 3 (Composition API), TypeScript (strict), Vite 5 | — |
| **State** | Pinia 2.1+ | — |
| **Styling** | Tailwind CSS 3.4+ | — |
| **Database** | PostgreSQL 16 | — |
| **Auth** | JWT (SimpleJWT) with token rotation & blacklist | 5.3+ |
| **Filtering** | django-filter 23+ | — |
| **API Docs** | drf-spectacular (OpenAPI 3.0) | 0.27+ |
| **Infrastructure** | Docker, Docker Compose, Nginx, Gunicorn | — |

---

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git

### 1. Clone and configure
```bash
git clone <repository-url>
cd turbine-spare-parts
cp .env.example .env
# Edit .env with your values (defaults work for development)
```

### 2. Start with Docker
```bash
# Development (with hot reload)
docker compose up --build

# Production
docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile production up -d
```

### 3. Access the application

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 (dev) or http://localhost:3000 |
| Backend API | http://localhost:8000/api/v1/ |
| API Docs (Swagger) | http://localhost:8000/api/v1/schema/docs/ |
| Django Admin | http://localhost:8000/admin/ |

### 4. Create admin user
```bash
# Inside Docker
docker compose exec backend python manage.py createsuperuser

# Locally
cd backend && python manage.py createsuperuser
```

**Development credentials:**
- **Username:** `admin`
- **Email:** `admin@example.com`
- **Password:** `Admin@123456`

---

## Project Structure

```
/
├── backend/                    # Django REST API
│   ├── config/
│   │   ├── settings/           # base.py, development.py, production.py, testing.py
│   │   ├── api_urls.py         # API v1 URL router
│   │   └── urls.py             # Root URLs
│   ├── apps/                   # 16 modular Django apps
│   │   ├── accounts/           # Users, roles, RBAC, JWT auth
│   │   ├── turbines/           # Turbine management & systems
│   │   ├── equipment/          # Equipment & components
│   │   ├── spare_parts/        # Spare part catalog & alternatives
│   │   ├── inventory/          # Stock management & transactions
│   │   ├── warehouses/         # Warehouse hierarchy
│   │   ├── repair_kits/        # Repair/overhaul kit management
│   │   ├── procurement/        # Purchase requests & approval workflow
│   │   ├── suppliers/          # Supplier directory
│   │   ├── maintenance/        # Maintenance records
│   │   ├── documents/          # Document management
│   │   ├── reports/            # Analytics, reporting, Excel import/export
│   │   ├── notifications/      # In-app notifications
│   │   ├── audit_logs/         # Immutable audit trail
│   │   ├── risk_engine/        # Criticality & risk calculations
│   │   └── core/               # Base models, enums, search, utilities
│   ├── utils/                  # Pagination, permissions, exceptions
│   ├── tests/                  # 438 tests (pytest + factory-boy)
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Vue 3 SPA
│   ├── src/
│   │   ├── components/         # Reusable UI components
│   │   │   ├── ui/             # DataTable, Modal, Pagination, etc.
│   │   │   ├── GlobalSearch.vue
│   │   │   ├── AdvancedFilter.vue
│   │   │   └── NotificationCenter.vue
│   │   ├── composables/        # useApi, useDebounce
│   │   ├── layouts/            # DefaultLayout with sidebar
│   │   ├── router/             # Route definitions with guards
│   │   ├── services/           # API layer (axios interceptors)
│   │   ├── stores/             # Pinia stores (auth, app)
│   │   ├── types/              # TypeScript interfaces
│   │   └── views/              # 20+ page components
│   │       ├── auth/           # Login
│   │       ├── dashboard/      # Executive dashboard
│   │       ├── turbines/       # Turbine list & detail
│   │       ├── equipment/      # Equipment & components
│   │       ├── spare_parts/    # Spare parts & detail
│   │       ├── inventory/      # Stock management
│   │       ├── warehouses/     # Warehouse management
│   │       ├── repair_kits/    # Kit management & availability
│   │       ├── procurement/    # Procurement requests
│   │       ├── suppliers/      # Supplier management
│   │       ├── reports/        # Reports & import
│   │       └── admin/          # User/role management, audit logs
│   ├── package.json
│   └── vite.config.ts
├── docs/                       # Documentation
├── nginx/                      # Nginx config (production)
├── docker-compose.yml
├── docker-compose.prod.yml
└── .env.example
```

---

## Implemented Features (Phases 1–20)

### Authentication & Authorization (Phase 3)
- ✅ JWT authentication (login, logout, token refresh)
- ✅ Custom User model with employee fields
- ✅ Role-based access control (RBAC) with 9 predefined roles
- ✅ Granular permissions (25+ permission types)
- ✅ Password change, reset request, profile management
- ✅ Login throttling (20/min), password reset throttling (5/min)
- ✅ User enumeration prevention (unified error messages)

### Turbine & Equipment Management (Phases 4, 11)
- ✅ Full hierarchy: Turbine → System → Equipment → Component
- ✅ CRUD with search, filtering, ordering, pagination
- ✅ Interactive hierarchy tree view
- ✅ Equipment redundancy tracking
- ✅ Discipline classification (Mechanical, I&C, Piping, Electrical, Other)

### Spare Parts Management (Phases 5, 12)
- ✅ Complete spare part catalog with 30+ fields
- ✅ Criticality levels with configurable scoring
- ✅ Alternative/compatible parts with approval workflow
- ✅ Traceability through full asset hierarchy
- ✅ Obsolete marking and deactivation

### Warehouse & Inventory (Phases 6, 12)
- ✅ Warehouse hierarchy: Warehouse → Zone → Rack → Shelf → Bin
- ✅ Transaction-based inventory (receipt, issue, reserve, release, transfer, return, adjust, damage, quarantine)
- ✅ Atomic operations with SELECT FOR UPDATE (race condition protection)
- ✅ Available stock calculation (On Hand − Reserved − Damaged − Quarantine)
- ✅ Negative stock prevention
- ✅ Stock status comparison (Required vs Available)
- ✅ Multi-warehouse support

### Criticality & Risk Engine (Phase 7)
- ✅ Configurable criticality scoring with weighted factors
- ✅ Redundancy calculation
- ✅ Operational risk, spare risk, procurement risk
- ✅ Configurable thresholds (not hard-coded)

### Repair & Overhaul Kits (Phase 8)
- ✅ 4 kit types: Repair, Overhaul, Maintenance, Consumable
- ✅ Kit availability checking across all warehouses
- ✅ Shortage calculation with per-part breakdown
- ✅ Visual readiness indicator (donut chart)

### Procurement Management (Phase 9)
- ✅ Multi-status workflow (Draft → Submitted → Approved → Ordered → Received)
- ✅ Priority calculation based on criticality, shortage, lead time
- ✅ Automatic shortage-based procurement requirement generation
- ✅ Supplier management with multiple suppliers per part

### Reports & Import/Export (Phase 15)
- ✅ 10 report types (spare parts, critical parts, shortages, procurement, readiness, kits, low stock, valuation, warehouse, lead time)
- ✅ CSV and Excel export with styled headers and status highlighting
- ✅ Excel import with validation (duplicates, missing fields, invalid quantities)
- ✅ Import history with audit trail

### Executive Dashboard (Phase 13)
- ✅ 10 global KPIs with drill-down navigation
- ✅ Turbine spare readiness grid (overall, per-discipline, critical)
- ✅ Critical spare shortage warnings with visual alerts
- ✅ Charts: spare parts by discipline, criticality distribution, stock availability, procurement status, inventory value

### Global Search & Filtering (Phase 17)
- ✅ Cross-entity search (turbines, equipment, spare parts, suppliers, procurement, warehouses)
- ✅ ⌘K / Ctrl+K keyboard shortcut
- ✅ Grouped results with keyboard navigation
- ✅ Advanced combinable filters with operators

### Notifications & Audit Trail (Phase 16)
- ✅ 8 notification types (stock, procurement, maintenance, risk)
- ✅ NotificationCenter component with unread count, mark read, mark all read
- ✅ Priority-based visual indicators
- ✅ Immutable audit log with user, action, object, changes, IP
- ✅ Audit log filtering and search

### Security (Phase 18)
- ✅ Admin-only access to user/role/audit management
- ✅ No SQL injection (all ORM)
- ✅ No XSS (no v-html)
- ✅ JWT with 30-min access, 7-day refresh, rotation + blacklist
- ✅ CORS restricted to known origins
- ✅ Rate limiting (100/hr anon, 1000/hr authenticated)
- ✅ Password hashing (PBKDF2 with all 4 validators)
- ✅ Production headers (HSTS, X-Frame-Options, CSP, nosniff)

### Performance & Production Hardening (Phase 19)
- ✅ N+1 query prevention (select_related/prefetch_related on all viewsets)
- ✅ Database connection pooling (CONN_MAX_AGE=600)
- ✅ Redis caching (with locmem fallback)
- ✅ Structured JSON logging for production
- ✅ Nginx rate limiting (30 req/s API, 5 req/min login)
- ✅ Nginx caching (static 30d, media 7d)
- ✅ Docker production config with Gunicorn
- ✅ Non-root Docker user
- ✅ Health checks

---

## Complete Workflow Verification

```
1.  Create User             → POST /api/v1/accounts/users/ (admin only)
2.  Login                   → POST /api/v1/accounts/login/ → JWT tokens
3.  Create Turbine          → POST /api/v1/turbines/
4.  Create System           → POST /api/v1/turbine-systems/
5.  Create Equipment        → POST /api/v1/equipment/
6.  Create Component        → POST /api/v1/equipment-components/
7.  Create Spare Part       → POST /api/v1/spare-parts/ (with hierarchy)
8.  Define Criticality      → POST /api/v1/criticality-levels/
9.  Define Redundancy       → POST /api/v1/redundancy/
10. Add Warehouse           → POST /api/v1/warehouses/
11. Receive Spare Part      → POST /api/v1/inventory/{id}/receive/
12. Compare Required vs Available → GET /api/v1/inventory/{id}/stock-status/
13. Calculate Shortage      → Automatic from stock comparison
14. Create Procurement      → POST /api/v1/procurement/ → transition workflow
15. Create Repair Kit       → POST /api/v1/repair-kits/ → add items
16. Kit Availability        → GET /api/v1/repair-kits/{id}/availability/
17. Turbine Readiness       → GET /api/v1/reports/dashboard/
18. Dashboard               → GET /api/v1/reports/dashboard/
19. Reports                 → GET /api/v1/reports/generate/?type=X
20. Excel Export            → GET /api/v1/reports/generate/?type=X&format=excel
21. Excel Import            → POST /api/v1/reports/import/spare-parts/
```

---

## API Endpoints Summary

| Module | Endpoints | Auth Required |
|--------|-----------|---------------|
| **Auth** | login, logout, refresh, profile, change-password, password-reset | No (login/reset) |
| **Users** | CRUD + roles | Admin only |
| **Roles** | CRUD + permissions | Admin only |
| **Turbines** | CRUD + systems, hierarchy | Yes |
| **Equipment** | CRUD + components, children, hierarchy | Yes |
| **Spare Parts** | CRUD + hierarchy, alternatives, deactivate, mark-obsolete | Yes |
| **Inventory** | CRUD + receive, issue, reserve, release, transfer, return, adjust, damage, quarantine, history, stock-status | Yes |
| **Warehouses** | CRUD + locations | Yes |
| **Repair Kits** | CRUD + add-item, remove-item, availability, shortages | Yes |
| **Procurement** | CRUD + transition, dashboard, critical-parts, calculate-priority, auto-requirement | Yes |
| **Suppliers** | CRUD + parts | Yes |
| **Reports** | dashboard, list, generate (JSON/CSV/Excel), import, import-history | Yes |
| **Notifications** | list, unread-count, mark-read, mark-all-read | Yes |
| **Audit Logs** | list (read-only) | Admin only |
| **Search** | Global search across 8 entity groups | Yes |
| **Risk Engine** | criticality calc, risk assessment | Yes |

---

## Development

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install   # or bun install
npm run dev   # Vite dev server on :5173
```

### Running Tests
```bash
# Backend (438 tests)
cd backend && python -m pytest tests/ -v

# Frontend type checking
cd frontend && npx vue-tsc --noEmit
```

---

## Deployment

### Environment Variables

See `.env.example` for all required variables. Key ones:

| Variable | Required | Description |
|----------|----------|-------------|
| `SECRET_KEY` | Yes | Django secret key |
| `DB_NAME` | Yes | PostgreSQL database name |
| `DB_USER` | Yes | PostgreSQL username |
| `DB_PASSWORD` | Yes | PostgreSQL password |
| `DB_HOST` | Yes | PostgreSQL host (use `db` in Docker) |
| `CORS_ALLOWED_ORIGINS` | Yes | Comma-separated allowed origins |
| `REDIS_URL` | No | Redis URL for caching (falls back to locmem) |

### Docker Production Deployment

```bash
# 1. Set environment variables
export SECRET_KEY=$(python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())")
export DB_PASSWORD=<secure-password>

# 2. Start production stack
docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile production up -d

# 3. Run migrations
docker compose exec backend python manage.py migrate --noinput

# 4. Create superuser
docker compose exec backend python manage.py createsuperuser

# 5. Collect static files
docker compose exec backend python manage.py collectstatic --noinput
```

### Health Checks

| Service | Check |
|---------|-------|
| Backend | `GET /api/v1/accounts/login/` → 405 or 200 |
| PostgreSQL | `pg_isready -U tspims_user` |
| Nginx | `curl -f http://localhost/` |

### Database Backups

```bash
# Backup
docker compose exec db pg_dump -U tspims_user tspims > backup_$(date +%Y%m%d).sql

# Restore
cat backup.sql | docker compose exec -T db psql -U tspims_user tspims
```

---

## Documentation

| Document | Description |
|----------|-------------|
| [Architecture](docs/architecture.md) | System design, patterns, directory structure |
| [Database](docs/database.md) | Schema design, ERD, table definitions |
| [API](docs/api.md) | Complete API reference (60+ endpoints) |
| [Business Rules](docs/business-rules.md) | Domain rules and constraints |
| [Deployment](docs/deployment.md) | Production deployment guide |
| [Development Roadmap](docs/development-roadmap.md) | Phase-by-phase development plan |
| [Project Status](PROJECT_STATUS.md) | Current implementation status |
| [Changelog](CHANGELOG.md) | Version history |
| [AGENTS.md](AGENTS.md) | AI coding agent guidance |

---

## Test Results

```
Backend:  438 passed, 223 warnings (6.5s)
Frontend: TypeScript strict mode — 0 errors
Migrations: All up to date
Django Check: 0 issues
```

---

## License

Proprietary — Internal use only.
