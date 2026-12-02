#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f state/supervisor.pid ] && kill -0 "$(cat state/supervisor.pid)" 2>/dev/null; then
  echo "RUNNING: supervisor $(cat state/supervisor.pid), bot $(cat state/bot.pid 2>/dev/null || echo '?')"
else
  echo "NOT RUNNING (run ./scripts/start.sh)"
fi
if [ -f state/status.json ]; then
  echo "status.json last written $(( $(date +%s) - $(stat -c %Y state/status.json) ))s ago"
fi
echo
if [ -f state/status.txt ]; then
  cat state/status.txt
fi
echo
echo "--- last alerts ---"
tail -n 10 logs/alerts.log 2>/dev/null || true
echo "--- last trades ---"
tail -n 5 logs/trades.csv 2>/dev/null || true
