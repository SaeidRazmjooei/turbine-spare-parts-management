# API Documentation – Turbine Spare Parts & Inventory Management System

## Overview

The API follows RESTful conventions, versioned under `/api/v1/`. All responses use a consistent JSON envelope. Authentication is JWT-based.

## Authentication

### Login
```
POST /api/v1/accounts/login/
Content-Type: application/json

{
  "username": "john.doe",
  "password": "secure_password"
}
```

**Response (200):**
```json
{
  "success": true,
  "data": {
    "access": "eyJ...",
    "refresh": "eyJ...",
    "user": { ... }
  }
}
```

### Token Refresh
```
POST /api/v1/accounts/token/refresh/
Content-Type: application/json

{ "refresh": "eyJ..." }
```

### Logout
```
POST /api/v1/accounts/logout/
Authorization: Bearer <access_token>
Content-Type: application/json

{ "refresh": "eyJ..." }
```

## Common Headers

```
Authorization: Bearer <access_token>
Content-Type: application/json
Accept: application/json
```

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
  "errors": {
    "field_name": ["Error message"]
  }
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

## Endpoints

### Accounts (`/api/v1/accounts/`)

| Method | Endpoint | Description | Auth |
|--------|----------|-------------|------|
| POST | `/login/` | JWT login | No |
| POST | `/logout/` | Blacklist refresh token | Yes |
| POST | `/token/refresh/` | Refresh access token | No |
| GET | `/profile/` | Current user profile | Yes |
| GET | `/users/` | List users (paginated) | Yes |
| POST | `/users/` | Create user | Admin |
| GET | `/users/{id}/` | User detail | Yes |
| PATCH | `/users/{id}/` | Update user | Admin |
| DELETE | `/users/{id}/` | Delete user | Admin |
| GET/PATCH | `/users/me/` | Current user profile | Yes |
| POST | `/users/{id}/change-password/` | Change password | Yes/Admin |
| POST | `/users/{id}/toggle-active/` | Toggle active status | Admin |
| GET | `/roles/` | List roles | Admin |
| POST | `/roles/` | Create role | Admin |

### Turbines (`/api/v1/turbines/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List turbines (paginated, filterable) |
| POST | `/` | Create turbine |
| GET | `/{id}/` | Turbine detail |
| PATCH | `/{id}/` | Update turbine |
| DELETE | `/{id}/` | Soft-delete turbine |
| GET | `/{id}/equipment/` | List equipment for turbine |
| GET | `/{id}/maintenance-history/` | Maintenance history |

### Spare Parts (`/api/v1/spare-parts/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List spare parts (paginated, filterable) |
| POST | `/` | Create spare part |
| GET | `/{id}/` | Spare part detail |
| PATCH | `/{id}/` | Update spare part |
| DELETE | `/{id}/` | Soft-delete spare part |
| GET | `/{id}/alternatives/` | List alternatives |
| GET | `/{id}/inventory/` | Stock across warehouses |
| GET | `/{id}/suppliers/` | Supplier list for part |

### Inventory (`/api/v1/inventory/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List inventory records |
| POST | `/` | Create inventory record |
| GET | `/{id}/` | Inventory detail |
| POST | `/receive/` | Receive stock |
| POST | `/issue/` | Issue stock |
| POST | `/transfer/` | Transfer between warehouses |
| POST | `/adjust/` | Manual adjustment |
| GET | `/transactions/` | Transaction history |

### Warehouses (`/api/v1/warehouses/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List warehouses |
| POST | `/` | Create warehouse |
| GET | `/{id}/` | Warehouse detail |
| GET | `/{id}/locations/` | List locations |
| GET | `/{id}/inventory/` | Warehouse inventory |

### Procurement (`/api/v1/procurement/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List procurement requests |
| POST | `/` | Create request |
| GET | `/{id}/` | Request detail |
| PATCH | `/{id}/` | Update request |
| POST | `/{id}/submit/` | Submit for approval |
| POST | `/{id}/approve/` | Approve request |
| POST | `/{id}/reject/` | Reject request |

### Suppliers (`/api/v1/suppliers/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List suppliers |
| POST | `/` | Create supplier |
| GET | `/{id}/` | Supplier detail |
| GET | `/{id}/parts/` | Supplier parts catalog |

### Maintenance (`/api/v1/maintenance/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List maintenance records |
| POST | `/` | Create record |
| GET | `/{id}/` | Record detail |

### Reports (`/api/v1/reports/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/inventory-summary/` | Inventory summary report |
| GET | `/low-stock/` | Low stock alerts |
| GET | `/procurement-history/` | Procurement history |
| GET | `/maintenance-schedule/` | Maintenance schedule |

### Notifications (`/api/v1/notifications/`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | List notifications |
| PATCH | `/{id}/` | Mark as read |
| POST | `/mark-all-read/` | Mark all as read |

## Filtering & Search

All list endpoints support:

- **Search**: `?search=keyword` – full-text search on configured fields
- **Filtering**: `?field_name=value` – filter by exact or lookup values
- **Ordering**: `?ordering=field_name` or `?ordering=-field_name` (descending)
- **Pagination**: `?page=2&page_size=50`

### Date Range Filtering
```
?created_after=2024-01-01&created_before=2024-12-31
```

## API Schema

Interactive API documentation is available at:
- **Swagger UI**: `/api/v1/schema/docs/`
- **ReDoc**: `/api/v1/schema/redoc/`
- **OpenAPI Schema**: `/api/v1/schema/schema/`
