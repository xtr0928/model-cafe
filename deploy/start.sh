#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
HOST=${MODEL_CAFE_HOST:-127.0.0.1}
PORT=${MODEL_CAFE_PORT:-61900}
mkdir -p "$ROOT/data"
PIDFILE="$ROOT/data/server.pid"
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "Model Cafe 已在运行，PID=$(cat "$PIDFILE")"
  exit 0
fi
cd "$ROOT"
nohup python3 -u server.py --host "$HOST" --port "$PORT" >> "$ROOT/data/server.log" 2>&1 &
echo $! > "$PIDFILE"
sleep 0.8
if kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "Model Cafe 已启动：http://$HOST:$PORT"
  echo "PID=$(cat "$PIDFILE") · 日志 data/server.log"
else
  echo "启动失败，请查看 data/server.log" >&2
  exit 1
fi
