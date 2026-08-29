#!/bin/bash
# Ensure Django backend is running for the cloud preview

# Start PostgreSQL if not running
pg_isready -q 2>/dev/null || pg_ctlcluster 14 main start 2>/dev/null

# Check if Django is already running
if pgrep -f "manage.py runserver" > /dev/null; then
    echo "Django is already running (PID: $(pgrep -f 'manage.py runserver'))"
    # Verify it's responding
    if curl -s -o /dev/null http://localhost:8000/api/v1/accounts/login/ 2>/dev/null; then
        echo "Django is responding on port 8000"
        exit 0
    else
        echo "Django is running but not responding, restarting..."
        pkill -f "manage.py runserver" 2>/dev/null
        sleep 2
    fi
fi

# Start Django
cd /home/daytona/codebase/backend
export DJANGO_SETTINGS_MODULE=config.settings.development
export SECRET_KEY="cloud-dev-secret-key-not-for-production"
export DEBUG="True"
export DB_HOST="localhost"
export DB_PORT="5432"
export DB_NAME="tspims"
export DB_USER="tspims_user"
export DB_PASSWORD="tspims_password"

python3 manage.py migrate --run-syncdb 2>&1 | tail -3
python3 manage.py create_test_admin 2>&1 | tail -2

echo "Starting Django backend on port 8000..."
nohup python3 manage.py runserver 0.0.0.0:8000 > /tmp/django.log 2>&1 &
sleep 3

# Verify
if curl -s -o /dev/null http://localhost:8000/api/v1/accounts/login/ 2>/dev/null; then
    echo "✅ Django backend is running and responding on port 8000"
else
    echo "❌ Django backend failed to start"
    cat /tmp/django.log | tail -20
    exit 1
fi
