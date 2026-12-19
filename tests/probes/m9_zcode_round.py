#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode 真实一轮（主会话安排；用户充值后重跑）。

目的：验证三件事——
  1. 充值后 ZCode 的额度够不够跑完一轮；
  2. ZCode 实际用的是哪个模型（从 session/resume 的 settings 与帧里读，不猜）；
  3. ZCode 会不会真的调用**平台当前**的提交服务器（submit_artifact），产物有没有落盘。

协议形状来源（不凭印象编）：
  - createSession / subscribe / sendText 的参数形状取自
    reference/repos/antumi/packages/core/src/agents/zcode/fixtures/zcode-session.jsonl（实测夹具）；
  - session/requestRuntimePreferences 必须应答（v6 第 3.5 节）。

不改 platform/ 下任何文件。证据落 tests/probes/logs/m9/zcode-round.json。
运行：python3 tests/probes/m9_zcode_round.py
退出码：0 跑完（不论成败）；1 脚本自身抛错。
"""

import hashlib
import json
import os
import queue
import subprocess
import sys
import tempfile
import threading
import time
import uuid
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from providers.probe import (  # noqa: E402
    ARTIFACT_NAME,
    PROBE_INPUT_TEXT,
    SUBMIT_SERVER,
    SUBMIT_TOOL_NAME,
    _stage_spec,
)

CLIENT_ID = "model-cafe"
OUT_DIR = Path(ROOT) / "tests" / "probes" / "logs" / "m9"

PROMPT = """只读探针任务，请严格照做：
1. 用只读方式读取文件 %s，把内容读出来。
2. 调用 %s 工具，把这个文件的正文原样作为参数 artifact（字符串）提交。
3. 用一句话说明这个文件里有几行，然后结束本轮。
不要修改任何文件，不要执行写操作，不要联网。"""

RUNTIME_PREFS = {
    "additionalDirectories": [],
    "nativeSearchEnhancementsEnabled": False,
    "toolSearchMode": "off",
    "memoryEnabled": False,
    "askUserQuestionAutoResolutionEnabled": False,
}


class ZCodeProbe:
    def __init__(self, cwd, env):
        self.proc = subprocess.Popen(
            ["zcode", "app-server", "--stdio"],
            cwd=str(cwd),
            env=env,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            bufsize=1,
        )
        self.pending = {}
        self.lock = threading.Lock()
        self.frames = []
        self.reverse = []
        self.turn_states = []
        self.phases = []
        self.fragments = 0
        self.tool_rows = 0
        self.model_selections = []
        self.stderr_tail = ""
        threading.Thread(target=self._read_stdout, daemon=True).start()
        threading.Thread(target=self._read_stderr, daemon=True).start()

    def send(self, obj):
        try:
            self.proc.stdin.write(json.dumps(obj, ensure_ascii=False) + "\n")
            self.proc.stdin.flush()
        except (BrokenPipeError, ValueError):
            pass

    def request(self, rid, method, params, timeout=40.0):
        box = queue.Queue()
        with self.lock:
            self.pending[str(rid)] = box
        self.send({"id": rid, "method": method, "params": params})
        try:
            return box.get(timeout=timeout)
        except queue.Empty:
            with self.lock:
                self.pending.pop(str(rid), None)
            return None

    def _read_stdout(self):
        for line in self.proc.stdout:
            line = line.strip()
            if not line:
                continue
            try:
                frame = json.loads(line)
            except ValueError:
                continue
            self.frames.append(frame)
            if not isinstance(frame, dict):
                continue
            if frame.get("id") is not None and frame.get("method"):
                self._handle_reverse(frame)
            elif frame.get("id") is not None:
                with self.lock:
                    box = self.pending.pop(str(frame["id"]), None)
                if box is not None:
                    box.put(frame)
            else:
                self._handle_notification(frame)

    def _read_stderr(self):
        for line in self.proc.stderr:
            self.stderr_tail = (self.stderr_tail + line)[-2000:]

    def _handle_reverse(self, frame):
        method = frame.get("method")
        self.reverse.append({
            "method": method,
            "params_keys": sorted((frame.get("params") or {}).keys()),
        })
        if method == "session/requestRuntimePreferences":
            self.send({"id": frame["id"], "result": dict(RUNTIME_PREFS)})
            return
        self.send({
            "id": frame["id"],
            "error": {"code": -32601, "message": "model-cafe 不接管这个方法: %s" % method},
        })

    def _handle_notification(self, frame):
        if frame.get("method") != "v4/conversation/frame":
            return
        params = frame.get("params") or {}
        if params.get("kind") == "fragment":
            self.fragments += 1
            return
        inner = params.get("frame") or {}
        payload = inner.get("payload") or {}
        deltas = payload.get("deltas") or []
        if not isinstance(deltas, list):
            return
        for op in deltas:
            if not isinstance(op, dict):
                continue
            row = op.get("row")
            if isinstance(row, dict):
                if row.get("kind") == "turnHeader":
                    self.turn_states.append(row.get("state"))
                if str(row.get("kind") or "").lower().startswith("tool"):
                    self.tool_rows += 1
                if isinstance(row.get("modelSelection"), dict):
                    self.model_selections.append(row["modelSelection"])
            patch = op.get("patch")
            if isinstance(patch, dict):
                control = patch.get("control")
                if isinstance(control, dict) and control.get("phase"):
                    self.phases.append(control["phase"])
                queue_patch = patch.get("queue")
                if isinstance(queue_patch, dict):
                    for item in queue_patch.get("items") or []:
                        if isinstance(item, dict) and isinstance(item.get("modelSelection"), dict):
                            self.model_selections.append(item["modelSelection"])

    def done(self):
        for state in self.turn_states:
            if isinstance(state, str) and state.startswith("completed"):
                return True
        return False

    def close(self):
        try:
            self.proc.kill()
        except Exception:
            pass


def artifact_info(path):
    path = Path(path)
    if not path.exists():
        return {"exists": False, "path": str(path)}
    blob = path.read_bytes()
    return {
        "exists": True,
        "path": str(path),
        "sha256": hashlib.sha256(blob).hexdigest(),
        "bytes": len(blob),
    }


def finish(probe, report, out_area, log_dir):
    report["artifact"] = artifact_info(out_area / ARTIFACT_NAME)
    mcp_log = Path(log_dir) / "mcp-server.log"
    if mcp_log.exists():
        text = mcp_log.read_text(encoding="utf-8", errors="replace")
        report["mcp_log"] = {
            "path": str(mcp_log),
            "tools_call_count": text.count('"method": "tools/call"') + text.count('"method":"tools/call"'),
            "tools_list_count": text.count('"method": "tools/list"') + text.count('"method":"tools/list"'),
            "tail": text[-1200:],
        }
    else:
        report["mcp_log"] = {"path": str(mcp_log), "exists": False}
    report["stderr_tail"] = probe.stderr_tail[-800:]
    probe.close()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "zcode-round.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("会话：%s（模式 %s）" % (report.get("session_id"), report.get("mode")))
    print("resume 里的模型：%s" % json.dumps(report.get("resume_model"), ensure_ascii=False)[:300])
    print("帧里看到的模型选择：%s" % json.dumps(report.get("model_selections"), ensure_ascii=False)[:300])
    print("turn 状态：%r" % (report.get("turn_states"),))
    print("阶段：%r" % (report.get("phases"),))
    print("分片帧：%s　工具行：%s　总帧数：%s" % (
        report.get("fragments"), report.get("tool_rows"), report.get("frame_count")))
    print("反向请求：%r" % (report.get("reverse_requests"),))
    print("产物：%s" % json.dumps(report.get("artifact"), ensure_ascii=False))
    mcp = report.get("mcp_log") or {}
    print("MCP 日志：tools/list=%s tools/call=%s" % (mcp.get("tools_list_count"), mcp.get("tools_call_count")))
    if report.get("error"):
        print("错误：%s" % report["error"])
    print("证据：%s" % out_path)
    return 0


def main():
    scratch = Path(tempfile.mkdtemp(prefix="m9-zcode-round-"))
    workspace = scratch / "workspace"
    out_area = scratch / "out"
    log_dir = scratch / "mcp-logs"
    for directory in (workspace, out_area, log_dir):
        directory.mkdir(parents=True, exist_ok=True)

    input_path = workspace / "probe-input.txt"
    input_path.write_text(PROBE_INPUT_TEXT, encoding="utf-8")
    spec_path = scratch / "stage-spec.json"
    spec_path.write_text(json.dumps(_stage_spec(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    mcp_server = {
        "name": "cafe-submit",
        "command": sys.executable,
        "args": [str(SUBMIT_SERVER)],
        "env": [
            {"name": "CAFE_MCP_STAGE_SPEC", "value": str(spec_path)},
            {"name": "CAFE_MCP_OUT_DIR", "value": str(out_area)},
            {"name": "CAFE_MCP_LOG_DIR", "value": str(log_dir)},
        ],
    }

    env = dict(os.environ)
    probe = ZCodeProbe(workspace, env)
    report = {
        "harness": "zcode",
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "scratch": str(scratch),
        "attempts": [],
    }

    session_id = None
    used_mode = None
    try:
        for mode in ("yolo", "build"):
            frame = probe.request("create-%s" % mode, "v4/command", {
                "commandId": str(uuid.uuid4()),
                "clientId": CLIENT_ID,
                "sessionId": None,
                "type": "createSession",
                "payload": {
                    "workspaceId": str(workspace),
                    "config": {"mode": mode, "planEnabled": False},
                    "mcpServers": [mcp_server],
                },
                "issuedAt": int(time.time() * 1000),
            }, timeout=60.0)
            result = (frame or {}).get("result") or {}
            inner = result.get("result") if isinstance(result, dict) else None
            sid = inner.get("sessionId") if isinstance(inner, dict) else None
            report["attempts"].append({
                "mode": mode,
                "status": result.get("status") if isinstance(result, dict) else None,
                "session_id": sid,
                "error": (frame or {}).get("error"),
            })
            if sid:
                session_id = sid
                used_mode = mode
                break

        if not session_id:
            report["error"] = "createSession 没拿到 sessionId"
            return finish(probe, report, out_area, log_dir)

        report["session_id"] = session_id
        report["mode"] = used_mode

        resume = probe.request("resume", "session/resume", {
            "sessionId": session_id,
            "workspace": {"workspaceKey": str(workspace), "workspacePath": str(workspace)},
            "mcpServers": [],
        }, timeout=40.0)
        settings = ((resume or {}).get("result") or {}).get("settings") or {}
        model_info = settings.get("model") if isinstance(settings, dict) else None
        if isinstance(model_info, dict):
            available = model_info.get("available")
            report["resume_model"] = {
                "current": model_info.get("current"),
                "available_count": len(available) if isinstance(available, list) else None,
                "available_sample": [
                    {k: item.get(k) for k in ("ref", "label", "providerLabel", "contextWindow")}
                    for item in (available or [])[:12] if isinstance(item, dict)
                ] if isinstance(available, list) else None,
            }
        else:
            report["resume_model"] = None

        probe.request("subscribe", "v4/conversation/subscribe", {
            "topic": "conversation/%s" % session_id,
            "connectionId": CLIENT_ID,
            "clientMode": "desktop-continuous",
            "workspace": {"workspaceKey": str(workspace), "workspacePath": str(workspace)},
        }, timeout=20.0)

        prompt = PROMPT % (input_path, SUBMIT_TOOL_NAME)
        sent = probe.request("send", "v4/command", {
            "commandId": str(uuid.uuid4()),
            "clientId": CLIENT_ID,
            "sessionId": session_id,
            "type": "sendText",
            "payload": {"text": prompt},
            "issuedAt": int(time.time() * 1000),
        }, timeout=40.0)
        report["send"] = {
            "status": ((sent or {}).get("result") or {}).get("status"),
            "error": (sent or {}).get("error"),
        }

        deadline = time.time() + 240.0
        while time.time() < deadline and not probe.done():
            time.sleep(1.0)

        report["turn_states"] = probe.turn_states[-12:]
        report["phases"] = probe.phases[-12:]
        report["fragments"] = probe.fragments
        report["tool_rows"] = probe.tool_rows
        report["model_selections"] = probe.model_selections[:5]
        report["reverse_requests"] = probe.reverse[:20]
        report["frame_count"] = len(probe.frames)
    except Exception as exc:  # noqa: BLE001
        report["error"] = "%s: %s" % (type(exc).__name__, exc)

    return finish(probe, report, out_area, log_dir)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("探针脚本自身抛错：%s: %s" % (type(exc).__name__, exc))
        sys.exit(1)
