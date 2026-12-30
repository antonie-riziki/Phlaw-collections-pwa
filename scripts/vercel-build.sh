#!/usr/bin/env bash
# Builds the static site into ./site and, for production only, migrates and seeds the database.
set -euo pipefail
cd "$(dirname "$0")/.."

(cd frontend && npm run build)
rm -rf site && cp -r frontend/dist site

command -v uv >/dev/null || pip3 install -q uv
uv venv -q --allow-existing --python 3.12 /tmp/buildenv
uv pip install -q --python /tmp/buildenv/bin/python -r backend/requirements.txt
PY=/tmp/buildenv/bin/python

# The demo product artwork is generated, not committed. Seeding a throwaway database recreates it.
DJANGO_DEBUG=1 DATABASE_URL=sqlite:////tmp/art.sqlite3 $PY backend/manage.py migrate -v0
DJANGO_DEBUG=1 DATABASE_URL=sqlite:////tmp/art.sqlite3 $PY backend/manage.py seed >/dev/null
mkdir -p site/media && cp -r backend/media/seed site/media/seed
rm -rf backend/media

$PY backend/manage.py collectstatic --noinput -v0
cp -r backend/staticfiles site/django-static

if [ "${VERCEL_ENV:-}" = "production" ]; then
  $PY backend/manage.py migrate --noinput
  $PY backend/manage.py seed   # does nothing once products exist
  rm -rf backend/media
fi
