#!/usr/bin/env bash
# Runs the coach on its own: one /coach-cycle per iteration until the freeze.
# Usage: coach/loop.sh [--once]
# Env: COACH_FREEZE (HH:MM, default 15:45), COACH_PAUSE (seconds, default 120)
set -euo pipefail
cd "$(dirname "$0")/.."

FREEZE="${COACH_FREEZE:-15:45}"
PAUSE="${COACH_PAUSE:-120}"
export COACH_FREEZE="$FREEZE"
mkdir -p coach/logs

# Load the HappyRobot API key (gitignored) for the npm MCP server.
if [[ -f .env ]]; then set -a; source .env; set +a; fi

run_cycle() {
  local log="coach/logs/$(date +%Y%m%d-%H%M%S).log"
  echo "[coach] cycle start $(date +%H:%M:%S) → $log"
  claude -p "/coach-cycle" \
    --allowedTools "mcp__happyrobot mcp__happyrobot-prisma mcp__happyrobot-docs Read Write Edit Glob Grep Bash(git:*) Bash(date:*) Bash(curl:*) Bash(python3:*)" \
    2>&1 | tee "$log" || echo "[coach] cycle failed (see $log)"
  # Refresh the scoreboard data after every cycle (needs HAPPYROBOT_API_KEY).
  python3 dashboard/collect.py >> "$log" 2>&1 || echo "[coach] dashboard collect failed (see $log)"
}

if [[ "${1:-}" == "--once" ]]; then run_cycle; exit 0; fi

while true; do
  run_cycle
  if [[ "$(date +%H:%M)" > "$FREEZE" ]]; then
    echo "[coach] past freeze $FREEZE, stopping"; break
  fi
  sleep "$PAUSE"
done
