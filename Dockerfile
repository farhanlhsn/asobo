FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt gunicorn==23.0.0

# Katalog BoardGameGeek (~39 MB) diunduh saat build dan diverifikasi SHA-256
COPY scripts/download_data.py scripts/download_data.py
RUN python scripts/download_data.py

COPY . .

RUN useradd --system --uid 10001 asobo && chown -R asobo /app
USER asobo

EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "--preload", "--forwarded-allow-ips=*", "--access-logfile", "-", "app:create_app()"]
