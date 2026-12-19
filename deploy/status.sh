#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PIDFILE="$ROOT/data/server.pid"
HOST=${MODEL_CAFE_HOST:-127.0.0.1}
PORT=${MODEL_CAFE_PORT:-61900}
if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
  echo "进程运行中：PID=$(cat "$PIDFILE")"
else
  echo "进程未运行"
fi
if command -v curl >/dev/null 2>&1; then
  printf "健康检查："
  curl -s "http://$HOST:$PORT/api/health" || printf "无法连接"
  printf "\n"
fi
