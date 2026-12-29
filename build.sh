#!/usr/bin/env bash
#
# Build step for the Railway and Render deployments.
#
# The platform runs this script before it starts the web process. Database
# migrations are not run here: Railway executes the "release" process type from
# the Procfile once per deploy, and Render runs the migration command from
# render.yaml, so the schema is upgraded exactly once.

set -euo pipefail

echo "==> Installing Python dependencies"
pip install --no-cache-dir -r requirements.txt

echo "==> Collecting static files"
python manage.py collectstatic --noinput

echo "==> Build finished"
