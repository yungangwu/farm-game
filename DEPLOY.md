# FarmJoy (快乐农场) - Deployment Guide

## Architecture

```
                    ┌─────────────┐
                    │   Internet  │
                    └──────┬──────┘
                           │ :80 / :443
                    ┌──────▼──────┐
                    │   Nginx     │
                    │  (frontend) │
                    │  + reverse  │
                    │   proxy     │
                    └──┬─────┬───┘
                       │     │
              /api/    │     │  /ws/
              /v1/*    │     │  websocket
                    ┌──▼─────▼───┐
                    │  FastAPI    │
                    │  (backend)  │
                    └──┬─────┬───┘
                       │     │
                ┌──────▼──┐ ┌▼──────┐
                │PostgreSQL│ │ Redis │
                └─────────┘ └───────┘
```

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env
# Edit .env — set POSTGRES_PASSWORD and SECRET_KEY!

# 2. Deploy
chmod +x deploy.sh
./deploy.sh

# 3. Open
#    Frontend:  http://localhost
#    API Docs:  http://localhost/api/v1/
```

## Environment Variables

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_DB` | `farmjoy` | Database name |
| `POSTGRES_USER` | `farmjoy` | Database user |
| `POSTGRES_PASSWORD` | *(required)* | Database password |
| `SECRET_KEY` | *(required)* | JWT signing key (64+ chars) |
| `REDIS_URL` | `redis://redis:6379/0` | Redis connection URL |
| `LOG_LEVEL` | `INFO` | Backend log level (DEBUG/INFO/WARNING) |
| `ENVIRONMENT` | `production` | `production` or `development` |
| `CORS_ORIGINS` | *(empty)* | Comma-separated allowed origins |
| `HTTP_PORT` | `80` | Nginx HTTP port |
| `HTTPS_PORT` | `443` | Nginx HTTPS port |

## Deploy Script Commands

```bash
./deploy.sh              # Full deploy (backup → build → migrate → test → health check)
./deploy.sh --skip-tests # Deploy without running tests
./deploy.sh rollback     # Restore last DB backup and restart
./deploy.sh backup       # Just backup the database
```

## Production HTTPS Setup

1. Set your domain in `.env`:
   ```bash
   DOMAIN=farmjoy.example.com
   SSL_EMAIL=admin@example.com
   ```

2. Uncomment the `certbot` service in `docker-compose.yml`

3. Uncomment the SSL directives in `frontend/nginx.conf`:
   - `listen 443 ssl http2;`
   - `ssl_certificate` / `ssl_certificate_key`
   - HTTP→HTTPS redirect server block

4. Generate initial certificate:
   ```bash
   docker compose run --rm certbot
   ```

5. Set up cron for auto-renewal:
   ```bash
   # Add to crontab: 0 3 * * * cd /path/to/farm-game && docker compose run --rm certbot
   ```

## Monitoring

### View Logs

```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f backend    # structured JSON logs
docker compose logs -f frontend   # nginx access/error logs
docker compose logs -f db         # PostgreSQL logs
```

### Log Structure

Backend logs are structured JSON:
```json
{
  "timestamp": "2026-05-25T21:00:00+00:00",
  "level": "INFO",
  "logger": "app.main",
  "message": "FarmJoy backend started successfully",
  "module": "main",
  "function": "lifespan",
  "line": 46
}
```

### Resource Limits

| Service | Memory Limit | CPU Limit |
|---|---|---|
| PostgreSQL | 512M | 1.0 |
| Redis | 384M | 0.5 |
| Backend | 512M | 1.0 |
| Frontend (Nginx) | 128M | 0.5 |

### Health Endpoints

- `GET /health` — Backend health check (returns `{"status": "ok"}`)
- Docker health checks run every 30s on all services

## Database Migrations

```bash
# Run migrations (auto-runs during deploy)
docker compose exec backend alembic upgrade head

# Create a new migration
docker compose exec backend alembic revision --autogenerate -m "description"

# Rollback one step
docker compose exec backend alembic downgrade -1
```

## Backup & Recovery

Backups are automatically created before each deploy in `./backups/`.

```bash
# Manual backup
./deploy.sh backup

# Restore from backup
docker compose exec -T db psql -U farmjoy farmjoy < backups/db_YYYYMMDD_HHMMSS.sql

# Rollback (restore + restart)
./deploy.sh rollback
```

## Network Security

- **Backend network**: Internal only (no internet egress) — PostgreSQL and Redis
- **Frontend network**: Bridge — Nginx is the only service exposed to the internet
- Database and Redis ports are NOT exposed externally
- Nginx rate limits: 30 req/min for API, 5 req/min for auth endpoints
- Security headers: X-Frame-Options, X-Content-Type-Options, CSP

## Troubleshooting

```bash
# Check service status
docker compose ps

# Restart a single service
docker compose restart backend

# Rebuild after code changes
docker compose build backend
docker compose up -d backend

# Shell into a container for debugging
docker compose exec backend sh
docker compose exec db psql -U farmjoy

# Check disk usage
docker system df
```
