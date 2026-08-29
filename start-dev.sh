#!/bin/bash
# Start both backend and frontend for cloud development

echo "Starting Turbine Spare Parts System..."

# Start PostgreSQL if not running
pg_isready -q 2>/dev/null || pg_ctlcluster 14 main start 2>/dev/null

# Start Django backend in background
cd /home/daytona/codebase/backend
export DJANGO_SETTINGS_MODULE=config.settings.development
export SECRET_KEY="cloud-dev-secret-key-not-for-production"
export DEBUG="True"
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="tspims"
export DB_USER="tspims_user"
export DB_PASSWORD="tspims_password"

python3 manage.py migrate --run-syncdb 2>&1 | tail -5
python3 manage.py create_test_admin 2>&1 | tail -3

echo "Starting Django on port 8000..."
python3 manage.py runserver 0.0.0.0:8000 > /tmp/django.log 2>&1 &
DJANGO_PID=$!
echo "Django PID: $DJANGO_PID"

# Wait for Django to be ready
sleep 3

# Start Vite frontend
cd /home/daytona/codebase/frontend
echo "Starting Vite frontend on port 5173..."
bun run dev > /tmp/vite.log 2>&1 &
VITE_PID=$!
echo "Vite PID: $VITE_PID"

# Wait for services to be ready
sleep 5

echo "=== Services Status ==="
echo "Django: http://localhost:8000"
echo "Frontend: http://localhost:5173"
echo ""
echo "Checking Django..."
curl -s -o /dev/null -w "Django HTTP Status: %{http_code}\n" http://localhost:8000/api/v1/accounts/login/ || echo "Django not responding"
echo ""
echo "Checking Frontend..."
curl -s -o /dev/null -w "Frontend HTTP Status: %{http_code}\n" http://localhost:5173/ || echo "Frontend not responding"
echo ""
echo "Logs available at:"
echo "  Django: /tmp/django.log"
echo "  Vite: /tmp/vite.log"
