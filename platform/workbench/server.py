#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Workbench 本地 HTTP 服务（零依赖）。

- 只监听 127.0.0.1；默认端口 61903（61900 是 Model Cafe 旧聊天页，
  61901 是控制面薄壳，互不冲突）。
- 静态页面来自 platform/web/workbench/；数据接口全部走 WorkbenchApp。
- SSE 端点 /api/events/stream 只读事件表，支持 after / Last-Event-ID 断点续传。
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import threading
import time
import traceback
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

if sys.version_info < (3, 11):
    sys.stderr.write(
        "Model Cafe · Workbench 需要 Python 3.11+（推荐 3.13）。当前版本：%s\n"
        % sys.version.split()[0]
    )
    raise SystemExit(2)

_HERE = Path(__file__).resolve().parent
_PLATFORM_DIR = _HERE.parent
if str(_PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(_PLATFORM_DIR))

from workbench.app import DEFAULT_HOST, DEFAULT_PORT, PRODUCT_NAME, WorkbenchApp  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402

__all__ = ["WorkbenchServer", "make_handler", "run_server", "main"]

MAX_JSON_BODY = 4 * 1024 * 1024
MAX_UPLOAD_BODY = 32 * 1024 * 1024

_MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".md": "text/markdown; charset=utf-8",
}


class _ThreadingHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def _json_bytes(payload) -> bytes:
    return json.dumps(payload, ensure_ascii=False, default=str).encode("utf-8")


def _error_payload(exc: PlatformError) -> tuple[int, dict]:
    category = exc.category
    if "不存在" in exc.message or "not found" in exc.message.lower():
        status = 404
    elif category == ErrorCategory.PRECONDITION_FAILED:
        status = 400
    elif category == ErrorCategory.IO_ERROR:
        status = 400
    elif category == ErrorCategory.AUTH_FAILED:
        status = 403
    elif category == ErrorCategory.TIMEOUT:
        status = 504
    else:
        status = 500
    return status, {"ok": False, "error": exc.to_dict()}


def make_handler(app: WorkbenchApp):
    """给 WorkbenchApp 造一个 HTTP 处理器类。"""

    class Handler(BaseHTTPRequestHandler):
        server_version = "ModelCafeWorkbench/1.0"
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):  # noqa: A003
            return

        # ---------------- 响应工具 ----------------
        def _send_bytes(self, status: int, body: bytes, content_type: str,
                        extra_headers: dict | None = None) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; "
                "style-src 'self' 'unsafe-inline'; img-src 'self' data:; "
                "connect-src 'self'; frame-ancestors 'none'; "
                "base-uri 'none'; form-action 'none'",
            )
            for key, value in (extra_headers or {}).items():
                self.send_header(key, value)
            self.end_headers()
            try:
                self.wfile.write(body)
            except OSError:
                pass

        def _send_json(self, status: int, payload) -> None:
            self._send_bytes(status, _json_bytes(payload), "application/json; charset=utf-8")

        def _send_file(self, path: Path, download_name: str | None = None) -> None:
            if not path.is_file():
                self._send_json(404, {"ok": False, "error": {"message": "文件不存在"}})
                return
            data = path.read_bytes()
            ctype = _MIME.get(path.suffix.lower()) or mimetypes.guess_type(str(path))[0] or "application/octet-stream"
            extra = {}
            if download_name:
                extra["Content-Disposition"] = 'attachment; filename="%s"' % download_name.replace('"', "")
            self._send_bytes(200, data, ctype, extra)

        def _host_allowed(self) -> bool:
            """防 DNS rebinding：Host 必须是本机回环地址加本服务端口。"""
            host = (self.headers.get("Host") or "").strip().lower()
            if not host:
                return True  # 非浏览器/HTTP 1.0 客户端可能不带 Host
            port = int(getattr(self.server, "server_port", 0) or 0)
            allowed = set()
            for loopback in ("127.0.0.1", "localhost", "[::1]"):
                allowed.add(loopback)
                allowed.add("%s:%d" % (loopback, port))
            return host in allowed

        @staticmethod
        def _int_query(query: dict, name: str, default: int) -> int:
            raw = query.get(name)
            if raw is None or raw == "":
                return default
            try:
                return int(raw)
            except (TypeError, ValueError) as exc:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "查询参数 %s 必须是整数" % name,
                    details={name: raw},
                ) from exc

        def _read_json(self, *, max_bytes: int = MAX_JSON_BODY):
            try:
                length = int(self.headers.get("Content-Length") or 0)
            except (TypeError, ValueError):
                return None, (400, {"ok": False, "error": {"message": "Content-Length 不合法"}})
            if length < 0:
                return None, (400, {"ok": False, "error": {"message": "Content-Length 不合法"}})
            if length > max_bytes:
                self.close_connection = True
                return None, (413, {"ok": False, "error": {
                    "message": "请求体超过 %d 字节上限" % max_bytes}})
            raw = self.rfile.read(length) if length else b""
            if not raw:
                return {}, None
            try:
                body = json.loads(raw.decode("utf-8"))
            except (UnicodeDecodeError, ValueError):
                return None, (400, {"ok": False, "error": {"message": "请求体不是合法 JSON"}})
            if not isinstance(body, dict):
                return None, (400, {"ok": False, "error": {"message": "请求体必须是对象"}})
            return body, None

        def _query(self) -> dict:
            parsed = urllib.parse.urlparse(self.path)
            return {k: v[-1] for k, v in urllib.parse.parse_qs(parsed.query, keep_blank_values=True).items()}

        # ---------------- GET ----------------
        def do_GET(self):  # noqa: N802
            try:
                if not self._host_allowed():
                    self._send_json(403, {"ok": False, "error": {
                        "category": "auth_failed",
                        "message": "Host 头不是本机回环地址，已拒绝",
                    }})
                    return
                self._do_get()
            except PlatformError as exc:
                status, payload = _error_payload(exc)
                self._send_json(status, payload)
            except (BrokenPipeError, ConnectionResetError):
                pass
            except Exception as exc:  # noqa: BLE001
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": {
                    "category": "internal", "message": str(exc)}})

        def _do_get(self):
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            query = self._query()

            if path == "/api/events/stream":
                self._stream_events(query)
                return

            if path == "/api/health":
                self._send_json(200, {
                    "ok": True,
                    "service": "model-cafe-workbench",
                    "time": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "workspace": str(app.workspace),
                    "data_dir": str(app.data_dir),
                })
                return

            if path in ("/", "/index.html"):
                self._send_file(app.web_dir / "index.html")
                return
            if path.startswith("/static/"):
                rel = path[len("/static/"):]
                try:
                    safe = _safe_static(rel)
                except ValueError:
                    self._send_json(404, {"ok": False, "error": {"message": "静态文件不存在"}})
                    return
                self._send_file(app.web_dir / safe)
                return

            if path == "/api/bootstrap":
                self._send_json(200, app.get_bootstrap())
                return

            if path == "/api/workflows":
                self._send_json(200, {"ok": True, "workflows": app.list_workflows()})
                return
            if path.startswith("/api/workflows/"):
                rest = path[len("/api/workflows/"):].strip("/")
                parts = rest.split("/")
                wf_id = urllib.parse.unquote(parts[0])
                if len(parts) == 1:
                    self._send_json(200, app.read_workflow(wf_id))
                    return
                if len(parts) == 2 and parts[1] == "preflight":
                    binding_id = query.get("binding_id")
                    allow = str(query.get("allow_unverified") or "").lower() in ("1", "true", "yes")
                    self._send_json(200, app.workflow_preflight(wf_id, binding_id, allow))
                    return
                if len(parts) == 2 and parts[1] == "binding":
                    self._send_json(200, app.workflow_binding_config(
                        wf_id,
                        query.get("binding_id") or None,
                        query.get("fallback_binding_id") or None,
                    ))
                    return
                self._send_json(404, {"ok": False, "error": {"message": "未知工作流端点"}})
                return

            if path == "/api/projects":
                self._send_json(200, {"ok": True, "projects": app.list_projects()})
                return
            if path.startswith("/api/projects/"):
                rest = path[len("/api/projects/"):].strip("/")
                parts = [urllib.parse.unquote(p) for p in rest.split("/") if p]
                if len(parts) == 2 and parts[1] == "verify":
                    self._send_json(200, app.verify_project(parts[0]))
                    return
                self._send_json(404, {"ok": False, "error": {"message": "未知项目端点"}})
                return

            if path == "/api/bindings":
                self._send_json(200, {"ok": True, "bindings": app.list_bindings()})
                return
            if path.startswith("/api/bindings/"):
                binding_id = urllib.parse.unquote(path[len("/api/bindings/"):].strip("/"))
                self._send_json(200, app.read_binding(binding_id))
                return

            if path == "/api/runs":
                self._send_json(200, {"ok": True, "runs": app.list_runs(limit=self._int_query(query, "limit", 100))})
                return
            if path.startswith("/api/runs/"):
                rest = path[len("/api/runs/"):].strip("/")
                parts = [urllib.parse.unquote(p) for p in rest.split("/")]
                run_id = parts[0]
                if len(parts) == 1:
                    self._send_json(200, app.get_run(run_id))
                    return
                if len(parts) == 2 and parts[1] == "events":
                    types = [t for t in (query.get("types") or "").split(",") if t]
                    self._send_json(200, app.read_events(
                        after=self._int_query(query, "after", 0), run_id=run_id,
                        types=types or None, limit=self._int_query(query, "limit", 500)))
                    return
                self._send_json(404, {"ok": False, "error": {"message": "未知运行端点"}})
                return

            if path == "/api/events":
                types = [t for t in (query.get("types") or "").split(",") if t]
                self._send_json(200, app.read_events(
                    after=self._int_query(query, "after", 0),
                    run_id=query.get("run_id") or None,
                    types=types or None,
                    limit=self._int_query(query, "limit", 500)))
                return
            if path == "/api/events/stats":
                self._send_json(200, app.event_stats())
                return
            if path == "/api/events/verify":
                self._send_json(200, app.verify_events())
                return

            if path == "/api/agents":
                self._send_json(200, {"ok": True, "agents": app.list_agents()})
                return
            if path.startswith("/api/agents/"):
                agent_id = urllib.parse.unquote(path[len("/api/agents/"):].strip("/"))
                self._send_json(200, app.get_agent(agent_id))
                return

            if path.startswith("/api/stages/"):
                stage_id = urllib.parse.unquote(path[len("/api/stages/"):].strip("/"))
                self._send_json(200, app.get_stage(stage_id))
                return

            if path.startswith("/api/artifacts/") and path.endswith("/content"):
                artifact_id = urllib.parse.unquote(path[len("/api/artifacts/"):-len("/content")].strip("/"))
                self._send_json(200, app.get_artifact_content(artifact_id, {
                    "start": self._int_query(query, "start", 0),
                    "length": self._int_query(query, "length", 16384),
                }))
                return

            if path == "/api/approvals":
                self._send_json(200, app.list_approvals())
                return
            if path == "/api/commands":
                self._send_json(200, app.list_commands(limit=self._int_query(query, "limit", 100)))
                return
            if path.startswith("/api/commands/"):
                command_id = urllib.parse.unquote(path[len("/api/commands/"):].strip("/"))
                self._send_json(200, app.get_command(command_id))
                return

            if path == "/api/catalog":
                self._send_json(200, app.get_catalog())
                return
            if path == "/api/harnesses/detect":
                self._send_json(200, app.detect_harnesses())
                return
            if path == "/api/harnesses":
                self._send_json(200, app.discover_local_harnesses({"fetch_models": False}))
                return
            if path == "/api/providers":
                self._send_json(200, {
                    "ok": True,
                    "providers": app.list_providers(),
                    "harness_profiles": app.list_harness_profiles(),
                    "catalog": app.get_catalog(),
                })
                return
            if path == "/api/providers/usage":
                self._send_json(200, app.provider_usage())
                return

            if path == "/api/exports":
                self._send_json(200, {"ok": True, "exports": app.list_exports()})
                return
            if path.startswith("/api/exports/") and path.endswith("/download"):
                name = urllib.parse.unquote(path[len("/api/exports/"):-len("/download")].strip("/"))
                zip_path = app.export_zip_path(name)
                self._send_file(zip_path, download_name=zip_path.name)
                return

            if path == "/api/imports":
                self._send_json(200, {"ok": True, "imports": app.list_imports()})
                return

            self._send_json(404, {"ok": False, "error": {"message": "没有这个端点：%s" % path}})

        # ---------------- SSE ----------------
        def _stream_events(self, query: dict) -> None:
            # 浏览器自动重连会带 Last-Event-ID（真正的续传位置），必须优先于 URL 里的
            # after（首次连接时写死、可能是 0），否则每次重连都会从头重放整本账本。
            raw_after = self.headers.get("Last-Event-ID") or query.get("after") or 0
            try:
                after = int(raw_after)
            except (TypeError, ValueError) as exc:
                raise PlatformError(
                    ErrorCategory.PRECONDITION_FAILED,
                    "查询参数 after 必须是整数",
                    details={"after": raw_after},
                ) from exc
            run_id = query.get("run_id") or None
            types = {t for t in (query.get("types") or "").split(",") if t}
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Connection", "close")
            self.send_header("X-Accel-Buffering", "no")
            self.end_headers()
            self.close_connection = True
            store = EventStore(app.data_dir)
            try:
                self.wfile.write(b"retry: 1000\n\n")
                self.wfile.flush()
                last_heartbeat = time.time()
                while not app.shutdown_event.is_set():
                    try:
                        if run_id:
                            rows = store.read_run(run_id, after_seq=after)
                        else:
                            rows = store.read(after_seq=after, limit=200)
                    except Exception:  # noqa: BLE001
                        rows = []
                    sent = False
                    high = after
                    for event in rows:
                        if event.seq > high:
                            high = event.seq
                        if types and event.type not in types:
                            continue
                        data = json.dumps(event.to_dict(), ensure_ascii=False, default=str)
                        self.wfile.write(
                            ("id: %d\ndata: %s\n\n" % (event.seq, data)).encode("utf-8")
                        )
                        sent = True
                    if high > after:
                        after = high
                    if sent:
                        self.wfile.flush()
                    now = time.time()
                    if now - last_heartbeat >= 10:
                        self.wfile.write(b": heartbeat\n\n")
                        self.wfile.flush()
                        last_heartbeat = now
                    time.sleep(0.25)
            except (BrokenPipeError, ConnectionResetError, OSError):
                pass
            finally:
                try:
                    store.close()
                except Exception:  # noqa: BLE001
                    pass

        # ---------------- POST / PUT / DELETE ----------------
        def do_POST(self):  # noqa: N802
            self._handle_write("POST")

        def do_PUT(self):  # noqa: N802
            self._handle_write("PUT")

        def do_DELETE(self):  # noqa: N802
            self._handle_write("DELETE")

        def _handle_write(self, method: str):
            try:
                self._do_write(method)
            except PlatformError as exc:
                status, payload = _error_payload(exc)
                self._send_json(status, payload)
            except (BrokenPipeError, ConnectionResetError):
                pass
            except Exception as exc:  # noqa: BLE001
                traceback.print_exc()
                self._send_json(500, {"ok": False, "error": {
                    "category": "internal", "message": str(exc)}})

        def _do_write(self, method: str):
            if not self._host_allowed():
                self._send_json(403, {"ok": False, "error": {
                    "category": "auth_failed",
                    "message": "Host 头不是本机回环地址，已拒绝",
                }})
                return
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path.rstrip("/") or "/"
            query = self._query()
            # 本地服务防跨站提交：浏览器带 Origin 时必须是本服务同源；
            # curl / 本机脚本没有 Origin，不受影响。
            origin = self.headers.get("Origin")
            if origin:
                allowed = (
                    "http://127.0.0.1:%d" % self.server.server_port,
                    "http://localhost:%d" % self.server.server_port,
                )
                if origin.rstrip("/") not in allowed:
                    self._send_json(403, {"ok": False, "error": {
                        "category": "auth_failed",
                        "message": "不接受跨站写请求（Origin 不同源）",
                    }})
                    return
            is_upload = path == "/api/imports/upload"
            body, failure = self._read_json(
                max_bytes=MAX_UPLOAD_BODY if is_upload else MAX_JSON_BODY
            )
            if failure is not None:
                self._send_json(failure[0], failure[1])
                return
            body = body or {}

            if method == "POST" and path == "/api/workflows":
                self._send_json(200, app.create_workflow(body))
                return
            if method == "PUT" and path.startswith("/api/workflows/"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):].strip("/"))
                self._send_json(200, app.save_workflow(wf_id, body))
                return
            if method == "DELETE" and path.startswith("/api/workflows/"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):].strip("/"))
                self._send_json(200, app.delete_workflow(wf_id))
                return
            if method == "POST" and path.startswith("/api/workflows/") and path.endswith("/duplicate"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):-len("/duplicate")].strip("/"))
                self._send_json(200, app.duplicate_workflow(wf_id, body))
                return
            if method == "POST" and path.startswith("/api/workflows/") and path.endswith("/validate"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):-len("/validate")].strip("/"))
                self._send_json(200, app.validate_workflow(wf_id, body))
                return
            if method == "POST" and path.startswith("/api/workflows/") and path.endswith("/export"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):-len("/export")].strip("/"))
                payload = dict(body)
                payload["workflow_id"] = wf_id
                self._send_json(200, app.export_workflow(payload))
                return
            if method == "POST" and path.startswith("/api/workflows/") and path.endswith("/preflight"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):-len("/preflight")].strip("/"))
                self._send_json(200, app.workflow_preflight(
                    wf_id, body.get("binding_id"), bool(body.get("allow_unverified", False))
                ))
                return
            if method == "POST" and path.startswith("/api/workflows/") and path.endswith("/binding"):
                wf_id = urllib.parse.unquote(path[len("/api/workflows/"):-len("/binding")].strip("/"))
                self._send_json(200, app.configure_workflow_binding(wf_id, body))
                return

            if method == "POST" and path == "/api/projects":
                self._send_json(200, app.create_project(body))
                return
            if method == "POST" and path.startswith("/api/projects/") and path.endswith("/rebaseline"):
                project_id = urllib.parse.unquote(
                    path[len("/api/projects/"):-len("/rebaseline")].strip("/")
                )
                self._send_json(200, app.rebaseline_project(project_id, body))
                return

            if method == "POST" and path == "/api/runs/validate":
                self._send_json(200, app.run_validate(body))
                return
            if method == "POST" and path == "/api/runs/start":
                self._send_json(200, app.start_run(body))
                return
            if method == "POST" and path.startswith("/api/runs/") and path.endswith("/cancel"):
                run_id = urllib.parse.unquote(path[len("/api/runs/"):-len("/cancel")].strip("/"))
                self._send_json(200, app.cancel_run(run_id, body))
                return
            if method == "POST" and path.startswith("/api/runs/") and path.endswith("/guidance"):
                run_id = urllib.parse.unquote(path[len("/api/runs/"):-len("/guidance")].strip("/"))
                self._send_json(200, app.send_guidance(run_id, body))
                return

            if method == "POST" and path.startswith("/api/approvals/") and path.endswith("/approve"):
                approval_id = urllib.parse.unquote(path[len("/api/approvals/"):-len("/approve")].strip("/"))
                self._send_json(200, app.approve(approval_id, body))
                return
            if method == "POST" and path.startswith("/api/approvals/") and path.endswith("/reject"):
                approval_id = urllib.parse.unquote(path[len("/api/approvals/"):-len("/reject")].strip("/"))
                self._send_json(200, app.reject(approval_id, body))
                return

            if method == "POST" and path.startswith("/api/commands/") and path.endswith("/execute"):
                command_id = urllib.parse.unquote(path[len("/api/commands/"):-len("/execute")].strip("/"))
                self._send_json(200, app.execute_command(command_id))
                return
            if method == "POST" and path.startswith("/api/commands/") and path.endswith("/cancel"):
                command_id = urllib.parse.unquote(path[len("/api/commands/"):-len("/cancel")].strip("/"))
                self._send_json(200, app.cancel_command(command_id, body))
                return

            if method == "POST" and path.startswith("/api/bindings/") and path.endswith("/validate"):
                binding_id = urllib.parse.unquote(path[len("/api/bindings/"):-len("/validate")].strip("/"))
                self._send_json(200, app.validate_binding(binding_id, body))
                return
            if method == "POST" and path.startswith("/api/bindings/") and path.endswith("/apply"):
                binding_id = urllib.parse.unquote(path[len("/api/bindings/"):-len("/apply")].strip("/"))
                self._send_json(200, app.apply_binding(binding_id, body))
                return

            if method == "POST" and path == "/api/harnesses/launch":
                self._send_json(200, app.launch_harness(body))
                return
            if method == "POST" and path == "/api/harnesses/discover":
                self._send_json(200, app.discover_local_harnesses(body))
                return
            if method == "POST" and path == "/api/providers/detect-models":
                self._send_json(200, app.detect_provider_models(body))
                return
            if method == "POST" and path == "/api/providers/switch":
                self._send_json(200, app.plan_provider_switch(body))
                return

            if method == "POST" and path == "/api/imports/upload":
                self._send_json(200, app.upload_import(body))
                return
            if method == "POST" and path == "/api/imports/inspect":
                self._send_json(200, app.import_inspect(body))
                return
            if method == "POST" and path == "/api/imports/install":
                self._send_json(200, app.import_install(body))
                return

            if method == "POST" and path == "/api/assistant/query":
                self._send_json(200, app.assistant_query(body))
                return
            if method == "POST" and path == "/api/assistant/ask":
                self._send_json(200, app.assistant_ask(body.get("question") or ""))
                return
            if method == "POST" and path == "/api/assistant/propose":
                self._send_json(200, app.assistant_propose(body))
                return

            self._send_json(404, {"ok": False, "error": {"message": "没有这个写端点：%s" % path}})

    Handler.app = app
    return Handler


def _safe_static(rel: str) -> str:
    raw = urllib.parse.unquote(rel or "")
    normalized = raw.replace("\\", "/")
    if normalized.startswith("/") or ".." in normalized.split("/"):
        raise ValueError("bad static path")
    return normalized


class WorkbenchServer:
    """只绑定本机回环地址的工作台 HTTP 服务。"""

    def __init__(self, app: WorkbenchApp, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT):
        if host != DEFAULT_HOST:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "Workbench 只允许绑定 %s（收到 %r）" % (DEFAULT_HOST, host),
                details={"host": host, "allowed": DEFAULT_HOST},
            )
        self.app = app
        self.host = host
        self.port = int(port)
        handler = make_handler(app)
        self._httpd = _ThreadingHTTPServer((host, self.port), handler)
        self.port = int(self._httpd.server_address[1])

    @property
    def server_address(self):
        return self._httpd.server_address

    @property
    def url(self) -> str:
        return "http://%s:%d/" % (self.host, self.port)

    def serve_forever(self) -> None:
        try:
            self._httpd.serve_forever(poll_interval=0.25)
        finally:
            self.app.shutdown_event.set()

    def shutdown(self) -> None:
        self.app.shutdown_event.set()
        try:
            self._httpd.shutdown()
        except Exception:  # noqa: BLE001
            pass

    def server_close(self) -> None:
        try:
            self._httpd.server_close()
        except Exception:  # noqa: BLE001
            pass

    def start_background(self) -> threading.Thread:
        thread = threading.Thread(target=self.serve_forever, name="cafe-workbench-http", daemon=True)
        thread.start()
        return thread


def run_server(*, workspace=None, data_dir=None, profiles_dir=None,
               host: str = DEFAULT_HOST, port: int = DEFAULT_PORT,
               open_browser: bool = False) -> int:
    app = WorkbenchApp(workspace=workspace, data_dir=data_dir, profiles_dir=profiles_dir)
    server = WorkbenchServer(app, host=host, port=port)
    print("%s 已启动：%s" % (PRODUCT_NAME, server.url), flush=True)
    print("workspace: %s" % app.workspace, flush=True)
    print("data_dir:  %s" % app.data_dir, flush=True)
    print("profiles:  %s" % app.profiles_dir, flush=True)
    print("按 Ctrl+C 停止。", flush=True)
    if open_browser:
        try:
            import webbrowser
            webbrowser.open(server.url)
        except Exception:  # noqa: BLE001
            pass
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n正在停止 Workbench…", flush=True)
    finally:
        server.shutdown()
        server.server_close()
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="workbench",
        description="%s：Agent 协作工作台（本地单端口、零依赖）" % PRODUCT_NAME,
    )
    parser.add_argument("--workspace", default=None, help="工作台工作区目录（默认 ./workbench_data）")
    parser.add_argument("--data-dir", default=None, help="平台数据目录（默认 <workspace>/data）")
    parser.add_argument("--profiles", default=None, help="能力档案目录（默认 <workspace>/profiles）")
    parser.add_argument("--host", default=DEFAULT_HOST, help="监听地址（只允许 127.0.0.1）")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help="监听端口（默认 61903）")
    parser.add_argument("--open", action="store_true", help="启动后自动打开浏览器")
    args = parser.parse_args(argv)
    return run_server(
        workspace=args.workspace, data_dir=args.data_dir,
        profiles_dir=args.profiles, host=args.host,
        port=args.port, open_browser=args.open,
    )


if __name__ == "__main__":
    sys.exit(main())
