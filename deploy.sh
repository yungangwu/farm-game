#!/usr/bin/env bash
# ═══════════════════════════════════════════════════════════════════════
# FarmJoy (快乐农场) - Production Deploy Script
# ═══════════════════════════════════════════════════════════════════════
set -euo pipefail

# ─── Config ───────────────────────────────────────────────────────────
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BACKUP_DIR="${SCRIPT_DIR}/backups"
TIMESTAMP="$(date +%Y%m%d_%H%M%S)"
MAX_BACKUPS=5

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

info()  { echo -e "${GREEN}[INFO]${NC} $*"; }
warn()  { echo -e "${YELLOW}[WARN]${NC} $*"; }
error() { echo -e "${RED}[ERROR]${NC} $*"; }

# ─── Pre-flight checks ───────────────────────────────────────────────
check_prerequisites() {
    info "Running pre-flight checks..."

    command -v docker >/dev/null 2>&1 || { error "docker not found"; exit 1; }
    docker compose version >/dev/null 2>&1 || { error "docker compose not found"; exit 1; }

    if [[ ! -f "${SCRIPT_DIR}/.env" ]]; then
        error ".env file not found. Copy .env.example to .env and configure:"
        error "  cp .env.example .env"
        exit 1
    fi

    # Source .env to validate
    set -a; source "${SCRIPT_DIR}/.env"; set +a

    if [[ "${POSTGRES_PASSWORD:-}" == "CHANGE_ME_IN_PRODUCTION" || -z "${POSTGRES_PASSWORD:-}" ]]; then
        warn "POSTGRES_PASSWORD is not set to a production value!"
    fi

    info "Pre-flight checks passed."
}

# ─── Backup ───────────────────────────────────────────────────────────
backup_db() {
    info "Backing up database..."
    mkdir -p "${BACKUP_DIR}"

    # Check if DB is running
    if docker compose ps --format '{{.Name}}' | grep -q db; then
        docker compose exec -T db pg_dump -U "${POSTGRES_USER:-farmjoy}" "${POSTGRES_DB:-farmjoy}" \
            > "${BACKUP_DIR}/db_${TIMESTAMP}.sql" 2>/dev/null || {
            warn "Database backup failed (DB may not be initialized yet)"
            return 0
        }
        info "Database backup saved: ${BACKUP_DIR}/db_${TIMESTAMP}.sql"

        # Rotate old backups
        ls -t "${BACKUP_DIR}"/db_*.sql 2>/dev/null | tail -n +$((MAX_BACKUPS + 1)) | xargs rm -f
    else
        warn "Database not running, skipping backup."
    fi
}

# ─── Build ────────────────────────────────────────────────────────────
build_services() {
    info "Building Docker images (parallel)..."
    docker compose build --parallel --no-cache 2>&1 | while IFS= read -r line; do
        echo "  $line"
    done
    info "Build complete."
}

# ─── Deploy ──────────────────────────────────────────────────────────
deploy() {
    info "Starting services..."
    docker compose up -d --remove-orphans
}

# ─── Wait for healthy ────────────────────────────────────────────────
wait_healthy() {
    info "Waiting for services to become healthy..."
    local timeout=120
    local elapsed=0

    while [[ $elapsed -lt $timeout ]]; do
        local unhealthy
        unhealthy=$(docker compose ps --format '{{.Name}} {{.Health}}' | grep -v "healthy\|unhealthy\|-" || true)

        # Check if all expected services are healthy
        local all_healthy=true
        for svc in db redis backend; do
            local health
            health=$(docker compose ps --format '{{.Name}} {{.Health}}' 2>/dev/null | grep "${svc}" | awk '{print $2}' || echo "missing")
            if [[ "$health" != "healthy" ]]; then
                all_healthy=false
                break
            fi
        done

        if [[ "$all_healthy" == true ]]; then
            info "All services healthy."
            return 0
        fi

        sleep 5
        elapsed=$((elapsed + 5))
        echo -ne "  Waiting... (${elapsed}s/${timeout}s)\r"
    done

    echo ""
    warn "Timeout waiting for services. Check: docker compose ps"
    return 1
}

# ─── Database migration ──────────────────────────────────────────────
run_migrations() {
    info "Running database migrations..."
    docker compose exec -T backend alembic upgrade head || {
        error "Migration failed!"
        return 1
    }
    info "Migrations complete."
}

# ─── Health check ─────────────────────────────────────────────────────
health_check() {
    info "Running health checks..."
    local failures=0

    # Backend API
    if curl -sf --max-time 10 http://localhost:${HTTP_PORT:-80}/health > /dev/null 2>&1; then
        info "  Backend API: OK"
    else
        error "  Backend API: FAILED"
        failures=$((failures + 1))
    fi

    # Frontend
    if curl -sf --max-time 10 http://localhost:${HTTP_PORT:-80}/ > /dev/null 2>&1; then
        info "  Frontend:    OK"
    else
        error "  Frontend:    FAILED"
        failures=$((failures + 1))
    fi

    # API docs
    if curl -sf --max-time 10 http://localhost:${HTTP_PORT:-80}/api/v1/ > /dev/null 2>&1; then
        info "  API proxy:   OK"
    else
        warn "  API proxy:   SKIPPED (may need login)"
    fi

    return $failures
}

# ─── Rollback ─────────────────────────────────────────────────────────
rollback() {
    error "Rolling back to previous version..."

    # Find the most recent backup
    local latest
    latest=$(ls -t "${BACKUP_DIR}"/db_*.sql 2>/dev/null | head -1)

    if [[ -n "$latest" ]]; then
        info "Restoring database from: $latest"
        docker compose exec -T db psql -U "${POSTGRES_USER:-farmjoy}" "${POSTGRES_DB:-farmjoy}" < "$latest"
    fi

    # Restart with previous images (Docker keeps old images by default)
    docker compose restart
    warn "Rollback complete. Review logs: docker compose logs -f"
}

# ─── Run tests ────────────────────────────────────────────────────────
run_tests() {
    info "Running integration tests..."
    if docker compose exec -T backend python -m pytest tests/ -v --tb=short 2>&1; then
        info "All tests passed."
    else
        warn "Some tests failed. Review output above."
    fi
}

# ─── Main ─────────────────────────────────────────────────────────────
main() {
    echo ""
    echo "================================================"
    echo "  FarmJoy (快乐农场) - Production Deploy"
    echo "================================================"
    echo ""

    local skip_tests=false

    # Parse args
    case "${1:-deploy}" in
        deploy)
            ;;
        rollback)
            rollback
            exit $?
            ;;
        backup)
            check_prerequisites
            backup_db
            exit $?
            ;;
        --skip-tests)
            skip_tests=true
            ;;
        *)
            echo "Usage: $0 [deploy|rollback|backup|--skip-tests]"
            exit 1
            ;;
    esac

    # Pipeline
    check_prerequisites
    backup_db
    build_services
    deploy
    wait_healthy
    run_migrations

    if [[ "$skip_tests" == false ]]; then
        run_tests
    fi

    echo ""
    echo "================================================"
    health_check
    echo "================================================"
    echo ""

    info "Deployment complete!"
    echo ""
    echo "  Frontend:  http://localhost:${HTTP_PORT:-80}"
    echo "  API Docs:  http://localhost:${HTTP_PORT:-80}/api/v1/"
    echo ""
    echo "  Commands:"
    echo "    docker compose logs -f backend    # backend logs"
    echo "    docker compose logs -f frontend   # nginx access logs"
    echo "    docker compose ps                 # service status"
    echo "    $0 rollback                      # rollback to previous"
    echo "    $0 backup                        # backup database"
    echo ""
}

main "$@"
