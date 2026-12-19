#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 双击启动器共用逻辑（.command 与 Model Cafe.app 共用同一段实现）。

行为：
- 61903 已有本服务在监听 → 直接用浏览器打开已有地址，不重复启动；
- 否则启动 workbench.py（127.0.0.1:61903），健康检查通过后打开浏览器；
- 服务退出时打印明确提示，等待用户按键再关闭终端窗口。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

HOST = "127.0.0.1"
PORT = 61903
SERVICE = "model-cafe-workbench"
PRODUCT = "Model Cafe · Workbench"


def _url(port: int = PORT) -> str:
    return "http://%s:%d/" % (HOST, port)


def _health_ok(port: int = PORT) -> bool:
    """本服务是否已在监听（/api/health 返回预期 service）。"""
    try:
        with urllib.request.urlopen("http://%s:%d/api/health" % (HOST, port), timeout=1.0) as resp:
            data = json.loads(resp.read().decode("utf-8", "replace"))
    except Exception:  # noqa: BLE001
        return False
    return bool(isinstance(data, dict) and data.get("ok") and data.get("service") == SERVICE)


def _port_taken(port: int = PORT) -> bool:
    """端口是否被任意进程占用（TCP 可连接）。"""
    import socket
    try:
        with socket.create_connection((HOST, port), timeout=0.5):
            return True
    except OSError:
        return False


def _open_browser(url: str) -> None:
    try:
        if sys.platform == "darwin":
            subprocess.Popen(["open", url], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        else:
            import webbrowser
            webbrowser.open(url)
    except Exception:  # noqa: BLE001
        pass


def _pause(message: str) -> None:
    print(message, flush=True)
    if sys.stdin.isatty():
        try:
            input("按回车键关闭此窗口…")
        except (EOFError, KeyboardInterrupt):
            pass


def _alert(message: str) -> None:
    """弹窗提示（macOS）；失败时忽略，调用方仍会打印。"""
    if sys.platform != "darwin":
        return
    try:
        subprocess.run(
            ["osascript", "-e", "on run argv",
             "-e", "display alert \"Model Cafe\" message (item 1 of argv) as informational",
             "-e", "end run", message],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60, check=False,
        )
    except Exception:  # noqa: BLE001
        pass


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    root = Path(__file__).resolve().parents[2]
    if "--root" in args:
        idx = args.index("--root")
        if idx + 1 < len(args):
            root = Path(args[idx + 1]).expanduser().resolve()
    if sys.version_info < (3, 11):
        _pause("%s 需要 Python 3.11+，当前版本：%s" % (PRODUCT, sys.version.split()[0]))
        return 2
    if not (root / "workbench.py").is_file():
        _pause("找不到 %s，请确认 Model Cafe 目录完整。" % (root / "workbench.py"))
        return 1

    url = _url()
    if _health_ok():
        print("%s 已在运行：%s" % (PRODUCT, url), flush=True)
        _open_browser(url)
        return 0
    if _port_taken():
        message = "端口 %d 被其他程序占用（不是 %s），无法启动。" % (PORT, PRODUCT)
        print(message, flush=True)
        _alert(message)
        _pause("退出。")
        return 1

    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    print("正在启动 %s（%s）…" % (PRODUCT, url), flush=True)
    try:
        proc = subprocess.Popen(
            [sys.executable, str(root / "workbench.py"), "--host", HOST, "--port", str(PORT)],
            cwd=str(root), env=env,
        )
    except OSError as exc:
        message = "启动服务失败：%s" % exc
        print(message, flush=True)
        _alert(message)
        _pause("退出。")
        return 1

    deadline = time.time() + 20.0
    ready = False
    while time.time() < deadline:
        if _health_ok():
            ready = True
            break
        code = proc.poll()
        if code is not None:
            message = "服务启动失败（退出码 %s）。" % code
            print(message, flush=True)
            _alert(message)
            _pause("退出。")
            return 1
        time.sleep(0.2)
    if not ready:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            proc.kill()
        message = "服务启动超时（%s 无响应），已停止。" % url
        print(message, flush=True)
        _alert(message)
        _pause("退出。")
        return 1

    print("服务已就绪，正在打开浏览器：%s" % url, flush=True)
    _open_browser(url)
    try:
        code = proc.wait()
    except KeyboardInterrupt:
        print("\n正在停止 %s…" % PRODUCT, flush=True)
        proc.terminate()
        try:
            code = proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            proc.kill()
            code = proc.poll()
    _pause("%s 已退出（退出码 %s）。" % (PRODUCT, code))
    return 0


if __name__ == "__main__":
    sys.exit(main())
