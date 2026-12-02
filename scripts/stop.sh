#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [ -f state/supervisor.pid ]; then
  kill "$(cat state/supervisor.pid)" 2>/dev/null || true
fi
if [ -f state/bot.pid ]; then
  kill "$(cat state/bot.pid)" 2>/dev/null || true
fi
rm -f state/supervisor.pid
echo stopped
