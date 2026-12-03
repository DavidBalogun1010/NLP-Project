#!/bin/sh
set -eu

python manage.py migrate --noinput
python manage.py check
python manage.py collectstatic --noinput

exec "$@"
