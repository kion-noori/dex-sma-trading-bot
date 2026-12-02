#!/usr/bin/env bash
# Keeps the paper bot running: restarts it if it exits, and kills+restarts it
# if it stops updating state/status.json for 5 minutes (hang).
set -uo pipefail
cd "$(dirname "$0")/.."
mkdir -p state logs
echo $$ > state/supervisor.pid
while true; do
  echo "$(date '+%F %T %Z') supervisor: starting bot" >> logs/supervisor.log
  python3 -u run_bot.py >> logs/stdout.log 2>&1 &
  child=$!
  echo $child > state/bot.pid
  while kill -0 $child 2>/dev/null; do
    sleep 60
    if [ -f state/status.json ] && [ $(( $(date +%s) - $(stat -c %Y state/status.json) )) -gt 300 ]; then
      echo "$(date '+%F %T %Z') supervisor: no heartbeat for 5 min, restarting" >> logs/supervisor.log
      kill $child 2>/dev/null || true
      sleep 5
      kill -9 $child 2>/dev/null || true
    fi
  done
  echo "$(date '+%F %T %Z') supervisor: bot exited, restarting in 10s" >> logs/supervisor.log
  sleep 10
done
