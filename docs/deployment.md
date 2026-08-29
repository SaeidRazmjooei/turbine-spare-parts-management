# Deployment Guide — Turbine Spare Parts & Inventory Management System

## Overview

This document covers deploying the TSPIMS application to production using Docker Compose with PostgreSQL, Nginx, and Gunicorn.

---

## Prerequisites

- Docker 24+ and Docker Compose v2+
- 4GB+ RAM available for containers
- Domain name and SSL certificates (for HTTPS)
- SMTP server credentials (for email notifications)

---

## 1. Server Setup

### Recommended Specs

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| CPU | 2 cores | 4 cores |
| RAM | 4GB | 8GB |
| Storage | 20GB | 50GB+ SSD |
| OS | Ubuntu 22.04+ | Ubuntu 22.04 LTS |

### Install Docker

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Add user to docker group
sudo usermod -aG docker $USER
newgrp docker

# Verify
docker --version
docker compose version
```

---

## 2. Environment Configuration

### Create .env file

```bash
cp .env.example .env
```

### Required Variables

```bash
# Generate a secure secret key
python3 -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"

# Set in .env
SECRET_KEY=<generated-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database (use strong password)
DB_NAME=tspims
DB_USER=tspims_user
DB_PASSWORD=<strong-random-password>
DB_HOST=db
DB_PORT=5432

# CORS
CORS_ALLOWED_ORIGINS=https://yourdomain.com

# Email
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@yourdomain.com
```

### Security Checklist

- [ ] SECRET_KEY is unique and random (not the default)
- [ ] DB_PASSWORD is strong (16+ characters)
- [ ] DEBUG=False in production
- [ ] ALLOWED_HOSTS contains only your domain
- [ ] CORS_ALLOWED_ORIGINS contains only your frontend URL
- [ ] .env file is NOT committed to git

---

## 3. Docker Deployment

### Production Stack

```bash
# Build and start
docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile production up -d --build

# Run migrations
docker compose exec backend python manage.py migrate --noinput

# Create superuser
docker compose exec backend python manage.py createsuperuser

# Collect static files
docker compose exec backend python manage.py collectstatic --noinput

# Verify
docker compose ps
docker compose logs backend --tail=50
```

### Services

| Service | Container | Port | Description |
|---------|-----------|------|-------------|
| PostgreSQL | tspims_db | 5432 | Database |
| Backend | tspims_backend | 8000 | Django + Gunicorn |
| Frontend | tspims_frontend | 80 | Vue SPA (Nginx) |
| Nginx | tspims_nginx | 80, 443 | Reverse proxy |

---

## 4. SSL/HTTPS Setup

### Option A: Let's Encrypt (Recommended)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx -y

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.ydomain.com

# Auto-renewal (already set up by certbot)
sudo certbot renew --dry-run
```

### Option B: Custom SSL

1. Place certificates in `nginx/ssl/`
2. Uncomment the HTTPS server block in `nginx/nginx.conf`
3. Update certificate paths
4. Restart nginx: `docker compose restart nginx`

---

## 5. Database Management

### Backups

```bash
# Automated daily backup (add to crontab)
0 2 * * * docker compose exec -T db pg_dump -U tspims_user tspims > /backups/tspims_$(date +\%Y\%m\%d).sql

# Backup with compression
docker compose exec -T db pg_dump -U tspims_user tspims | gzip > /backups/tspims_$(date +%Y%m%d).sql.gz

# Restore
gunzip -c backup.sql.gz | docker compose exec -T db psql -U tspims_user tspims

# Or from uncompressed
cat backup.sql | docker compose exec -T db psql -U tspims_user tspims
```

### Database Initialization

```bash
# Fresh install
docker compose exec backend python manage.py migrate --noinput
docker compose exec backend python manage.py createsuperuser
```

---

## 6. Monitoring & Logs

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend
docker compose logs -f nginx

# Last 100 lines
docker compose logs --tail=100 backend
```

### Health Checks

```bash
# Backend health
curl -f http://localhost/api/v1/accounts/login/ || echo "Backend down"

# Database health
docker compose exec db pg_isready -U tspims_user

# Nginx health
curl -f http://localhost/ || echo "Nginx down"
```

### Resource Monitoring

```bash
# Container resource usage
docker stats

# Container status
docker compose ps
```

---

## 7. Updating

```bash
# Pull latest code
git pull origin main

# Rebuild and restart
docker compose -f docker-compose.yml -f docker-compose.prod.yml --profile production up -d --build

# Run migrations
docker compose exec backend python manage.py migrate --noinput

# Collect static files
docker compose exec backend python manage.py collectstatic --noinput

# Verify
docker compose logs backend --tail=20
```

---

## 8. Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| Database connection refused | Check `DB_HOST=db` (not `localhost`) in Docker |
| Static files not loading | Run `collectstatic` and check nginx volume mounts |
| CORS errors | Update `CORS_ALLOWED_ORIGINS` with your frontend URL |
| 502 Bad Gateway | Check backend logs: `docker compose logs backend` |
| Migration errors | Run `docker compose exec backend python manage.py migrate` |
| Permission denied | Check `.env` file permissions and DB credentials |

### Log Locations

| Service | Log Location |
|---------|-------------|
| Backend | stdout (captured by Docker) |
| Nginx | `/var/log/nginx/access.log`, `/var/log/nginx/error.log` |
| PostgreSQL | `docker compose logs db` |

---

## 9. Backup Strategy

### Daily Automated Backup

```bash
# Add to crontab: crontab -e
0 2 * * * cd /path/to/project && docker compose exec -T db pg_dump -U tspims_user tspims | gzip > /backups/tspims_$(date +\%Y\%m\%d).sql.gz

# Retain last 30 days
0 3 * * * find /backups -name "tspims_*.sql.gz" -mtime +30 -delete
```

### Backup Verification

```bash
# Test restore to temporary database
docker compose exec -T db createdb -U tspims_user tspims_test_restore
gunzip -c backup.sql.gz | docker compose exec -T db psql -U tspims_user tspims_test_restore
docker compose exec db dropdb -U tspims_user tspims_test_restore
```

---

## 10. Performance Tuning

### PostgreSQL

```sql
-- Check slow queries
SELECT query, calls, mean_time, total_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;

-- Connection count
SELECT count(*) FROM pg_stat_activity;
```

### Gunicorn Workers

```bash
# Rule of thumb: workers = (2 * CPU cores) + 1
# Set in .env:
GUNICORN_WORKERS=4
GUNICORN_TIMEOUT=120
```

### Redis Caching

```bash
# Install Redis
docker compose up -d redis

# Set in .env:
REDIS_URL=redis://redis:6379/0
```
