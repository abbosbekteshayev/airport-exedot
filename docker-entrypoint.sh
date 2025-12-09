#!/bin/sh
# Simple entrypoint to validate critical environment variables before starting Django
set -e

required_envs="SECRET_KEY DB_HOST DB_USER DB_PASSWORD"
missing=0

for v in $required_envs; do
  eval val="\$$v"
  if [ -z "$val" ]; then
    echo "[entrypoint] ERROR: required env var '$v' is not set or empty"
    missing=1
  fi
done

if [ "$missing" -eq 1 ]; then
  echo "[entrypoint] One or more required env vars are missing. Exiting."
  exit 1
fi

# Если команду не передали, используем дефолтный runserver (для dev)
if [ "$#" -eq 0 ]; then
  set -- python manage.py runserver 0.0.0.0:8000
fi

echo "[entrypoint] All required env vars present. Starting command: $@"

exec "$@"
