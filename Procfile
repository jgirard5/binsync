release: npm run build:css && python manage.py collectstatic --noinput && python manage.py migrate --noinput
web: daphne -b 0.0.0.0 -p ${PORT:-8000} config.asgi:application
