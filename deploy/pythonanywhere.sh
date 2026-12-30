#!/usr/bin/env bash
# Установка и обновление на PythonAnywhere. Запускать из папки проекта.
set -euo pipefail
cd "$(dirname "$0")/.."
PYTHON="${PYTHON:-python3.13}"

git pull --ff-only
[ -d .venv ] || "$PYTHON" -m venv .venv
.venv/bin/pip install --quiet --no-cache-dir -r requirements/base.txt

if [ ! -f .env ]; then
  (
    umask 077
    .venv/bin/python - "$USER" > .env.new <<'PY'
import secrets
import sys

host = f"{sys.argv[1].lower()}.pythonanywhere.com"
print(f"""DJANGO_SETTINGS_MODULE=config.settings.prod
SECRET_KEY={secrets.token_urlsafe(64)}
ALLOWED_HOSTS={host}
CSRF_TRUSTED_ORIGINS=https://{host}
ADMIN_URL=admin/
DJANGO_SUPERUSER_USERNAME=admin
DJANGO_SUPERUSER_EMAIL=
DJANGO_SUPERUSER_PASSWORD={secrets.token_urlsafe(15)}
PROXY_COUNT=1
SQLITE_JOURNAL=DELETE
HSTS_WHOLE_DOMAIN=0""")
PY
    mv .env.new .env
  )
fi

first_run=$([ -f db.sqlite3 ] && echo no || echo yes)
.venv/bin/python manage.py migrate --noinput
if [ "$first_run" = yes ]; then
  .venv/bin/python manage.py seed_demo
  .venv/bin/python manage.py createsuperuser --noinput
fi
.venv/bin/python manage.py collectstatic --noinput
.venv/bin/python manage.py check --deploy
echo "Готово. Нажмите Reload во вкладке Web. Логин и пароль администратора — в файле .env"
