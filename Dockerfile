FROM python:3.12-slim

# Don't buffer stdout/stderr — we want to see logs immediately in `docker logs`.
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# System deps needed to build psycopg2 against Postgres.
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN adduser --disabled-password --no-create-home appuser
USER appuser

EXPOSE 8000

# Run migrations, then start gunicorn. In a real production setup,
# migrations would run as a separate release step, not on every boot -
# but for a docker-compose demo this keeps `docker compose up` a one-liner.
CMD ["sh", "-c", "python manage.py migrate --noinput && gunicorn tender_tracker.wsgi:application --bind 0.0.0.0:8000 --workers 3"]
