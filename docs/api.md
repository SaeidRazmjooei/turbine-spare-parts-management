# API Documentation — Turbine Spare Parts & Inventory Management System

> All endpoints are versioned under `/api/v1/`.
> Authentication is JWT-based (Bearer token).
> Responses use a consistent JSON envelope: `{ success, data, detail, errors }`.

---

## Authentication

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/accounts/login/` | JWT login (returns access + refresh tokens) | No |
| POST | `/accounts/logout/` | Blacklist refresh token | Yes |
| POST | `/accounts/token/refresh/` | Refresh access token | No |
| GET | `/accounts/profile/` | Current user profile | Yes |
| POST | `/accounts/change-password/` | Change password | Yes |
| POST | `/accounts/password-reset/` | Request password reset | No |
| POST | `/accounts/password-reset/confirm/` | Confirm password reset | No |

**Login Request:**
```json
POST /api/v1/accounts/login/
{ "username": "admin", "password": "Admin@123456" }
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access": "eyJ...",
    "refresh": "eyJ...",
    "user": { "id": "...", "username": "admin", "is_staff": true, ... }
  }
}
```

---

## Users & Roles (`/api/v1/accounts/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/users/` | List users (paginated) | Admin |
| POST | `/users/` | Create user | Admin |
| GET | `/users/{id}/` | User detail | Yes |
| PATCH | `/users/{id}/` | Update user | Admin |
| DELETE | `/users/{id}/` | Soft-delete user | Admin |
| GET | `/users/me/` | Current user profile | Yes |
| POST | `/users/{id}/change-password/` | Change user password | Admin |
| POST | `/users/{id}/toggle-active/` | Toggle active status | Admin |
| GET | `/roles/` | List roles | Admin |
| POST | `/roles/` | Create role | Admin |
| GET | `/roles/{id}/` | Role detail | Admin |
| PATCH | `/roles/{id}/` | Update role | Admin |
| DELETE | `/roles/{id}/` | Delete role | Admin |

---

## Turbines (`/api/v1/turbines/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/turbines/` | List turbines (paginated, filterable) | Yes |
| POST | `/turbines/` | Create turbine | Yes |
| GET | `/turbines/{id}/` | Turbine detail | Yes |
| PATCH | `/turbines/{id}/` | Update turbine | Yes |
| DELETE | `/turbines/{id}/` | Soft-delete turbine | Yes |
| GET | `/turbines/{id}/systems/` | List systems for turbine | Yes |
| GET | `/turbines/{id}/equipment/` | List equipment for turbine | Yes |
| GET | `/turbines/{id}/hierarchy/` | Full hierarchy tree | Yes |

### Systems (`/api/v1/turbine-systems/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/systems/` | List systems | Yes |
| POST | `/systems/` | Create system | Yes |
| GET | `/systems/{id}/` | System detail | Yes |
| PATCH | `/systems/{id}/` | Update system | Yes |
| DELETE | `/systems/{id}/` | Soft-delete system | Yes |

### Disciplines (`/api/v1/disciplines/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/disciplines/` | List disciplines | Yes |
| POST | `/disciplines/` | Create discipline | Yes |
| GET | `/disciplines/{id}/` | Discipline detail | Yes |
| PATCH | `/disciplines/{id}/` | Update discipline | Yes |
| DELETE | `/disciplines/{id}/` | Soft-delete discipline | Yes |

---

## Equipment (`/api/v1/equipment/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/equipment/` | List equipment | Yes |
| POST | `/equipment/` | Create equipment | Yes |
| GET | `/equipment/{id}/` | Equipment detail | Yes |
| PATCH | `/equipment/{id}/` | Update equipment | Yes |
| DELETE | `/equipment/{id}/` | Soft-delete equipment | Yes |
| GET | `/equipment/{id}/components/` | List components for equipment | Yes |
| GET | `/equipment/{id}/children/` | List child equipment | Yes |
| GET | `/equipment/{id}/hierarchy/` | Full hierarchy tree | Yes |

### Components (`/api/v1/equipment-components/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/components/` | List components | Yes |
| POST | `/components/` | Create component | Yes |
| GET | `/components/{id}/` | Component detail | Yes |
| PATCH | `/components/{id}/` | Update component | Yes |
| DELETE | `/components/{id}/` | Soft-delete component | Yes |

---

## Spare Parts (`/api/v1/spare-parts/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/spare-parts/` | List spare parts | Yes |
| POST | `/spare-parts/` | Create spare part | Yes |
| GET | `/spare-parts/{id}/` | Spare part detail | Yes |
| PATCH | `/spare-parts/{id}/` | Update spare part | Yes |
| DELETE | `/spare-parts/{id}/` | Soft-delete spare part | Yes |
| GET | `/spare-parts/{id}/hierarchy/` | Full hierarchy trace | Yes |
| GET | `/spare-parts/{id}/alternatives/` | List alternatives | Yes |
| POST | `/spare-parts/{id}/deactivate/` | Deactivate spare part | Yes |
| POST | `/spare-parts/{id}/mark-obsolete/` | Mark as obsolete | Yes |

### Criticality Levels (`/api/v1/criticality-levels/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/criticality-levels/` | List levels | Yes |
| POST | `/criticality-levels/` | Create level | Yes |
| GET | `/criticality-levels/{id}/` | Level detail | Yes |
| PATCH | `/criticality-levels/{id}/` | Update level | Yes |
| DELETE | `/criticality-levels/{id}/` | Delete level | Yes |

### Alternatives (`/api/v1/spare-parts/alternatives/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/alternatives/` | List alternatives | Yes |
| POST | `/alternatives/` | Create alternative | Yes |
| GET | `/alternatives/{id}/` | Alternative detail | Yes |
| PATCH | `/alternatives/{id}/` | Update alternative | Yes |
| DELETE | `/alternatives/{id}/` | Delete alternative | Yes |

---

## Inventory (`/api/v1/inventory/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/inventory/` | List inventory records | Yes |
| POST | `/inventory/` | Create inventory record | Yes |
| GET | `/inventory/{id}/` | Inventory detail | Yes |
| PATCH | `/inventory/{id}/` | Update inventory | Yes |
| DELETE | `/inventory/{id}/` | Delete inventory record | Yes |
| POST | `/inventory/{id}/receive/` | Receive stock | Yes |
| POST | `/inventory/{id}/issue/` | Issue stock | Yes |
| POST | `/inventory/{id}/reserve/` | Reserve stock | Yes |
| POST | `/inventory/{id}/release/` | Release reservation | Yes |
| POST | `/inventory/{id}/transfer/` | Transfer between warehouses | Yes |
| POST | `/inventory/{id}/return/` | Return stock | Yes |
| POST | `/inventory/{id}/adjust/` | Manual adjustment | Yes |
| POST | `/inventory/{id}/damage/` | Mark as damaged | Yes |
| POST | `/inventory/{id}/quarantine/` | Move to quarantine | Yes |
| GET | `/inventory/{id}/history/` | Transaction history | Yes |
| GET | `/inventory/{id}/stock-status/` | Required vs available comparison | Yes |

### Transactions (`/api/v1/inventory-transactions/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/transactions/` | List all transactions | Yes |
| GET | `/transactions/{id}/` | Transaction detail | Yes |

---

## Warehouses (`/api/v1/warehouses/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/warehouses/` | List warehouses | Yes |
| POST | `/warehouses/` | Create warehouse | Yes |
| GET | `/warehouses/{id}/` | Warehouse detail | Yes |
| PATCH | `/warehouses/{id}/` | Update warehouse | Yes |
| DELETE | `/warehouses/{id}/` | Soft-delete warehouse | Yes |

### Warehouse Locations (`/api/v1/warehouse-locations/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/locations/` | List locations | Yes |
| POST | `/locations/` | Create location | Yes |
| GET | `/locations/{id}/` | Location detail | Yes |
| PATCH | `/locations/{id}/` | Update location | Yes |
| DELETE | `/locations/{id}/` | Delete location | Yes |

---

## Repair Kits (`/api/v1/repair-kits/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/repair-kits/` | List kits | Yes |
| POST | `/repair-kits/` | Create kit | Yes |
| GET | `/repair-kits/{id}/` | Kit detail | Yes |
| PATCH | `/repair-kits/{id}/` | Update kit | Yes |
| DELETE | `/repair-kits/{id}/` | Soft-delete kit | Yes |
| POST | `/repair-kits/{id}/add-item/` | Add item to kit | Yes |
| POST | `/repair-kits/{id}/remove-item/` | Remove item from kit | Yes |
| GET/POST | `/repair-kits/{id}/availability/` | Check kit availability | Yes |
| GET | `/repair-kits/{id}/shortages/` | List kit shortages | Yes |

### Kit Items (`/api/v1/repair-kit-items/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/items/` | List kit items | Yes |
| POST | `/items/` | Create kit item | Yes |
| GET | `/items/{id}/` | Kit item detail | Yes |
| PATCH | `/items/{id}/` | Update kit item | Yes |
| DELETE | `/items/{id}/` | Delete kit item | Yes |

---

## Procurement (`/api/v1/procurement/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/procurement/` | List requests | Yes |
| POST | `/procurement/` | Create request | Yes |
| GET | `/procurement/{id}/` | Request detail | Yes |
| PATCH | `/procurement/{id}/` | Update request | Yes |
| DELETE | `/procurement/{id}/` | Delete request | Yes |
| POST | `/procurement/{id}/transition/` | Transition status | Yes |
| GET | `/procurement/dashboard/` | Procurement dashboard data | Yes |
| GET | `/procurement/critical-parts/` | Critical parts needing procurement | Yes |
| POST | `/procurement/calculate-priority/` | Calculate request priority | Yes |
| POST | `/procurement/auto-requirement/` | Auto-generate from shortages | Yes |

### Procurement Items (`/api/v1/procurement-items/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/items/` | List items | Yes |
| POST | `/items/` | Create item | Yes |
| GET | `/items/{id}/` | Item detail | Yes |
| PATCH | `/items/{id}/` | Update item | Yes |
| DELETE | `/items/{id}/` | Delete item | Yes |

---

## Suppliers (`/api/v1/suppliers/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/suppliers/` | List suppliers | Yes |
| POST | `/suppliers/` | Create supplier | Yes |
| GET | `/suppliers/{id}/` | Supplier detail | Yes |
| PATCH | `/suppliers/{id}/` | Update supplier | Yes |
| DELETE | `/suppliers/{id}/` | Soft-delete supplier | Yes |

### Supplier Parts (`/api/v1/supplier-parts/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/parts/` | List supplier parts | Yes |
| POST | `/parts/` | Create supplier part | Yes |
| GET | `/parts/{id}/` | Supplier part detail | Yes |
| PATCH | `/parts/{id}/` | Update supplier part | Yes |
| DELETE | `/parts/{id}/` | Delete supplier part | Yes |

---

## Reports (`/api/v1/reports/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/reports/dashboard/` | Executive dashboard (KPIs, readiness, charts) | Yes |
| GET | `/reports/list/` | List available report types | Yes |
| GET | `/reports/generate/` | Generate report (`?type=X&format=json\|csv\|excel`) | Yes |
| POST | `/reports/import/spare-parts/` | Upload + validate Excel import | Yes |
| POST | `/reports/import/confirm/` | Execute validated import | Yes |
| GET | `/reports/import/history/` | Import audit history | Yes |

**Report types:** spare_parts_availability, critical_spare_parts, inventory_shortage, procurement_requirements, turbine_readiness, repair_kit_availability, low_stock, inventory_valuation, warehouse_inventory, long_lead_time

---

## Notifications (`/api/v1/notifications/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/notifications/` | List notifications | Yes |
| GET | `/notifications/{id}/` | Notification detail | Yes |
| GET | `/notifications/unread-count/` | Get unread count | Yes |
| POST | `/notifications/{id}/mark-read/` | Mark single as read | Yes |
| POST | `/notifications/mark-all-read/` | Mark all as read | Yes |

---

## Audit Logs (`/api/v1/audit-logs/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/audit-logs/` | List audit logs | Admin |
| GET | `/audit-logs/{id}/` | Audit log detail | Admin |

---

## Risk Engine (`/api/v1/risk-engine/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/risk-engine/calculate-criticality/` | Calculate criticality score | Yes |
| POST | `/risk-engine/assess-risk/` | Full risk assessment | Yes |
| POST | `/risk-engine/equipment-risk/` | Equipment-level risk | Yes |
| POST | `/risk-engine/spare-risk/` | Spare part risk | Yes |
| POST | `/risk-engine/redundancy/` | Calculate redundancy | Yes |

### Weight Configuration (`/api/v1/risk-engine/weights/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/weights/` | List weight configs | Yes |
| POST | `/weights/` | Create weight config | Yes |
| GET | `/weights/{id}/` | Weight config detail | Yes |
| PATCH | `/weights/{id}/` | Update weight config | Yes |

### Assessments (`/api/v1/risk-engine/assessments/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/assessments/` | List assessments | Yes |
| POST | `/assessments/` | Create assessment | Yes |
| GET | `/assessments/{id}/` | Assessment detail | Yes |

---

## Global Search (`/api/v1/search/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/search/?q=<query>&limit=5` | Search across 8 entity groups | Yes |

**Search groups:** Turbines, Systems, Equipment, Components, Spare Parts, Suppliers, Warehouses, Procurement Requests

---

## Maintenance (`/api/v1/maintenance/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/maintenance/` | List maintenance records | Yes |
| POST | `/maintenance/` | Create record | Yes |
| GET | `/maintenance/{id}/` | Record detail | Yes |
| PATCH | `/maintenance/{id}/` | Update record | Yes |
| DELETE | `/maintenance/{id}/` | Delete record | Yes |

---

## Documents (`/api/v1/documents/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| GET | `/documents/` | List documents | Yes |
| POST | `/documents/` | Create document | Yes |
| GET | `/documents/{id}/` | Document detail | Yes |
| PATCH | `/documents/{id}/` | Update document | Yes |
| DELETE | `/documents/{id}/` | Delete document | Yes |

---

## Filtering & Search

All list endpoints support:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `?search=keyword` | Full-text search | `?search=bearing` |
| `?field=value` | Exact filter | `?status=active` |
| `?field__lookup=value` | Lookup filter | `?quantity_on_hand__gte=10` |
| `?ordering=field` | Ascending sort | `?ordering=created_at` |
| `?ordering=-field` | Descending sort | `?ordering=-criticality` |
| `?page=2` | Page number | `?page=2&page_size=50` |

---

## Response Format

### Success
```json
{
  "success": true,
  "data": { ... },
  "detail": "Optional message"
}
```

### Error
```json
{
  "success": false,
  "detail": "Error description",
  "errors": { "field_name": ["Error message"] }
}
```

### Paginated
```json
{
  "count": 100,
  "next": "http://api/v1/resource/?page=2",
  "previous": null,
  "results": [...]
}
```

---

## API Schema

Interactive documentation:
- **Swagger UI**: `/api/v1/schema/docs/`
- **ReDoc**: `/api/v1/schema/redoc/`
- **OpenAPI Schema**: `/api/v1/schema/schema/`
