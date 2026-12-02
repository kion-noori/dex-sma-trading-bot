#!/usr/bin/env bash
# Start the always-on paper bot (safe to run again: it will not start a second copy).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p state logs
if [ -f state/supervisor.pid ] && kill -0 "$(cat state/supervisor.pid)" 2>/dev/null; then
  echo "already running (supervisor pid $(cat state/supervisor.pid))"
  exit 0
fi
# Optional: export TELEGRAM_BOT_TOKEN in the environment. Never commit it.
if [ -f .env ]; then
  set -a
  # shellcheck disable=SC1091
  . ./.env
  set +a
fi
setsid nohup ./scripts/supervisor.sh > /dev/null 2>&1 < /dev/null &
sleep 2
echo "started (supervisor pid $(cat state/supervisor.pid))"
