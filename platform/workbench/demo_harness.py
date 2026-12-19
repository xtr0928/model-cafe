#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""离线演练 harness（Workbench 内置模拟器，不是真实模型）。

它说最小 ACP：initialize / session/new / session/set_mode /
session/set_config_option / session/prompt。收到 prompt 时，读取平台通过
session/new 传进来的 cafe-submit MCP server，调用 submit_artifact 提交
Workbench 预先生成的演练产物，然后正常结束这一轮。

用途：
- 没有网络、没有额度、没有账号时，也能验证完整的工作流管线：
  工头状态机 → 阶段派发 → 只读快照 → MCP 提交 → 不可变产物 → 门禁 → 结束。
- 它不会调用任何模型，所有产物内容都明确写着“离线演练”。

这个文件只写协议消息到 stdout；诊断写 stderr。
"""

from __future__ import annotations

import json
import os
import subprocess
import sys


def _send(obj) -> None:
    sys.stdout.write(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def _err(message: str) -> None:
    sys.stderr.write("[cafe-demo-harness] %s\n" % message)
    sys.stderr.flush()


def _mcp_call(server: dict, arguments: dict) -> dict:
    """启动平台传入的 MCP server，握手后调用一次 submit_artifact。"""
    command = server.get("command")
    argv = [command] + [str(x) for x in (server.get("args") or [])]
    env = dict(os.environ)
    raw_env = server.get("env") or []
    if isinstance(raw_env, dict):
        raw_env = [{"name": k, "value": v} for k, v in raw_env.items()]
    for item in raw_env:
        if isinstance(item, dict) and item.get("name") is not None:
            env[str(item["name"])] = str(item.get("value") or "")

    proc = subprocess.Popen(
        argv,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        env=env,
    )
    try:
        def rpc(msg_id, method, params):
            if proc.stdin is None:
                return {"error": {"message": "mcp stdin closed"}}
            proc.stdin.write(
                json.dumps(
                    {"jsonrpc": "2.0", "id": msg_id, "method": method, "params": params},
                    ensure_ascii=False,
                )
                + "\n"
            )
            proc.stdin.flush()
            while True:
                line = proc.stdout.readline() if proc.stdout is not None else ""
                if not line:
                    return {"error": {"message": "mcp server closed"}}
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if obj.get("id") == msg_id:
                    return obj

        rpc(1, "initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "cafe-demo-harness", "version": "1.0"},
        })
        return rpc(2, "tools/call", {
            "name": "submit_artifact",
            "arguments": arguments,
        })
    finally:
        try:
            if proc.stdin is not None:
                proc.stdin.close()
        except OSError:
            pass
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except Exception:
            try:
                proc.kill()
            except Exception:
                pass


def _load_spec(server: dict):
    raw_env = server.get("env") or []
    env = {}
    if isinstance(raw_env, dict):
        env = {str(k): str(v) for k, v in raw_env.items()}
    else:
        for item in raw_env:
            if isinstance(item, dict) and item.get("name") is not None:
                env[str(item["name"])] = str(item.get("value") or "")
    spec_path = env.get("CAFE_MCP_STAGE_SPEC")
    if not spec_path or not os.path.isfile(spec_path):
        return None
    try:
        with open(spec_path, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except Exception as exc:  # noqa: BLE001
        _err("读阶段规格失败：%s" % exc)
        return None


def _default_value(prop: dict):
    if not isinstance(prop, dict):
        return "离线演练占位内容"
    kind = prop.get("type")
    if isinstance(kind, list):
        kind = kind[0] if kind else "string"
    if kind == "object":
        return {"demo": True, "note": "离线演练占位对象"}
    if kind == "array":
        return []
    if kind == "integer":
        return int(prop.get("minimum", 1))
    if kind == "number":
        return float(prop.get("minimum", 1))
    if kind == "boolean":
        return True
    return "离线演练占位内容"


def _build_arguments(server: dict) -> dict:
    spec = _load_spec(server)
    outputs = {}
    try:
        outputs = json.loads(os.environ.get("CAFE_DEMO_OUTPUTS") or "{}")
    except ValueError:
        outputs = {}
    if not isinstance(outputs, dict):
        outputs = {}

    tool = {}
    if isinstance(spec, dict):
        tools = spec.get("tools") or []
        if tools and isinstance(tools[0], dict):
            tool = tools[0]
    schema = tool.get("inputSchema") if isinstance(tool, dict) else None
    props = schema.get("properties") if isinstance(schema, dict) else None
    writes = tool.get("writes") if isinstance(tool, dict) else None
    if not isinstance(writes, dict):
        writes = {}

    args = {}
    if isinstance(props, dict):
        for port, prop in props.items():
            rel = writes.get(port, port)
            if rel in outputs:
                args[port] = outputs[rel]
            elif port in outputs:
                args[port] = outputs[port]
            else:
                args[port] = _default_value(prop)
    else:
        for key, value in outputs.items():
            args[key] = value
    return args


def main() -> int:
    session_id = "demo-session"
    mcp_servers = []
    config_options = []

    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            continue
        try:
            msg = json.loads(raw)
        except ValueError:
            continue
        method = msg.get("method")
        msg_id = msg.get("id")
        params = msg.get("params") or {}

        if method is None:
            continue  # 客户端对反向请求的响应，这里不主动发反向请求

        if method == "initialize":
            _send({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "protocolVersion": 1,
                    "agentCapabilities": {"promptCapabilities": {"embeddedContext": False}},
                    "agentInfo": {"name": "cafe-demo-harness", "version": "1.0"},
                    "authMethods": [],
                },
            })
            continue

        if method == "session/new":
            mcp_servers = params.get("mcpServers") or []
            _send({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "sessionId": session_id,
                    "modes": {
                        "currentModeId": "default",
                        "availableModes": [
                            {"id": "default", "name": "Default", "description": "离线演练模式"},
                        ],
                    },
                    "configOptions": config_options,
                },
            })
            continue

        if method == "session/set_mode":
            _send({"jsonrpc": "2.0", "id": msg_id, "result": {}})
            continue

        if method == "session/set_config_option":
            # 演练绑定不绑模型；真收到也回显当前值，避免驱动误判。
            config_options = [{
                "type": "select", "id": "model", "category": "model",
                "currentValue": params.get("value"), "options": [],
            }]
            _send({"jsonrpc": "2.0", "id": msg_id, "result": {"configOptions": config_options}})
            continue

        if method == "session/prompt":
            prompt = params.get("prompt") or []
            prompt_text = ""
            if isinstance(prompt, list):
                prompt_text = "".join(
                    str(item.get("text") or "")
                    for item in prompt if isinstance(item, dict)
                )
            elif isinstance(prompt, str):
                prompt_text = prompt

            notice = "离线演练适配器收到提示词（%d 字）；不调用模型，直接提交演练产物。" % len(prompt_text)
            _send({
                "jsonrpc": "2.0",
                "method": "session/update",
                "params": {"sessionId": session_id, "update": {
                    "sessionUpdate": "agent_message_chunk",
                    "content": {"type": "text", "text": notice},
                }},
            })

            server = mcp_servers[0] if mcp_servers else None
            if server is not None:
                arguments = _build_arguments(server)
                _send({
                    "jsonrpc": "2.0",
                    "method": "session/update",
                    "params": {"sessionId": session_id, "update": {
                        "sessionUpdate": "tool_call",
                        "toolCallId": "demo-call-1",
                        "name": "submit_artifact",
                        "kind": "other",
                        "status": "in_progress",
                        "rawInput": {"ports": sorted(arguments.keys())},
                    }},
                })
                result = _mcp_call(server, arguments)
                ok = not (isinstance(result, dict) and result.get("error"))
                accepted = False
                if ok:
                    payload = result.get("result") if isinstance(result, dict) else None
                    if isinstance(payload, dict):
                        sc = payload.get("structuredContent") or {}
                        accepted = bool(sc.get("accepted"))
                        if payload.get("isError"):
                            accepted = False
                _send({
                    "jsonrpc": "2.0",
                    "method": "session/update",
                    "params": {"sessionId": session_id, "update": {
                        "sessionUpdate": "tool_call_update",
                        "toolCallId": "demo-call-1",
                        "status": "completed" if accepted else "failed",
                        "rawOutput": {"accepted": accepted, "ports": sorted(arguments.keys())},
                    }},
                })
                finish = "离线演练：已通过平台提交工具落盘 %d 个产物端口。" % len(arguments) \
                    if accepted else "离线演练：提交工具未接受，详见工具结果。"
            else:
                finish = "离线演练：没有收到 MCP 提交服务器，未产出产物。"
            _send({
                "jsonrpc": "2.0",
                "method": "session/update",
                "params": {"sessionId": session_id, "update": {
                    "sessionUpdate": "agent_message_chunk",
                    "content": {"type": "text", "text": finish},
                }},
            })
            _send({
                "jsonrpc": "2.0",
                "id": msg_id,
                "result": {
                    "stopReason": "end_turn",
                    "usage": {"used": 42, "size": 1024},
                },
            })
            continue

        if method == "session/cancel":
            continue

        if msg_id is not None:
            _send({
                "jsonrpc": "2.0",
                "id": msg_id,
                "error": {"code": -32601, "message": "demo harness 未实现：%s" % method},
            })
    return 0


if __name__ == "__main__":
    sys.exit(main())
