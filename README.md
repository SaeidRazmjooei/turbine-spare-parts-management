# Turbine Spare Parts & Inventory Management System

> Enterprise-grade web application for managing turbine spare parts, inventory, procurement, warehouses, and maintenance operations.

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.12+, Django 4.2+, Django REST Framework |
| **Frontend** | Vue 3, TypeScript, Vite, Pinia, Tailwind CSS |
| **Database** | PostgreSQL 16 |
| **Auth** | JWT (SimpleJWT) with token refresh |
| **Infrastructure** | Docker, Docker Compose, Nginx |

## Quick Start

### Prerequisites
- Docker and Docker Compose installed
- Git

### 1. Clone the repository
```bash
git clone <repository-url>
cd turbine-spare-parts
```

### 2. Create environment file
```bash
cp .env.example .env
# Edit .env with your configuration (or use defaults for development)
```

### 3. Start with Docker
```bash
# Development mode (with hot reload)
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build

# Or production mode
docker compose up --build -d
```

### 4. Access the application
| Service | URL |
|---------|-----|
| Frontend | http://localhost:3000 (prod) or http://localhost:5173 (dev) |
| Backend API | http://localhost:8000/api/v1/ |
| API Docs | http://localhost:8000/api/v1/schema/docs/ |
| Django Admin | http://localhost:8000/admin/ |
| MailHog (dev) | http://localhost:8025 |

### 5. Create a superuser
```bash
docker compose exec backend python manage.py createsuperuser
```

## Development Without Docker

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Configure database connection in .env or settings
python manage.py migrate
python manage.py runserver
```

### Frontend
```bash
cd frontend
npm install   # or bun install
npm run dev
```

## Project Structure

```
/
├── backend/                    # Django backend
│   ├── config/                 # Django settings
│   │   ├── settings/           # Environment-specific settings
│   │   ├── urls.py             # Root URL configuration
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── apps/                   # Domain applications
│   │   ├── accounts/           # Users, roles, JWT auth
│   │   ├── turbines/           # Turbine management
│   │   ├── equipment/          # Equipment tracking
│   │   ├── spare_parts/        # Spare part catalog
│   │   ├── inventory/          # Stock management
│   │   ├── warehouses/         # Warehouse locations
│   │   ├── repair_kits/        # Repair kit assembly
│   │   ├── procurement/        # Purchase requests
│   │   ├── suppliers/          # Supplier directory
│   │   ├── maintenance/        # Maintenance records
│   │   ├── documents/          # Document management
│   │   ├── reports/            # Analytics & reports
│   │   ├── notifications/      # In-app notifications
│   │   ├── audit_logs/         # Audit trail
│   │   └── core/               # Shared base models & utilities
│   ├── utils/                  # Shared utilities
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # Vue 3 frontend
│   ├── src/
│   │   ├── assets/             # Global CSS
│   │   ├── components/         # Reusable components
│   │   ├── composables/        # Vue composables
│   │   ├── layouts/            # Page layouts
│   │   ├── router/             # Vue Router config
│   │   ├── services/           # API service layer
│   │   ├── stores/             # Pinia stores
│   │   ├── types/              # TypeScript definitions
│   │   ├── utils/              # Utility functions
│   │   └── views/              # Page components
│   ├── package.json
│   ├── vite.config.ts
│   ├── tailwind.config.js
│   └── Dockerfile
├── docs/                       # Documentation
│   ├── architecture.md
│   ├── database.md
│   ├── api.md
│   ├── business-rules.md
│   └── development-roadmap.md
├── docker-compose.yml          # Docker Compose config
├── docker-compose.dev.yml      # Development overrides
├── .env.example                # Environment variables template
├── .gitignore
├── AGENTS.md                   # AI agent guidance
└── README.md
```

## API Overview

All endpoints are under `/api/v1/` and require JWT authentication (except login/refresh).

| Module | Endpoint | Description |
|--------|----------|-------------|
| Auth | `POST /accounts/login/` | JWT login |
| Users | `GET/POST /accounts/users/` | User management |
| Turbines | `GET/POST /turbines/` | Turbine CRUD |
| Equipment | `GET/POST /equipment/` | Equipment CRUD |
| Spare Parts | `GET/POST /spare-parts/` | Spare part catalog |
| Inventory | `GET/POST /inventory/` | Stock management |
| Warehouses | `GET/POST /warehouses/` | Warehouse management |
| Procurement | `GET/POST /procurement/` | Purchase requests |
| Suppliers | `GET/POST /suppliers/` | Supplier directory |
| Maintenance | `GET/POST /maintenance/` | Maintenance records |
| Reports | `GET /reports/*` | Analytics & reports |

Full API documentation: [docs/api.md](docs/api.md)

## Documentation

- [Architecture](docs/architecture.md) – System design and patterns
- [Database](docs/database.md) – Schema design and ERD
- [API](docs/api.md) – Complete API reference
- [Business Rules](docs/business-rules.md) – Domain rules and constraints
- [Development Roadmap](docs/development-roadmap.md) – Phase-by-phase plan

## Development Phases

1. **Phase 1** ✅ – Architecture & Foundation (current)
2. **Phase 2** – Core Domain Models & CRUD APIs
3. **Phase 3** – Business Logic & Workflows
4. **Phase 4** – Reports, Analytics & Advanced Features
5. **Phase 5** – Production Hardening & Deployment

## License

Proprietary – Internal use only.
