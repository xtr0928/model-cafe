#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Qoder CN / MCode 真实一轮探针（M9 自验第 2、3 步）。

用平台真正的 AcpSession + dialect + 只读权限策略 + submit_server（MCP）跑一轮：
  initialize → session/new → 只读提示词 → 权限裁决 → submit_artifact 提交产物。

运行：python3 tests/probes/m9_acp_round.py qoder|mcode
证据：tests/probes/logs/m9/<harness>-round.json（不含密钥）。
退出码：0 跑完（不论成败）；1 脚本自身抛错。
"""
import hashlib
import json
import os
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "platform"))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects.qoder import QoderDialect  # noqa: E402
from host.dialects.mcode import MCodeDialect  # noqa: E402
from providers.probe import (  # noqa: E402
    ARTIFACT_NAME,
    PROBE_INPUT_TEXT,
    PROBE_PROMPT_TEMPLATE,
    SUBMIT_SERVER,
    SUBMIT_TOOL_NAME,
    _stage_spec,
)
from runner.readonly import readonly_policy  # noqa: E402

OUT_DIR = ROOT / "tests" / "probes" / "logs" / "m9"
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")

DIALECTS = {"qoder": QoderDialect, "mcode": MCodeDialect}


def scrub(value):
    if isinstance(value, str):
        return SECRET_RE.sub("***", value)
    if isinstance(value, dict):
        return {k: scrub(v) for k, v in value.items()}
    if isinstance(value, list):
        return [scrub(v) for v in value]
    return value


def artifact_info(path):
    path = Path(path)
    if not path.is_file():
        return {"exists": False, "path": str(path)}
    data = path.read_bytes()
    return {"exists": True, "path": str(path), "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest()}


def config_item(config_options, wanted_id):
    items = config_options if isinstance(config_options, list) else (
        list(config_options.values()) if isinstance(config_options, dict) else [])
    for item in items:
        if isinstance(item, dict) and (item.get("id") == wanted_id or item.get("category") == wanted_id):
            return item
    return None


def main():
    harness = sys.argv[1] if len(sys.argv) > 1 else "qoder"
    if harness not in DIALECTS:
        print("未知 harness: %r" % harness)
        return 1
    dialect_cls = DIALECTS[harness]
    dialect = dialect_cls()
    binary = dialect_cls.resolve_binary()
    report = {
        "harness": harness,
        "binary": binary,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }

    if harness == "qoder":
        state = dialect.login_state()
        report["login_state"] = state
        # 未登录提示：用一个空的临时配置目录模拟未登录，确认 ensure_logged_in 抛 AUTH_FAILED
        tmp_cfg = tempfile.mkdtemp(prefix="m9-qoder-nologin-")
        try:
            dialect.ensure_logged_in(env={"QODERCN_CONFIG_DIR": tmp_cfg})
            report["unauthenticated_hint"] = {"raised": False, "next_step": None}
        except PlatformError as exc:
            report["unauthenticated_hint"] = {
                "raised": True, "category": str(exc.category),
                "next_step": (exc.details or {}).get("next_step"),
                "message": scrub(exc.message)[:240],
            }
        if not state.get("logged_in"):
            report["error"] = "Qoder CN 未登录：%s" % state.get("reason")
            return finish(report, {}, "")

    if not binary:
        report["error"] = "找不到可执行文件：%s" % (dialect_cls.BINARY_CANDIDATES,)
        return finish(report, {}, "")

    scratch = Path(tempfile.mkdtemp(prefix="m9-%s-round-" % harness))
    workspace = scratch / "workspace"
    out_area = scratch / "out"
    log_dir = scratch / "mcp-logs"
    for directory in (workspace, out_area, log_dir):
        directory.mkdir(parents=True, exist_ok=True)
    input_path = workspace / "probe-input.txt"
    input_path.write_text(PROBE_INPUT_TEXT, encoding="utf-8")
    spec_path = scratch / "stage-spec.json"
    spec_path.write_text(json.dumps(_stage_spec(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    mcp_servers = [{
        "name": "cafe-submit",
        "command": sys.executable,
        "args": [str(SUBMIT_SERVER)],
        "env": [
            {"name": "CAFE_MCP_STAGE_SPEC", "value": str(spec_path)},
            {"name": "CAFE_MCP_OUT_DIR", "value": str(out_area)},
            {"name": "CAFE_MCP_LOG_DIR", "value": str(log_dir)},
        ],
    }]
    env = dict(os.environ)
    env.setdefault("CAFE_DATA_DIR", str(scratch))

    store = EventStore(str(scratch))
    session = AcpSession(
        harness=harness,
        argv=dialect_cls.launch_argv(binary),
        cwd=str(workspace),
        env=env,
        dialect=dialect,
        events=store,
        run_id="m9-%s-round" % harness,
        stage_id=None,
        attempt_id="m9-%s-round" % harness,
        agent_id="m9-%s-round" % harness,
        mcp_servers=mcp_servers,
        permission_policy=readonly_policy,
        timeouts={"prompt": float(os.environ.get("M9_PROMPT_TIMEOUT") or 240.0),
                  "total_timeout": 420.0},
    )

    report["scratch"] = str(scratch)
    try:
        session.start()
        init = session.initialize_result or {}
        new = session.session_result or {}
        report["initialize"] = {
            "protocolVersion": init.get("protocolVersion"),
            "agentInfo": init.get("agentInfo"),
        }
        report["session_new"] = {
            "sessionId": new.get("sessionId"),
            "modes": [m.get("id") for m in ((new.get("modes") or {}).get("availableModes") or [])
                      if isinstance(m, dict)],
            "config_options": [
                {"id": item.get("id"), "category": item.get("category"),
                 "currentValue": item.get("currentValue")}
                for item in (new.get("configOptions") or []) if isinstance(item, dict)
            ],
        }
        if harness == "mcode":
            # 驱动层握手后应已显式下发 permissionMode=default（session/new 的
            # configOptions 对端会忽略，实测仍是 bypassPermissions）。
            item = config_item(new.get("configOptions"), "permissionMode")
            report["permission_mode_initial"] = item.get("currentValue") if isinstance(item, dict) else None
            item2 = config_item(session.config_options, "permissionMode")
            report["permission_mode_after_start"] = item2.get("currentValue") if isinstance(item2, dict) else None
            wanted_model = (os.environ.get("M9_MCODE_MODEL") or "").strip()
            if wanted_model:
                params = {"sessionId": session.session_id, "configId": "model", "value": wanted_model}
                try:
                    res = session._request("session/set_config_option", params, timeout=30.0)
                    report["model_switch"] = {"requested": wanted_model, "ok": True,
                                              "result": scrub(res)}
                    item3 = config_item(session.config_options, "model")
                    report["model_after"] = item3.get("currentValue") if isinstance(item3, dict) else None
                except PlatformError as exc:
                    report["model_switch"] = {"requested": wanted_model, "ok": False,
                                              "error": {"category": str(exc.category),
                                                        "message": scrub(exc.message)[:240]}}

        turn = session.prompt(PROBE_PROMPT_TEMPLATE % (input_path, SUBMIT_TOOL_NAME))
        report["turn"] = {
            "status": turn.status,
            "stop_reason": getattr(session, "_stop_reason", None),
            "text_tail": scrub((turn.text or "")[-400:]),
            "usage": turn.usage,
            "error": scrub(turn.error) if turn.error else None,
        }
    except PlatformError as exc:
        report["error"] = {"category": str(exc.category), "message": scrub(exc.message)[:400],
                           "details": scrub(exc.details)}
    except Exception as exc:  # noqa: BLE001
        report["error"] = "%s: %s" % (type(exc).__name__, scrub(exc)[:300] if isinstance(exc, str) else str(exc)[:300])
    finally:
        try:
            session.close()
        except Exception:
            pass

    # 事件：权限请求/裁决、错误、轮次状态
    try:
        events = store.read_run("m9-%s-round" % harness)
        types = {}
        permissions = []
        for ev in events:
            types[ev.type] = types.get(ev.type, 0) + 1
            if ev.type in ("permission.requested", "permission.resolved"):
                permissions.append({"type": ev.type, "payload": scrub(ev.payload)})
        report["event_types"] = types
        report["permissions"] = permissions[:20]
    except Exception as exc:  # noqa: BLE001
        report["events_error"] = "%s: %s" % (type(exc).__name__, exc)
    try:
        store.close()
    except Exception:
        pass
    return finish(report, {"out": out_area, "log_dir": log_dir}, str(scratch))


def finish(report, dirs, scratch):
    out_area = Path(dirs.get("out")) if dirs.get("out") else None
    log_dir = Path(dirs.get("log_dir")) if dirs.get("log_dir") else None
    if out_area is not None:
        info = artifact_info(out_area / ARTIFACT_NAME)
        report["artifact"] = {k: v for k, v in info.items() if k != "path"}
    if log_dir is not None:
        mcp_log = log_dir / "mcp-server.log"
        if mcp_log.exists():
            text = mcp_log.read_text(encoding="utf-8", errors="replace")
            report["mcp_log"] = {
                "tools_call_count": text.count('"method": "tools/call"') + text.count('"method":"tools/call"'),
                "tools_list_count": text.count('"method": "tools/list"') + text.count('"method":"tools/list"'),
            }
        else:
            report["mcp_log"] = {"exists": False}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / ("%s-round.json" % report.get("harness"))
    out_path.write_text(json.dumps(scrub(report), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "harness": report.get("harness"),
        "turn_status": (report.get("turn") or {}).get("status"),
        "artifact": bool((report.get("artifact") or {}).get("exists")),
        "mcp_tools_call": (report.get("mcp_log") or {}).get("tools_call_count"),
        "error": report.get("error"),
        "evidence": str(out_path),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("探针脚本自身抛错：%s: %s" % (type(exc).__name__, exc))
        sys.exit(1)
