#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DSH 真实一轮探针：headless 只读一轮 + --patch 注入 MCP 提交产物。

密钥来源由 core.secrets 解析（环境变量 -> 专用密钥文件 -> MiniMax Code 配置），
只放进子进程环境，不打印、不写盘。
证据：tests/probes/logs/m9/dsh-round.json（不含密钥）。
运行：python3 tests/probes/m9_dsh_round.py
退出码：0 跑完（不论成败）；1 脚本自身抛错或没有密钥来源。
"""
import hashlib
import json
import os
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "platform"))

from core.secrets import apply_secrets_to_env, key_source_label, resolve_secret  # noqa: E402
from host.dsh import DshSession  # noqa: E402
from providers.probe import (  # noqa: E402
    ARTIFACT_NAME,
    PROBE_INPUT_TEXT,
    PROBE_PROMPT_TEMPLATE,
    SUBMIT_SERVER,
    SUBMIT_TOOL_NAME,
    _stage_spec,
)

OUT_DIR = ROOT / "tests" / "probes" / "logs" / "m9"


def artifact_info(path):
    path = Path(path)
    if not path.is_file():
        return {"exists": False}
    data = path.read_bytes()
    return {"exists": True, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    value, source = resolve_secret("DEEPSEEK_API_KEY")
    report = {
        "harness": "dsh",
        "key_present": bool(value),
        "key_source": source,
        "key_source_label": key_source_label(source) if source else None,
        "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    }
    if not value:
        report["error"] = "没有找到 DEEPSEEK_API_KEY（环境变量、专用密钥文件、MiniMax Code 配置都没有）"
        return finish(report)
    env, _sources = apply_secrets_to_env(["DEEPSEEK_API_KEY"])

    scratch = Path(tempfile.mkdtemp(prefix="m9-dsh-round-"))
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
    session = DshSession(
        harness="dsh", argv=["dsh"], cwd=str(workspace), env=env, events=None,
        run_id="m9-dsh-round", stage_id=None, attempt_id="att_m9_dsh_round",
        agent_id="m9-dsh-round", mcp_servers=mcp_servers, mode="readonly",
        timeouts={"prompt": 180.0},
    )
    report["scratch"] = str(scratch)
    try:
        session.start()
        turn = session.prompt(PROBE_PROMPT_TEMPLATE % (input_path, SUBMIT_TOOL_NAME))
        report["turn"] = {
            "status": turn.status,
            "stop_reason": turn.stop_reason,
            "text_tail": (turn.text or "")[-400:],
            "usage": turn.usage,
            "error": turn.error,
        }
        report["argv_tail"] = [str(a) for a in session.argv[-3:]][:2]
    except Exception as exc:  # noqa: BLE001
        report["error"] = "%s: %s" % (type(exc).__name__, str(exc)[:300])
    finally:
        try:
            session.close()
        except Exception:
            pass
    report["artifact"] = artifact_info(out_area / ARTIFACT_NAME)
    mcp_log = log_dir / "mcp-server.log"
    if mcp_log.is_file():
        text = mcp_log.read_text(encoding="utf-8", errors="replace")
        report["mcp_log"] = {
            "tools_call_count": text.count('"method": "tools/call"') + text.count('"method":"tools/call"'),
            "tools_list_count": text.count('"method": "tools/list"') + text.count('"method":"tools/list"'),
        }
    else:
        report["mcp_log"] = {"exists": False}
    return finish(report)


def finish(report):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / "dsh-round.json"
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "harness": "dsh",
        "key_present": report.get("key_present"),
        "key_source": report.get("key_source"),
        "turn_status": (report.get("turn") or {}).get("status"),
        "artifact": bool((report.get("artifact") or {}).get("exists")),
        "mcp_tools_call": (report.get("mcp_log") or {}).get("tools_call_count"),
        "error": report.get("error"),
        "evidence": str(out_path),
    }, ensure_ascii=False))
    return 0 if report.get("key_present") else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001
        print("探针脚本自身抛错：%s: %s" % (type(exc).__name__, exc))
        sys.exit(1)
