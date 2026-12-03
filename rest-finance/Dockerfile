FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=config.settings_production

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0

COPY . .

EXPOSE 8000

# Applique les migrations, prépare les fichiers statiques puis lance l'API.
CMD ["sh", "-c", "python manage.py migrate --noinput && python manage.py collectstatic --noinput --clear -v 0 && exec gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 2 --timeout 180 --access-logfile -"]
