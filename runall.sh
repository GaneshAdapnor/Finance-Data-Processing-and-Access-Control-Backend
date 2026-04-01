#!/usr/bin/env bash
# =============================================================================
# runall.sh — Start Finance Data Processing and Access Control Backend
# Usage: ./runall.sh
# =============================================================================
set -e

PROJECT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_FILE="/tmp/finance_app.log"
PID_FILE="/tmp/finance_app.pid"

# ── Colours ───────────────────────────────────────────────────────────────────
GREEN="\033[0;32m"
YELLOW="\033[1;33m"
CYAN="\033[0;36m"
RESET="\033[0m"

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}║   Finance Data Processing — Starting Up  ║${RESET}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${RESET}"
echo ""

# ── 1. PostgreSQL (Docker) ────────────────────────────────────────────────────
echo -e "${YELLOW}[1/3] Database${RESET}"

if docker ps --format '{{.Names}}' | grep -q "^finance_postgres$"; then
    echo "      PostgreSQL already running — skipping."

elif docker ps -a --format '{{.Names}}' | grep -q "^finance_postgres$"; then
    echo "      Container exists but stopped — restarting..."
    docker start finance_postgres > /dev/null
    echo -n "      Waiting for PostgreSQL"
    for i in $(seq 1 15); do
        docker exec finance_postgres pg_isready -U postgres -q 2>/dev/null && echo -e " ${GREEN}ready${RESET}" && break
        echo -n "." && sleep 1
    done

else
    echo "      Creating PostgreSQL container..."
    docker run -d \
        --name finance_postgres \
        -e POSTGRES_USER=postgres \
        -e POSTGRES_PASSWORD=password \
        -e POSTGRES_DB=finance_db \
        -p 5433:5432 \
        postgres:16-alpine > /dev/null
    echo -n "      Waiting for PostgreSQL"
    for i in $(seq 1 15); do
        docker exec finance_postgres pg_isready -U postgres -q 2>/dev/null && echo -e " ${GREEN}ready${RESET}" && break
        echo -n "." && sleep 1
    done
fi

# ── 2. Python virtual environment ─────────────────────────────────────────────
echo ""
echo -e "${YELLOW}[2/3] Environment${RESET}"

if [ ! -f "$PROJECT_DIR/.venv/bin/python3" ]; then
    echo "      Creating virtual environment..."
    python3 -m venv "$PROJECT_DIR/.venv"
    echo "      Installing dependencies..."
    "$PROJECT_DIR/.venv/bin/pip" install -r "$PROJECT_DIR/requirements.txt" -q
    echo -e "      ${GREEN}Dependencies installed.${RESET}"
else
    echo "      Virtual environment already exists — skipping."
fi

# ── 3. FastAPI server ─────────────────────────────────────────────────────────
echo ""
echo -e "${YELLOW}[3/3] API Server${RESET}"

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "      Server already running (PID $(cat "$PID_FILE")) — skipping."
else
    echo "      Starting FastAPI server..."
    cd "$PROJECT_DIR"
    .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload \
        > "$LOG_FILE" 2>&1 &
    echo $! > "$PID_FILE"
    echo -n "      Waiting for server"
    for i in $(seq 1 15); do
        curl -s http://localhost:8000/health > /dev/null 2>&1 && echo -e " ${GREEN}up${RESET}" && break
        echo -n "." && sleep 1
    done
fi

# ── Summary ───────────────────────────────────────────────────────────────────
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}║           All Services Running           ║${RESET}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${RESET}"
echo ""
echo -e "  ${GREEN}▸${RESET} API Base     :  http://localhost:8000/api/v1"
echo -e "  ${GREEN}▸${RESET} Swagger UI   :  http://localhost:8000/api/v1/docs"
echo -e "  ${GREEN}▸${RESET} Health Check :  http://localhost:8000/health"
echo -e "  ${GREEN}▸${RESET} Server PID   :  $(cat "$PID_FILE")"
echo -e "  ${GREEN}▸${RESET} Server Logs  :  $LOG_FILE"
echo ""
echo -e "  ${GREEN}▸${RESET} Admin Email  :  admin@financeapp.com"
echo -e "  ${GREEN}▸${RESET} Admin Pass   :  Admin@123456"
echo ""
echo -e "  Run ${YELLOW}./kill.sh${RESET} to stop all services."
echo ""
