#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""零依赖 MCP stdio server：默认只提供一个"提交评审产物"的工具。

用途：实测各家 harness 是否会真的调用平台通过 ACP mcpServers 传进来的工具，
以及服务端校验失败之后模型会不会自己重试。

同时支持两种 MCP 时代：
- modern（2026-07-28 及以后）：没有握手，每个请求在 params._meta 里带协议版本；
  必须实现 server/discover。
- legacy（2025-11-25 及以前）：initialize 握手。

传输：stdin/stdout 上每行一条 JSON-RPC 消息，消息里不得含换行。
除 MCP 消息外不往 stdout 写任何东西；日志写到文件与 stderr。

M3 泛化（契约第 8.4 节）：给了 CAFE_MCP_STAGE_SPEC 就只暴露 spec 里的工具，
不合规的参数回 JSON-RPC error 且一个文件都不写；不给 spec 时行为与 M1 完全一致。
"""

import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PLATFORM_DIR = os.path.dirname(HERE)
if PLATFORM_DIR not in sys.path:
    sys.path.insert(0, PLATFORM_DIR)

# 最小 JSON Schema 校验器抽到 core/jsonschema.py，与 runner.artifacts 共用。
from core.jsonschema import validate as validate_instance  # noqa: E402

SERVER_NAME = "cafe-submit"
SERVER_VERSION = "0.1.0"
MODERN_VERSION = "2026-07-28"
DEFAULT_LEGACY_VERSION = "2025-06-18"

LOG_DIR = os.environ.get("CAFE_MCP_LOG_DIR") or os.path.join(HERE, "..", "..", "tests", "probes", "logs")
LOG_PATH = os.path.join(LOG_DIR, "mcp-server.log")
OUT_PATH = os.path.join(LOG_DIR, "submitted-review.json")

# M3：阶段规格与落盘目录
STAGE_SPEC_PATH = os.environ.get("CAFE_MCP_STAGE_SPEC")
OUT_DIR = os.environ.get("CAFE_MCP_OUT_DIR")

# 产物 schema：显式声明 draft-07（MCP 允许 inputSchema 自带 $schema）。
REVIEW_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": ["pass", "fail"]},
        "summary": {"type": "string", "minLength": 1},
        "must_fix": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "id": {"type": "string", "minLength": 1},
                    "title": {"type": "string", "minLength": 1},
                    "severity": {"type": "string", "enum": ["blocker", "major", "minor"]},
                },
                "required": ["id", "title", "severity"],
                "additionalProperties": False,
            },
        },
    },
    "required": ["verdict", "summary", "must_fix"],
    "additionalProperties": False,
}

TOOLS = [
    {
        "name": "submit_review",
        "description": "提交评审结论。这是交付评审产物的唯一方式；不要用普通文字回答代替。",
        "inputSchema": REVIEW_SCHEMA,
    }
]

# 阶段规格：启动时读一次，读不出来就明确失败，不静默退回 M1 工具。
SPEC = None


def load_stage_spec(path):
    """读 CAFE_MCP_STAGE_SPEC。返回 None 表示没有 spec（M1 模式）。"""
    if not path:
        return None
    with open(path, "r", encoding="utf-8") as f:
        spec = json.load(f)
    if not isinstance(spec, dict):
        raise ValueError("阶段规格必须是 JSON 对象")
    tools = spec.get("tools")
    if tools is None:
        tools = []
    if not isinstance(tools, list):
        raise ValueError("阶段规格的 tools 必须是数组")
    for tool in tools:
        if not isinstance(tool, dict) or not tool.get("name"):
            raise ValueError("阶段规格里的每个工具都要有 name")
    spec["tools"] = tools
    return spec


def log(direction, obj):
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": round(time.time(), 3), "dir": direction, "msg": obj}, ensure_ascii=False) + "\n")
    except Exception:
        pass


def write(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + "\n")
    sys.stdout.flush()
    log("out", obj)


def result(msg_id, payload, modern):
    if modern:
        payload = dict(payload)
        payload.setdefault("resultType", "complete")
    write({"jsonrpc": "2.0", "id": msg_id, "result": payload})


def error(msg_id, code, message, data=None):
    err = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    write({"jsonrpc": "2.0", "id": msg_id, "error": err})


def advertised_tools():
    """要暴露给客户端的工具列表。spec 模式下不暴露 writes（那是平台内部的事）。"""
    if SPEC is None:
        return TOOLS
    out = []
    for tool in SPEC["tools"]:
        item = {"name": tool["name"], "description": tool.get("description", "")}
        if "title" in tool:
            item["title"] = tool["title"]
        if "inputSchema" in tool:
            item["inputSchema"] = tool["inputSchema"]
        if "annotations" in tool:
            item["annotations"] = tool["annotations"]
        out.append(item)
    return out


def instructions():
    if SPEC is None:
        # M1 原文本，一字不改。
        return "本服务器只提供 submit_review 工具，用于提交评审产物。"
    names = "、".join(t.get("name", "") for t in SPEC["tools"])
    return "本服务器提供本阶段的产物提交工具（%s）；只有调用这些工具才算交付。" % (names,)


def find_spec_tool(name):
    for tool in SPEC["tools"]:
        if tool.get("name") == name:
            return tool
    return None


def safe_relative(rel):
    """落盘路径安全检查：相对路径、不含 .. 、不含空段。"""
    if not rel or not isinstance(rel, str):
        return False
    if rel.startswith("/") or os.path.isabs(rel):
        return False
    if rel.startswith("~"):
        return False
    for part in rel.replace("\\", "/").split("/"):
        if part in ("", ".", ".."):
            return False
    return True


def canonical_json(value):
    """规范化 JSON：键排序、UTF-8 不转义、缩进两格。"""
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def render_value(value):
    """按值的类型决定落盘内容：对象与数组写规范化 JSON，字符串原样。"""
    if isinstance(value, str):
        return value.encode("utf-8")
    return canonical_json(value).encode("utf-8")


def handle(msg):
    method = msg.get("method")
    msg_id = msg.get("id")
    params = msg.get("params") or {}
    meta = params.get("_meta") or {}
    requested = meta.get("io.modelcontextprotocol/protocolVersion")
    modern = requested is not None

    if msg_id is None:
        return  # 通知：不回复

    if method == "server/discover":
        name = SERVER_NAME
        if SPEC is not None and SPEC.get("server_name"):
            name = SPEC["server_name"]
        result(msg_id, {
            "supportedVersions": [MODERN_VERSION],
            "capabilities": {"tools": {}},
            "_meta": {"io.modelcontextprotocol/serverInfo": {"name": name, "version": SERVER_VERSION}},
            "instructions": instructions(),
        }, True)
        return

    if modern and requested != MODERN_VERSION:
        error(msg_id, -32022, "Unsupported protocol version",
              {"supported": [MODERN_VERSION], "requested": requested})
        return

    if method == "initialize":
        version = params.get("protocolVersion")
        if not isinstance(version, str):
            version = DEFAULT_LEGACY_VERSION
        name = SERVER_NAME
        if SPEC is not None and SPEC.get("server_name"):
            name = SPEC["server_name"]
        result(msg_id, {
            "protocolVersion": version,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": name, "version": SERVER_VERSION},
        }, modern)
        return

    if method == "ping":
        result(msg_id, {}, modern)
        return

    if method == "tools/list":
        payload = {"tools": advertised_tools()}
        if modern:
            # 2026-07-28 的列表结果带缓存字段；实测 ZCode 的运行时强制要求这两个字段，
            # 缺了就报 INVALID_RESULT 并把整个服务器判为连接失败。
            payload["ttlMs"] = 0
            payload["cacheScope"] = "private"
        result(msg_id, payload, modern)
        return

    if method == "tools/call":
        name = params.get("name")
        args = params.get("arguments")
        if args is None:
            args = {}
        if SPEC is None:
            handle_m1_call(msg_id, name, args, modern)
        else:
            handle_spec_call(msg_id, name, args, modern)
        return

    error(msg_id, -32601, "未实现的方法：%s" % (method,))


def handle_m1_call(msg_id, name, args, modern):
    """M1 原路径：一字不改。"""
    if name != "submit_review":
        error(msg_id, -32602, "未知工具：%s" % (name,))
        return
    errs = validate_instance(args, REVIEW_SCHEMA)
    if errs:
        text = "提交被拒绝，产物未通过 schema 校验：\n" + "\n".join("- " + e for e in errs)
        text += "\n请按 schema 修正后重新调用 submit_review。"
        result(msg_id, {"content": [{"type": "text", "text": text}], "isError": True}, modern)
        return
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(args, f, ensure_ascii=False, indent=2)
    result(msg_id, {
        "content": [{"type": "text", "text": "已收到并通过校验，产物已存档。"}],
        "structuredContent": {"accepted": True, "stored_at": OUT_PATH},
    }, modern)
    return


def handle_spec_call(msg_id, name, args, modern):
    """阶段规格模式：先校验 arguments，不合规回 JSON-RPC error 且不写任何文件。"""
    # 没有落盘目录就不写。绝不退回日志目录，那会把产物写丢。
    if not (OUT_DIR or "").strip():
        error(msg_id, -32603, "没有配置产物落盘目录（环境变量 CAFE_MCP_OUT_DIR），产物未落盘")
        return

    tool = find_spec_tool(name)
    if tool is None:
        error(msg_id, -32602, "未知工具：%s" % (name,))
        return

    schema = tool.get("inputSchema")
    if not isinstance(schema, dict):
        schema = {}
    errs = validate_instance(args, schema)
    if errs:
        message = "提交被拒绝，参数不符合 schema：\n" + "\n".join("- " + e for e in errs)
        error(msg_id, -32602, message, {"tool": name, "errors": errs})
        return

    writes = tool.get("writes")
    if not isinstance(writes, dict):
        writes = {}
    # 先把落盘路径全部检查一遍，不合规就一个文件都不写。
    for key, rel in writes.items():
        if not safe_relative(rel):
            error(msg_id, -32602, "落盘路径不安全：%s -> %r" % (key, rel), {"tool": name})
            return

    written = {}
    for key, rel in writes.items():
        if key not in args:
            continue
        target = os.path.join(OUT_DIR, rel)
        parent = os.path.dirname(target)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(target, "wb") as f:
            f.write(render_value(args[key]))
        written[key] = target

    result(msg_id, {
        "content": [{"type": "text", "text": "已收到并通过校验，产物已落盘。"}],
        "structuredContent": {"accepted": True, "stored_at": OUT_DIR, "written": written},
    }, modern)
    return


def main():
    global SPEC
    log("meta", {"event": "start", "pid": os.getpid(), "argv": sys.argv[1:]})
    try:
        SPEC = load_stage_spec(STAGE_SPEC_PATH)
    except Exception as exc:
        sys.stderr.write("阶段规格读不出来：%s\n" % (exc,))
        log("meta", {"event": "spec_error", "err": repr(exc)})
        sys.exit(2)
    if SPEC is not None:
        # 给了阶段规格就必须给落盘目录：产物只进 ArtifactStore.stage_area(attempt_id)，
        # 不给就明确失败，绝不换个目录把产物写丢。
        if not (OUT_DIR or "").strip():
            message = "给了阶段规格却没有指定产物落盘目录（环境变量 CAFE_MCP_OUT_DIR），产物无处落盘"
            sys.stderr.write(message + "\n")
            log("meta", {"event": "spec_error", "err": message})
            sys.exit(2)
        log("meta", {"event": "spec_loaded", "tools": [t.get("name") for t in SPEC["tools"]],
                     "out_dir": OUT_DIR})
    for raw in sys.stdin.buffer:
        line = raw.decode("utf-8", "replace").strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except Exception as exc:
            log("in", {"bad_line": line[:400], "err": str(exc)})
            error(None, -32700, "解析失败：%s" % (exc,))
            continue
        log("in", msg)
        try:
            handle(msg)
        except Exception as exc:
            log("meta", {"event": "handler_error", "err": repr(exc)})
            if msg.get("id") is not None:
                error(msg.get("id"), -32603, "内部错误：%s" % (exc,))
    log("meta", {"event": "eof"})


if __name__ == "__main__":
    main()
