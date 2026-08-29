# Cloud Deployment Status

## ✅ All Services Running

### Service URLs

| Service | Local URL | Cloud URL |
|---------|-----------|-----------|
| **Frontend** | http://localhost:5173 | https://5173-ed2446b3-cef3-4682-87c4-a1d155026383.daytonaproxy01.net |
| **Backend API** | http://localhost:8000 | (proxied through frontend) |
| **Database** | localhost:5432 | (internal) |

### Ports

| Service | Port |
|---------|------|
| Frontend (Vite) | 5173 |
| Backend (Django) | 8000 |
| Database (PostgreSQL) | 5432 |

### Login Credentials

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `Admin@123456` |
| Email | `admin@example.com` |

### API Base URL

The frontend proxies all `/api` requests to the Django backend:
- Frontend → `http://localhost:5173/api/v1/...`
- Vite Proxy → `http://localhost:8000/api/v1/...`

### How to Access

1. Open the cloud URL in your browser:
   ```
   https://5173-ed2446b3-cef3-4682-87c4-a1d155026383.daytonaproxy01.net
   ```

2. You should see the login page

3. Enter the credentials above

4. You'll be redirected to the dashboard

### Services Running

| Service | Status | Process |
|---------|--------|---------|
| PostgreSQL | ✅ Running | Port 5432 |
| Django | ✅ Running | Port 8000 (PID varies) |
| Vite | ✅ Running | Port 5173 |

### Environment Variables

| Variable | Value | Purpose |
|----------|-------|---------|
| `DJANGO_SETTINGS_MODULE` | `config.settings.development` | Django config |
| `SECRET_KEY` | `cloud-dev-secret-key-not-for-production` | JWT signing |
| `DEBUG` | `True` | Debug mode |
| `DB_HOST` | `localhost` | PostgreSQL host |
| `DB_PORT` | `5432` | PostgreSQL port |
| `DB_NAME` | `tspims` | Database name |
| `DB_USER` | `tspims_user` | Database user |
| `DB_PASSWORD` | `tspims_password` | Database password |

### Logs

| Service | Log Location |
|---------|-------------|
| Django | `/tmp/django.log` |
| Vite | `/tmp/vite.log` |

### Troubleshooting

If Django stops running:
```bash
bash ensure-backend.sh
```

If you need to restart everything:
```bash
bash start-dev.sh
```

### Notes

- This is a **development/cloud testing** environment
- The backend is running with `DEBUG=True`
- CORS is configured for `localhost:5173` and `localhost:3000`
- The Vite dev server proxies API requests to Django
- Both services are accessible through the Freebuff cloud proxy
