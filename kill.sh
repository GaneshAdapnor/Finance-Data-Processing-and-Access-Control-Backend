#!/usr/bin/env bash
# =============================================================================
# kill.sh — Stop Finance Data Processing and Access Control Backend
# Usage: ./kill.sh
# =============================================================================

PID_FILE="/tmp/finance_app.pid"

# ── Colours ───────────────────────────────────────────────────────────────────
RED="\033[0;31m"
YELLOW="\033[1;33m"
CYAN="\033[0;36m"
GREEN="\033[0;32m"
RESET="\033[0m"

echo ""
echo -e "${CYAN}╔══════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}║   Finance Data Processing — Shutting Down║${RESET}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${RESET}"
echo ""

# ── 1. FastAPI server ─────────────────────────────────────────────────────────
echo -e "${YELLOW}[1/2] API Server${RESET}"

if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        kill "$PID"
        rm -f "$PID_FILE"
        echo -e "      ${GREEN}Server stopped (PID $PID).${RESET}"
    else
        echo "      PID $PID not found — already stopped."
        rm -f "$PID_FILE"
    fi
else
    PIDS=$(pgrep -f "uvicorn app.main:app" 2>/dev/null || true)
    if [ -n "$PIDS" ]; then
        kill $PIDS
        echo -e "      ${GREEN}Server stopped.${RESET}"
    else
        echo "      No running server found."
    fi
fi

# ── 2. PostgreSQL (Docker) ────────────────────────────────────────────────────
echo ""
echo -e "${YELLOW}[2/2] Database${RESET}"

if docker ps --format '{{.Names}}' | grep -q "^finance_postgres$"; then
    docker stop finance_postgres > /dev/null
    docker rm   finance_postgres > /dev/null
    echo -e "      ${GREEN}PostgreSQL container stopped and removed.${RESET}"
else
    echo "      PostgreSQL container not running."
fi

# ── Done ──────────────────────────────────────────────────────────────────────
echo ""
echo -e "${CYAN}╔══════════════════════════════════════════╗${RESET}"
echo -e "${CYAN}║         All Services Stopped             ║${RESET}"
echo -e "${CYAN}╚══════════════════════════════════════════╝${RESET}"
echo ""
echo -e "  Run ${GREEN}./runall.sh${RESET} to start again."
echo ""
