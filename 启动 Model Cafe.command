#!/bin/bash
# 双击启动 Model Cafe：与 Model Cafe.app 共用同一段启动逻辑
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
exec "$HERE/Model Cafe.app/Contents/MacOS/Model Cafe" "$@"
