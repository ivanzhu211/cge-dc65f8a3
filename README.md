# CryptoSettlement Gateway Engine

Minimal Django REST Framework backend for wallet registration, payment request lifecycle tracking, audit logs, notifications, and simple analytics.

## Run locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r repo/requirements.txt
cd repo
python manage.py migrate --run-syncdb
python manage.py runserver 0.0.0.0:8000
```

## Docker

```bash
docker build -t cryptosettle -f Dockerfile .
docker run --rm -p 8000:8000 cryptosettle
```

## API surface

- `POST /api/auth/login/`
- `GET /api/auth/me/`
- `GET|POST /api/wallets/`
- `GET|POST /api/payments/`
- `POST /api/payments/batch/`
- `POST /api/payments/{id}/transition/`
- `GET /api/analytics/summary/`
- `GET /api/audit/logs/`
- `GET /api/notifications/`

The implementation defaults to SQLite for self-contained startup, but the settings also accept MySQL via environment variables.
