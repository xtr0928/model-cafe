#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ZCode 切模型后真实一轮（主会话；用户 2026-12-11 拍板绑 GLM-5.3-Flash）。

在 tests/probes/m9_zcode_round.py 的基础上加一步：会话建好后发
`v4/command` 的 `switchModelConfig` 把模型切到目标，再跑同一轮只读探针，
确认「切得过去」且「切完真的按新模型跑」。

命令形状来源（Antumi 驱动 zcode-app-server.ts，不是我编的）：
  params = {commandId, clientId, sessionId, type, payload, issuedAt, baseRevision}
  type    = "switchModelConfig"
  payload = {provider, model, thought}
三个要点（Antumi 源码注释里写明）：
  1. createSession **不能**带模型：ZCode 4.1 会因为还没给思考强度而整份配置（含模式）丢掉；
  2. thought（思考强度）**必须**是该模型提供的档位之一，缺了 ZCode 4.1 每一轮都会失败；
  3. baseRevision 必须是会话当前 revision；同一个 revision 上发第二条会被判 stale。

不改 platform/ 下任何文件。证据落 tests/probes/logs/m9/zcode-model-round.json。
运行：python3 tests/probes/m9_zcode_model_round.py [模型 id]
退出码：0 跑完（不论成败）；1 脚本自身抛错。
"""

import importlib.util
import json
import os
import sys
import tempfile
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "platform"))

_spec = importlib.util.spec_from_file_location("m9_zcode_round", HERE / "m9_zcode_round.py")
mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(mod)

ZCodeProbe = mod.ZCodeProbe
CLIENT_ID = mod.CLIENT_ID
PROMPT = mod.PROMPT
SUBMIT_SERVER = mod.SUBMIT_SERVER
SUBMIT_TOOL_NAME = mod.SUBMIT_TOOL_NAME
ARTIFACT_NAME = mod.ARTIFACT_NAME
PROBE_INPUT_TEXT = mod.PROBE_INPUT_TEXT
_stage_spec = mod._stage_spec
artifact_info = mod.artifact_info

OUT_DIR = Path(ROOT) / "tests" / "probes" / "logs" / "m9"
DEFAULT_TARGET = "GLM-5.3-Flash"


class ModelProbe(ZCodeProbe):
    """在基类上多盯两样：会话 revision 与当前 config。"""

    def __init__(self, cwd, env):
        super().__init__(cwd, env)
        self.revision = None
        self.config = None

    def _handle_notification(self, frame):
        super()._handle_notification(frame)
        if frame.get("method") != "v4/conversation/frame":
            return
        params = frame.get("params") or {}
        if params.get("kind") == "fragment":
            return
        payload = (params.get("frame") or {}).get("payload") or {}
        snapshot = payload.get("snapshot")
        if isinstance(snapshot, dict):
            self._absorb(snapshot)
        for op in payload.get("deltas") or []:
            if isinstance(op, dict) and isinstance(op.get("patch"), dict):
                self._absorb(op["patch"])

    def _absorb(self, node):
        if isinstance(node.get("revision"), int):
            self.revision = node["revision"]
        if isinstance(node.get("config"), dict):
            self.config = node["config"]


def pick_model(settings, wanted):
    """从 resume 的 settings 里挑目标模型，返回 (provider, modelId, thought, levels, default)。"""
    model_block = (settings or {}).get("model") or {}
    available = model_block.get("available") or []
    for item in available:
        if not isinstance(item, dict):
            continue
        ref = item.get("ref") or {}
        if str(ref.get("modelId")) != wanted:
            continue
        reasoning = item.get("reasoning") or {}
        levels = [lv.get("value") for lv in (reasoning.get("levels") or []) if isinstance(lv, dict)]
        levels = [lv for lv in levels if isinstance(lv, str)]
        default = reasoning.get("defaultLevel")
        thought = os.environ.get("ZCODE_THOUGHT") or (default if default in levels else (levels[0] if levels else None))
        return {
            "provider": ref.get("providerId"),
            "model": ref.get("modelId"),
            "thought": thought,
            "levels": levels,
            "default_level": default,
            "context_window": item.get("contextWindow"),
        }
    return None


def main():
    wanted = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_TARGET

    scratch = Path(tempfile.mkdtemp(prefix="m9-zcode-model-"))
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

    probe = ModelProbe(workspace, dict(os.environ))
    report = {
        "harness": "zcode",
        "wanted_model": wanted,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "scratch": str(scratch),
    }

    try:
        created = probe.request("create", "v4/command", {
            "commandId": str(uuid.uuid4()),
            "clientId": CLIENT_ID,
            "sessionId": None,
            "type": "createSession",
            "payload": {
                "workspaceId": str(workspace),
                "config": {"mode": "yolo", "planEnabled": False},
                "mcpServers": [mcp_server],
            },
            "issuedAt": int(time.time() * 1000),
        }, timeout=60.0)
        result = (created or {}).get("result") or {}
        inner = result.get("result") if isinstance(result, dict) else None
        session_id = inner.get("sessionId") if isinstance(inner, dict) else None
        report["create"] = {"status": result.get("status"), "session_id": session_id, "error": (created or {}).get("error")}
        if not session_id:
            report["error"] = "createSession 没拿到 sessionId"
            return finish(probe, report, out_area, log_dir)

        resume = probe.request("resume", "session/resume", {
            "sessionId": session_id,
            "workspace": {"workspaceKey": str(workspace), "workspacePath": str(workspace)},
            "mcpServers": [],
        }, timeout=40.0)
        settings = ((resume or {}).get("result") or {}).get("settings") or {}
        model_block = settings.get("model") or {}
        report["available_models"] = [
            {
                "provider": (item.get("ref") or {}).get("providerId"),
                "model": (item.get("ref") or {}).get("modelId"),
                "context_window": item.get("contextWindow"),
                "levels": [lv.get("value") for lv in ((item.get("reasoning") or {}).get("levels") or []) if isinstance(lv, dict)],
                "default_level": (item.get("reasoning") or {}).get("defaultLevel"),
            }
            for item in (model_block.get("available") or []) if isinstance(item, dict)
        ]
        report["resume_current"] = model_block.get("current")

        target = pick_model(settings, wanted)
        report["target"] = target
        if not target or not target.get("provider") or not target.get("thought"):
            report["error"] = "清单里没有 %s，或它没给思考强度档位" % wanted
            return finish(probe, report, out_area, log_dir)

        sub = probe.request("subscribe", "v4/conversation/subscribe", {
            "topic": "conversation/%s" % session_id,
            "connectionId": CLIENT_ID,
            "clientMode": "desktop-continuous",
            "workspace": {"workspaceKey": str(workspace), "workspacePath": str(workspace)},
        }, timeout=20.0)
        ack = ((sub or {}).get("result") or {}).get("ack") or {}
        log_epoch = ack.get("logEpoch")

        deadline = time.time() + 25.0
        while time.time() < deadline and probe.revision is None:
            time.sleep(0.5)
        report["before_switch"] = {"revision": probe.revision, "config": probe.config}

        params = {
            "commandId": str(uuid.uuid4()),
            "clientId": CLIENT_ID,
            "sessionId": session_id,
            "type": "switchModelConfig",
            "payload": {
                "provider": target["provider"],
                "model": target["model"],
                "thought": target["thought"],
            },
            "issuedAt": int(time.time() * 1000),
            "baseRevision": probe.revision if probe.revision is not None else 0,
        }
        if log_epoch:
            params["baseLogEpoch"] = log_epoch
        switched = probe.request("switch-model", "v4/command", params, timeout=40.0)
        ack_result = (switched or {}).get("result") or {}
        report["switch"] = {
            "sent": params,
            "status": ack_result.get("status") if isinstance(ack_result, dict) else None,
            "reason_code": ack_result.get("reasonCode") if isinstance(ack_result, dict) else None,
            "message": ack_result.get("message") if isinstance(ack_result, dict) else None,
            "error": (switched or {}).get("error"),
        }

        applied_deadline = time.time() + 40.0
        while time.time() < applied_deadline:
            config = probe.config or {}
            if str(config.get("model")) == str(target["model"]):
                break
            time.sleep(0.5)
        report["after_switch"] = {"revision": probe.revision, "config": probe.config}
        report["switch_applied"] = str((probe.config or {}).get("model")) == str(target["model"])

        sent = probe.request("send", "v4/command", {
            "commandId": str(uuid.uuid4()),
            "clientId": CLIENT_ID,
            "sessionId": session_id,
            "type": "sendText",
            "payload": {"text": PROMPT % (input_path, SUBMIT_TOOL_NAME)},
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
        report["model_selections"] = probe.model_selections[:5]
        report["final_config"] = probe.config
        report["tool_rows"] = probe.tool_rows
        report["fragments"] = probe.fragments
        report["frame_count"] = len(probe.frames)
        report["reverse_requests"] = probe.reverse[:20]
    except Exception as exc:  # noqa: BLE001
        report["error"] = "%s: %s" % (type(exc).__name__, exc)

    return finish(probe, report, out_area, log_dir)


def finish(probe, report, out_area, log_dir):
    report["artifact"] = artifact_info(out_area / ARTIFACT_NAME)
    mcp_log = Path(log_dir) / "mcp-server.log"
    if mcp_log.exists():
        text = mcp_log.read_text(encoding="utf-8", errors="replace")
        report["mcp_log"] = {
            "path": str(mcp_log),
            "tools_call_count": text.count('"method": "tools/call"') + text.count('"method":"tools/call"'),
            "tools_list_count": text.count('"method": "tools/list"') + text.count('"method":"tools/list"'),
        }
    else:
        report["mcp_log"] = {"path": str(mcp_log), "exists": False}
    report["stderr_tail"] = probe.stderr_tail[-800:]
    probe.close()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "zcode-model-round.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("目标模型：%s" % report.get("wanted_model"))
    print("可用模型：%s" % json.dumps(report.get("available_models"), ensure_ascii=False)[:600])
    print("切换前：%s" % json.dumps(report.get("before_switch"), ensure_ascii=False)[:300])
    print("切换命令：status=%s reason=%s message=%s" % (
        (report.get("switch") or {}).get("status"),
        (report.get("switch") or {}).get("reason_code"),
        (report.get("switch") or {}).get("message"),
    ))
    print("切换后：%s" % json.dumps(report.get("after_switch"), ensure_ascii=False)[:300])
    print("切换是否生效：%s" % report.get("switch_applied"))
    print("turn 状态：%r" % (report.get("turn_states"),))
    print("帧里的模型选择：%s" % json.dumps(report.get("model_selections"), ensure_ascii=False)[:300])
    print("产物：%s" % json.dumps(report.get("artifact"), ensure_ascii=False))
    mcp = report.get("mcp_log") or {}
    print("MCP 日志：tools/list=%s tools/call=%s" % (mcp.get("tools_list_count"), mcp.get("tools_call_count")))
    if report.get("error"):
        print("错误：%s" % report["error"])
    print("证据：%s" % out_path)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("探针脚本自身抛错：%s: %s" % (type(exc).__name__, exc))
        sys.exit(1)
