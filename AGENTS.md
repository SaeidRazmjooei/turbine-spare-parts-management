# AGENTS.md – Turbine Spare Parts & Inventory Management System

> **Read this file before making any changes to the codebase.**
> It defines the project's purpose, architecture rules, conventions, and constraints.

---

## ⚠️ Stability Rules

> **Treat existing source code as the source of truth.**

1. **Do not modify or restructure stable application architecture without explicit approval.**
2. Do not rename files, folders, Django apps, models, or API endpoints without approval.
3. Do not create new database migrations unless a schema change is explicitly required.
4. Do not refactor unrelated code when fixing a different issue.
5. Make the smallest possible change to accomplish the goal.
6. Run relevant tests after any change.
7. If unsure, **stop and ask** — never guess.

---

## Project Purpose

This is a **production-grade enterprise web application** for managing turbine spare parts, inventory, procurement, warehouses, maintenance, and related operations. It serves industrial organizations that operate turbine fleets and need rigorous parts management.

---

## Technology Stack

### Backend
| Component | Technology | Version |
|-----------|-----------|---------|
| Language | Python | 3.12+ |
| Framework | Django | 4.2+ |
| API | Django REST Framework | 3.14+ |
| Database | PostgreSQL | 16 |
| Auth | JWT (SimpleJWT) | 5.3+ |
| Filtering | django-filter | 23+ |
| Schema | drf-spectacular | 0.27+ |
| Server | gunicorn | 21+ |
| Excel | openpyxl | 3.1+ |

### Frontend
| Component | Technology | Version |
|-----------|-----------|---------|
| Language | TypeScript | 5.3+ (strict) |
| Framework | Vue 3 | 3.4+ (Composition API) |
| Build | Vite | 5+ |
| State | Pinia | 2.1+ |
| Router | Vue Router | 4.3+ |
| Styling | Tailwind CSS | 3.4+ |
| HTTP | Axios | 1.6+ |

### Infrastructure
| Component | Technology |
|-----------|-----------|
| Containers | Docker, Docker Compose |
| Database | PostgreSQL 16 (Alpine) |
| Proxy | Nginx |
| Email (dev) | MailHog |

---

## Architecture Rules

### Backend

1. **Modular apps**: Each business domain lives in its own Django app under `backend/apps/`.
2. **App structure**: Every app contains `models.py`, `serializers.py`, `views.py`, `urls.py`, `filters.py`, `services.py`, `admin.py`.
3. **Service layer**: Complex business logic goes in `services.py`, not in views or models.
4. **Shared base models**: All domain models inherit from `apps.core.models` (BaseModel or BaseModelUUID).
5. **Shared utilities**: Use `utils/` for pagination, permissions, filters, and exception handling.
6. **URL versioning**: All API endpoints are under `/api/v1/`.
7. **Consistent responses**: Use the standard success/error envelope (see `utils/exceptions.py`).
8. **Settings split**: `config/settings/base.py` → `development.py`, `production.py`, `testing.py`.

### Frontend

1. **Composition API only**: All components use `<script setup lang="ts">`.
2. **TypeScript strict**: No `any` types unless absolutely necessary; prefer proper interfaces.
3. **Pinia stores**: One store per domain feature, colocated in `stores/`.
4. **API service layer**: All HTTP calls go through `services/api.ts`.
5. **Views per route**: Each route has its own view component in `views/<module>/`.
6. **Tailwind CSS**: Use utility classes; extend via `tailwind.config.js`, not custom CSS.
7. **Path aliases**: Use `@/` to import from `src/`.
8. **Lazy loading**: All route components use dynamic `import()`.

---

## Current App Inventory (16 Django Apps)

| App | Purpose |
|-----|---------|
| `accounts` | Users, roles, RBAC, JWT authentication |
| `turbines` | Turbine management, systems, specs |
| `equipment` | Equipment tracking, components |
| `spare_parts` | Spare part catalog, alternatives, criticality |
| `inventory` | Stock management, transactions |
| `warehouses` | Warehouse hierarchy (zone/rack/shelf/bin) |
| `repair_kits` | Repair/overhaul kit management |
| `procurement` | Purchase requests, approval workflow |
| `suppliers` | Supplier directory, supplier parts |
| `maintenance` | Maintenance records |
| `documents` | Document management (generic FK) |
| `reports` | Analytics, reporting, Excel import/export |
| `notifications` | In-app notifications (8 types, priority-based) |
| `audit_logs` | Immutable audit trail |
| `risk_engine` | Criticality scoring, redundancy, risk calculation |
| `core` | Base models, enums, global search, utilities |

---

## Frontend View Modules

| Module | Routes | Views |
|--------|--------|-------|
| `auth` | `/`, `/login` | LoginView |
| `dashboard` | `/dashboard` | DashboardView |
| `turbines` | `/turbines`, `/turbines/:id`, `/turbine-systems` | TurbineListView, TurbineDetailView |
| `equipment` | `/equipment`, `/equipment/:id`, `/components` | EquipmentListView, EquipmentDetailView, ComponentListView |
| `spare_parts` | `/spare-parts`, `/spare-parts/:id`, `/critical-spares` | SparePartListView, SparePartDetailView |
| `inventory` | `/warehouses`, `/inventory`, `/inventory-transactions` | WarehouseListView, InventoryListView |
| `repair_kits` | `/repair-kits`, `/repair-kits/:id` | RepairKitListView, RepairKitDetailView |
| `procurement` | `/procurement`, `/procurement/:id`, `/suppliers`, `/suppliers/:id` | ProcurementListView, ProcurementDetailView, SupplierListView, SupplierDetailView |
| `reports` | `/reports`, `/import` | ReportsView |
| `admin` | `/admin/users`, `/admin/roles`, `/admin/settings`, `/admin/audit-logs` | UserManagementView, RoleManagementView, AuditLogsView |

---

## Coding Conventions

### Python (Backend)
- Follow PEP 8; use `black` for formatting, `ruff` for linting.
- Type hints on all function signatures.
- Docstrings on all public functions and classes (Google style).
- Maximum line length: 88 characters (black default).
- Import order: stdlib → third-party → local (isort-compatible).

### TypeScript (Frontend)
- Use `const` by default; `let` only when reassignment is needed.
- Prefer `interface` over `type` for object shapes.
- Named exports preferred over default exports.
- No barrel re-exports that create circular dependencies.
- Template refs with `ref<HTMLElement | null>(null)`.

### Git
- Branch naming: `feature/`, `fix/`, `refactor/`, `docs/`.
- Commits: imperative mood, concise subject (< 72 chars).
- No direct commits to `main`.

---

## Database Rules

1. **Always use migrations**: Never modify the database schema manually.
2. **Soft delete**: Critical business entities use `is_deleted` + `deleted_at` (inherited from `SoftDeleteModel`).
3. **UUIDs for public IDs**: Use `UUIDModel` for entities with external-facing identifiers.
4. **Timestamps**: All models have `created_at` and `updated_at` (from `TimeStampedModel`).
5. **Audit trail**: Track `created_by` and `last_modified_by` on important records.
6. **No circular FKs**: Use M2M or generic relations to avoid circular foreign keys.
7. **Indexes**: Add explicit indexes for fields used in `filter()`, `search`, and `ordering`.
8. **Constraints**: Use `unique`, `check`, and `db_index` in model Meta where appropriate.
9. **Nomenclature**: Table names follow `appname_modelname` convention (Django default).
10. **Never hand-edit `_generated` files** in any framework's codegen.

---

## API Rules

1. **RESTful naming**: plural nouns for resources, HTTP verbs for actions.
2. **Consistent envelope**: Always return `{ success, data, detail, errors }`.
3. **Pagination**: All list endpoints return paginated results (25 per page default).
4. **Filtering**: Support search, filter, and ordering query parameters.
5. **Validation**: Validate in serializers, not views.
6. **Permissions**: Check permissions in viewsets, using DRF permission classes.
7. **Error handling**: Use the custom exception handler (`utils/exceptions.py`).
8. **No business logic in views**: Delegate to service layer.

---

## Frontend Rules

1. **No inline styles**: Use Tailwind utility classes or CSS variables.
2. **Component sizing**: Keep components under 200 lines; extract sub-components.
3. **Store size**: Keep stores focused; split if a store exceeds 150 lines.
4. **Lazy loading**: Use dynamic imports for route components.
5. **Error boundaries**: Wrap feature areas in error-handling components.
6. **Loading states**: Show skeleton/spinner during async operations.
7. **Responsive**: All layouts must work on mobile, tablet, and desktop.

---

## Security Requirements

1. **JWT tokens**: Short-lived access tokens (30 min), rotating refresh tokens.
2. **Password hashing**: Use Django's default PBKDF2.
3. **CORS**: Restrict to known origins in production.
4. **CSRF**: Enabled for session-based auth (Django default).
5. **SQL injection**: Never use raw SQL; always use ORM queries.
6. **XSS**: Never use `v-html` with user-supplied content.
7. **Rate limiting**: Applied to all API endpoints (100/hr anon, 1000/hr auth).
8. **Input validation**: Server-side validation on all inputs (serializers).
9. **Sensitive data**: Never log passwords, tokens, or API keys.
10. **Environment secrets**: Never commit `.env` files; use `.env.example` as template.
11. **Admin-only management**: User/role/audit management restricted to `is_staff`/`is_superuser`.
12. **Login throttling**: 20 attempts/minute; password reset: 5 attempts/minute.
13. **User enumeration prevention**: Unified error messages on login failure.

---

## Testing Requirements

- Backend: `pytest-django` with `factory-boy` for test data.
- Frontend: TypeScript strict mode (`vue-tsc --noEmit`).
- Run tests before merging: `pytest` (backend), `vue-tsc --noEmit` (frontend).
- Current: **438 backend tests passing**, **0 TypeScript errors**.

---

## Development Commands

### Backend
```bash
cd backend
pip install -r requirements.txt          # Install dependencies
python manage.py migrate                 # Run migrations
python manage.py runserver               # Start dev server (port 8000)
python manage.py check                   # System check
python -m pytest tests/ -v               # Run tests
```

### Frontend
```bash
cd frontend
bun install                              # Install dependencies
bun run dev                              # Start Vite dev server (port 5173)
npx vue-tsc --noEmit                     # Type check
```

### Combined Dev
```bash
bash start-dev.sh                        # Start both backend + frontend
```

---

## Important Business Rules

1. **No negative stock**: Inventory `quantity_on_hand` must never go below zero.
2. **Soft delete only**: Never hard-delete critical business records.
3. **Audit everything**: Every significant action must be logged.
4. **Approval workflows**: Procurement requests follow a multi-level approval chain based on value.
5. **Stock transactions are atomic**: Issue + Receipt for transfers must succeed or fail together.
6. **Critical spare parts**: Auto-reorder when stock falls below threshold.
7. **Repair kits are all-or-nothing**: Cannot issue a kit if any item is out of stock.
8. **Criticality is configurable**: Weights and thresholds are not hard-coded.
9. **Available stock formula**: On Hand − Reserved − Damaged − Quarantine.
10. **Shortage formula**: max(Required − Available, 0).

---

## What MUST NOT Be Changed Without Approval

1. **Django as the backend framework** – Do not replace with FastAPI, Flask, Express, or any other framework.
2. **Vue as the frontend framework** – Do not replace with React, Angular, Svelte, or any other framework.
3. **PostgreSQL as the database** – Do not replace with MySQL, MongoDB, SQLite, or any other database.
4. **JWT authentication** – Do not replace with session-based auth, OAuth2, or other auth mechanisms without explicit approval.
5. **Modular app architecture** – Do not merge apps or move models between apps without review.
6. **Base models** – Do not remove fields from `TimeStampedModel`, `SoftDeleteModel`, or `BaseModel`.
7. **API response envelope** – Do not change the `{ success, data, detail, errors }` format.
8. **URL versioning** – Do not remove `/api/v1/` prefix.
9. **Docker Compose structure** – Do not remove services or change the PostgreSQL version.
10. **Database migrations** – Do not squash or delete existing migrations without team review.
11. **Existing routes** – Do not rename frontend routes without updating all references.
12. **Existing API endpoints** – Do not change URL paths without updating frontend API services.
