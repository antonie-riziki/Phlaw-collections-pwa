#!/usr/bin/env bash
# Local development: installs, builds, migrates, seeds mock data and serves on http://localhost:8000
set -euo pipefail
cd "$(dirname "$0")"
export DJANGO_DEBUG="${DJANGO_DEBUG:-1}"
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q -r backend/requirements.txt
(cd frontend && npm ci --silent && npm run build)
cd backend
python manage.py migrate --noinput
python manage.py seed   # prints the owner login the first time only
exec python manage.py runserver "${1:-8000}"
