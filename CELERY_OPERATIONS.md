# Celery Operations

This project keeps the existing Celery configuration and stabilizes runtime supervision with systemd and Flower.

## Environment

Add these values to `.env` on the server:

```env
REDIS_HOST=127.0.0.1
REDIS_PORT=6379
REDIS_PASSWORD=
REDIS_DB=0
CELERY_BROKER_URL=
CELERY_RESULT_BACKEND=
FLOWER_PORT=5555
FLOWER_BASIC_AUTH=admin:change-me
```

If `CELERY_BROKER_URL` and `CELERY_RESULT_BACKEND` are empty, Django builds the Redis URL from the Redis variables.

## Install Services

Copy the unit files from `deploy/systemd/` to `/etc/systemd/system/`, then reload systemd:

```bash
sudo cp deploy/systemd/wewa-celery*.service /etc/systemd/system/
sudo cp deploy/systemd/wewa-flower.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now wewa-celery.service
sudo systemctl enable --now wewa-celery-beat.service
sudo systemctl enable --now wewa-flower.service
```

## Monitoring

Flower is available on port `5555` by default:

```bash
sudo systemctl status wewa-celery.service
sudo journalctl -u wewa-celery.service -f
sudo journalctl -u wewa-flower.service -f
```

The unit files use `Restart=always`, so workers are relaunched automatically after a crash. Keep Flower behind a firewall or reverse proxy and always set `FLOWER_BASIC_AUTH`.
