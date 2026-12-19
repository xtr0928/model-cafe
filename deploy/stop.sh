#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
PIDFILE="$ROOT/data/server.pid"
if [ ! -f "$PIDFILE" ]; then
  echo "没有找到 PID 文件，服务可能未启动"
  exit 0
fi
PID=$(cat "$PIDFILE")
if kill -0 "$PID" 2>/dev/null; then
  kill "$PID"
  echo "已停止 Model Cafe（PID=$PID）"
else
  echo "进程不存在（PID=$PID）"
fi
rm -f "$PIDFILE"
