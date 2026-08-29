# Architecture – Turbine Spare Parts & Inventory Management System

## Overview

This document describes the high-level architecture of the Turbine Spare Parts & Inventory Management System (TSPIMS), an enterprise web application for managing turbine spare parts, inventory, procurement, and maintenance operations.

## System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Client (Browser)                       │
│  Vue 3 + TypeScript + Vite + Pinia + Tailwind CSS        │
└───────────────────────────┬─────────────────────────────┘
                            │ HTTP/REST (JSON)
                            ▼
┌─────────────────────────────────────────────────────────┐
│                  Nginx (Reverse Proxy)                    │
│  Static files / API proxy / SPA routing                   │
└───────────────────────────┬─────────────────────────────┘
                            │
              ┌─────────────┼─────────────┐
              ▼             ▼             ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│ Django REST  │  │  PostgreSQL  │  │  File Storage │
│ Framework    │  │  Database    │  │  (Media/S3)   │
│ (API)        │  │              │  │               │
└──────────────┘  └──────────────┘  └──────────────┘
```

## Backend Architecture

### Technology Stack

> **Status**: All 20 phases are complete. 16 Django apps, 60+ API endpoints, 438 tests.
- **Framework**: Django 4.2+ with Django REST Framework
- **Database**: PostgreSQL 16
- **Authentication**: JWT (SimpleJWT) with token refresh
- **API Schema**: drf-spectacular (OpenAPI 3.0)

### Design Patterns

#### 1. Modular App Architecture
Each business domain is isolated into its own Django app under `apps/`:

```
apps/
├── accounts/          # Users, roles, permissions, JWT auth
├── turbines/          # Turbine management, systems, specs
├── equipment/         # Equipment tracking, components
├── spare_parts/       # Spare part catalog, alternatives
├── inventory/         # Stock management, transactions
├── warehouses/        # Warehouse locations, bins
├── repair_kits/       # Repair kit assembly
├── procurement/       # Purchase requests, orders
├── suppliers/         # Supplier directory
├── maintenance/       # Maintenance records
├── documents/         # Document management
├── reports/           # Analytics, reporting, Excel import/export
├── notifications/     # In-app notifications (8 types, priority-based)
├── audit_logs/        # Immutable audit trail
├── risk_engine/       # Criticality scoring, redundancy, risk calculation
└── core/              # Shared base models, enums, global search, utilities
```

#### 2. Layered Architecture (per app)
Each domain app follows this structure:

```
apps/<domain>/
├── apps.py            # Django app configuration
├── models.py          # Domain models (Django ORM)
├── serializers.py     # DRF serializers (validation, serialization)
├── views.py           # DRF viewsets and API views
├── urls.py            # URL routing
├── filters.py         # django-filter FilterSets
├── services.py        # Business logic layer (optional)
├── admin.py           # Django admin configuration
└── migrations/        # Database migrations
```

#### 3. Service Layer Pattern
Complex business logic goes in `services.py`, keeping views thin and models focused on data:

```python
# services.py
class InventoryService:
    @staticmethod
    def transfer_stock(sku, from_warehouse, to_warehouse, quantity):
        # Business logic here
        ...

# views.py
class InventoryViewSet(ViewSet):
    @action(detail=False, methods=["post"])
    def transfer(self, request):
        InventoryService.transfer_stock(...)
```

#### 4. Shared Utilities (`utils/`)
- `pagination.py` – Standard, small, and large pagination classes
- `permissions.py` – Role-based permission classes
- `filters.py` – Base filter sets with common date/status filters
- `exceptions.py` – Custom exception handler with consistent error envelope

### API Design

#### URL Convention
All API endpoints are versioned under `/api/v1/`:

```
/api/v1/accounts/login/
/api/v1/accounts/users/
/api/v1/turbines/
/api/v1/spare-parts/
/api/v1/inventory/
/api/v1/warehouses/
/api/v1/procurement/
...
```

#### Response Envelope
All responses follow a consistent format:

**Success:**
```json
{
  "success": true,
  "data": { ... },
  "detail": "Message"
}
```

**Error:**
```json
{
  "success": false,
  "detail": "Error message",
  "errors": { "field": ["error messages"] }
}
```

**Paginated:**
```json
{
  "count": 100,
  "next": "http://api/v1/resource/?page=2",
  "previous": null,
  "results": [...]
}
```

## Frontend Architecture

### Technology Stack
- **Framework**: Vue 3 (Composition API + `<script setup>`)
- **Language**: TypeScript (strict mode)
- **Build**: Vite 5
- **State**: Pinia
- **Routing**: Vue Router 4
- **Styling**: Tailwind CSS 3
- **HTTP**: Axios with JWT interceptors

### Directory Structure

```
frontend/src/
├── assets/            # Global CSS, images
├── components/        # Shared reusable components
│   ├── common/        # Generic UI components
│   ├── layout/        # Layout-specific components
│   └── ui/            # Low-level UI primitives
├── composables/       # Vue composables (hooks)
├── layouts/           # Page layout components
├── modules/           # Feature-specific modules
├── router/            # Vue Router configuration
├── services/          # API service layer
├── stores/            # Pinia stores
├── types/             # TypeScript type definitions
├── utils/             # Utility functions
└── views/             # Page components
    ├── auth/          # Login, register
    ├── dashboard/     # Dashboard
    ├── turbines/      # Turbine views
    ├── equipment/     # Equipment views
    ├── spare_parts/   # Spare parts views
    ├── inventory/     # Inventory views
    ├── warehouses/    # Warehouse views
    ├── repair_kits/   # Repair kit views
    ├── procurement/   # Procurement views
    ├── suppliers/     # Supplier views
    ├── reports/       # Reports views
    └── admin/         # Admin views
```

### Key Patterns

1. **Composition API with `<script setup>`** – All components use the modern Vue 3 syntax
2. **Pinia stores** – Centralized state management with TypeScript inference
3. **API service layer** – Axios instance with JWT interceptors handles all HTTP
4. **Composables** – Reusable logic extracted into `use*` functions
5. **TypeScript strict mode** – Full type safety across the frontend
6. **Tailwind CSS** – Utility-first CSS with custom design tokens

## Infrastructure

### Docker Compose
- **PostgreSQL 16**: Primary data store
- **Django Backend**: API server with gunicorn
- **Nginx**: Reverse proxy, static file serving, SPA routing
- **MailHog** (dev only): Email testing

### Environments
| Environment | Django Settings | Database | Debug |
|------------|----------------|----------|-------|
| Development | `config.settings.development` | Local PostgreSQL | True |
| Testing | `config.settings.testing` | SQLite in-memory | False |
| Production | `config.settings.production` | Managed PostgreSQL | False |

## Security

- JWT authentication with automatic token refresh
- Role-based access control (RBAC) via Django permissions
- CORS configuration per environment
- CSRF protection
- SQL injection prevention via Django ORM
- XSS protection via Vue's template escaping
- Rate limiting on API endpoints
- Security headers in production (HSTS, CSP, etc.)

## Data Flow

```
User Action → Vue Component → Pinia Store → API Service → Axios
    → JWT Interceptor → Django API → Serializer → ViewSet
    → Service Layer → Django ORM → PostgreSQL
    → Response → Serializer → JSON → Axios → Store → Component → UI
```
