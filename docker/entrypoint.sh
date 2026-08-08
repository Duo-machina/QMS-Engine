#!/bin/sh
set -e

echo "Waiting for database..."
python - <<'PY'
import os
import socket
import time

host = os.environ.get('DB_HOST', 'db')
port = int(os.environ.get('DB_PORT', '5432'))

while True:
    try:
        with socket.create_connection((host, port), timeout=5):
            break
    except OSError:
        print(f"Database {host}:{port} not ready, retrying...")
        time.sleep(2)
print("Database is ready.")
PY

echo "Running migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Seeding frameworks..."
python manage.py seed_frameworks || echo "Framework seeding skipped or already done."

echo "Starting $@"
exec "$@"