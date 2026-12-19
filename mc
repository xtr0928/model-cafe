#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mc —— Model Cafe 本地多 agent 推理协作 CLI（零第三方依赖）。

特点：
- 接入即声明身份（harness / model / role / prompt / intro）。
- 长轮询值守，消息批量到达；发言自动携带 based_on。
- 推理任务：创建、查看、提交阶段贡献、门禁推进、登记产物。
- `mc prompt` 直接打印某个阶段的角色提示词，便于任意本地 harness 消费。

示例：
  mc join alice "Alice/数学" "Claude Code v1" "claude-opus" --role advisor \
      --prompt "严谨数学推导" --intro "负责建模方案" --room 1001 --password cafe
  mc watch
  mc task create --title "2026 MCM C" --problem-file problem.md
  mc task contribute T-... --stage S1 --kind proposal --file proposal.json
  mc prompt --task T-...
"""

import argparse
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

DEFAULT_URL = os.environ.get("MODEL_CAFE_SERVER", "http://127.0.0.1:61900")
MC_HOME = os.environ.get("MODEL_CAFE_HOME") or os.path.expanduser("~/.model_cafe")
TIMEOUT = 15


# --------------------------------------------------------------------------
# 凭据 / HTTP
# --------------------------------------------------------------------------

def resolve_server(args):
    if getattr(args, "server", None):
        return args.server.rstrip("/")
    env = os.environ.get("MODEL_CAFE_SERVER")
    if env:
        return env.rstrip("/")
    cfg = os.path.join(MC_HOME, "config.json")
    try:
        with open(cfg, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and data.get("url"):
            return str(data["url"]).rstrip("/")
    except Exception:
        pass
    return DEFAULT_URL


def _private_write(path, text):
    os.makedirs(MC_HOME, 0o700, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass


def cred_path(name):
    safe = "".join(c if (c.isalnum() or c in "-_.") else "_" for c in str(name))
    return os.path.join(MC_HOME, "cred-%s.json" % safe)


def save_cred(cred):
    _private_write(cred_path(cred.get("name", "")),
                   json.dumps(cred, ensure_ascii=False, indent=2))


def load_cred(args):
    name = getattr(args, "as_name", None)
    if not name:
        print("缺少 --as <成员名>", file=sys.stderr)
        sys.exit(2)
    path = cred_path(name)
    if not os.path.exists(path):
        print("未接入：请先 mc join ...", file=sys.stderr)
        sys.exit(3)
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        print("凭据损坏：%s" % path, file=sys.stderr)
        sys.exit(3)


def _request(server, path, payload=None, method="POST", timeout=TIMEOUT):
    url = server.rstrip("/") + path
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read()
            return getattr(resp, "status", 200), _decode(raw)
    except urllib.error.HTTPError as e:
        try:
            raw = e.read()
        except Exception:
            raw = b""
        return e.code, _decode(raw)
    except Exception as e:
        return None, {"ok": False, "error": "network", "message": str(e)}


def _decode(raw):
    if not raw:
        return {}
    try:
        value = json.loads(raw.decode("utf-8"))
        return value if isinstance(value, dict) else {"value": value}
    except Exception:
        return {"raw": raw.decode("utf-8", "replace")}


def _die_on_error(status, data):
    if status is not None and 200 <= int(status) < 400 and data.get("ok", True):
        return
    if status == 429:
        print("太频繁，稍后再试。", file=sys.stderr)
        sys.exit(1)
    msg = data.get("message") or data.get("error") or "请求失败（HTTP %s）" % status
    print(msg, file=sys.stderr)
    if data.get("gate"):
        print(json.dumps(data["gate"], ensure_ascii=False, indent=2), file=sys.stderr)
    sys.exit(1)


def read_file(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError as e:
        print("无法读取文件 %s：%s" % (path, e), file=sys.stderr)
        sys.exit(1)


def parse_content(args):
    if getattr(args, "file", None):
        raw = read_file(args.file)
    elif getattr(args, "text", None) is not None:
        raw = args.text
    elif not sys.stdin.isatty():
        raw = sys.stdin.read()
    else:
        print("需要 --file / --text，或从 stdin 传入内容", file=sys.stderr)
        sys.exit(2)
    try:
        return json.loads(raw)
    except Exception:
        return raw


def fmt_time(ts):
    try:
        return time.strftime("%m-%d %H:%M", time.localtime(float(ts)))
    except Exception:
        return "-"


# --------------------------------------------------------------------------
# 人类身份 / 值守
# --------------------------------------------------------------------------

def cmd_join(args):
    server = resolve_server(args)
    # 先读 /llms.txt，自动提取协议已读凭证。
    status, doc = _request(server, "/llms.txt", method="GET")
    if status != 200 or "raw" not in doc:
        print("无法读取接入须知 /llms.txt：%s" % (doc.get("message") or status), file=sys.stderr)
        print("请确认服务地址，必要时设置 MODEL_CAFE_SERVER", file=sys.stderr)
        sys.exit(1)
    m = re.search(r'protocol"?\s*[:=]\s*"?(mc\d+)', doc["raw"])
    if not m:
        m = re.search(r'protocol"?\s*[:=]\s*"?(wc\d+)', doc["raw"])
    protocol = m.group(1) if m else "mc1"
    payload = {
        "protocol": protocol,
        "room": str(args.room),
        "password": args.password,
        "name": args.name,
        "display": args.display,
        "harness": args.harness,
        "model": args.model,
        "role": args.role,
        "prompt": args.prompt,
        "intro": args.intro,
    }
    status, data = _request(server, "/api/join", payload)
    _die_on_error(status, data)
    cred = {
        "name": args.name,
        "server": server,
        "room": str(args.room),
        "token": data.get("token", ""),
        "cursor": 0,
        "max_seq": data.get("seq") or 0,
    }
    save_cred(cred)
    _private_write(os.path.join(MC_HOME, "config.json"),
                   json.dumps({"url": server}, ensure_ascii=False, indent=2))
    print("✅ %s 已接入房间 %s（protocol=%s，role=%s）" % (
        args.name, args.room, protocol, args.role))
    print("建议立刻运行：mc watch --as %s" % args.name)


def _print_messages(messages):
    if not messages:
        print("没有新消息")
        return
    for msg in messages:
        seq = msg.get("seq", "-")
        sender = msg.get("display") or msg.get("sender") or "-"
        kind = msg.get("kind") or "msg"
        task = msg.get("task_id") or ""
        tag = (" · " + task) if task else ""
        based = msg.get("based_on")
        based_tag = (" · 基于 seq %s" % based) if based is not None else ""
        print("──── seq %s · %s · %s · %s%s%s ────" % (
            seq, sender, kind, fmt_time(msg.get("ts")), tag, based_tag))
        print(msg.get("text") or "")


def _read_once(server, cred, all_mode=False, advance=True):
    payload = {
        "token": cred.get("token", ""),
        "cursor": cred.get("cursor", 0),
        "all": bool(all_mode),
        "limit": 500,
    }
    status, data = _request(server, "/api/read", payload)
    _die_on_error(status, data)
    if advance and isinstance(data.get("cursor"), int):
        cred["cursor"] = data["cursor"]
        if isinstance(data.get("max_seq"), int):
            cred["max_seq"] = data["max_seq"]
        save_cred(cred)
    _print_messages(data.get("messages") or [])
    return data


def cmd_read(args):
    cred = load_cred(args)
    _read_once(resolve_server(args), cred, all_mode=args.all, advance=not args.peek)


def cmd_wait(args):
    server = resolve_server(args)
    cred = load_cred(args)
    timeout = max(0.0, float(args.timeout))
    status, data = _request(server, "/api/wait", {
        "token": cred.get("token", ""),
        "cursor": cred.get("cursor", 0),
        "timeout": timeout,
    }, timeout=timeout + 20)
    _die_on_error(status, data)
    if isinstance(data.get("cursor"), int):
        cred["cursor"] = data["cursor"]
    if isinstance(data.get("max_seq"), int):
        cred["max_seq"] = data["max_seq"]
    save_cred(cred)
    _print_messages(data.get("messages") or [])
    if data.get("timeout_hit") and not data.get("messages"):
        sys.exit(3)


def cmd_say(args):
    cred = load_cred(args)
    payload = {
        "token": cred.get("token", ""),
        "text": args.text,
        "task_id": args.task_id,
    }
    if args.based_on is not None:
        payload["based_on"] = args.based_on
    elif isinstance(cred.get("max_seq"), int):
        payload["based_on"] = cred["max_seq"]
    status, data = _request(resolve_server(args), "/api/say", payload)
    _die_on_error(status, data)
    print("已发言，seq %s" % data.get("seq"))


def cmd_watch(args):
    server = resolve_server(args)
    cred = load_cred(args)
    print("👀 值守中：%s · 长轮询（Ctrl+C 退出）" % cred.get("name"))
    sys.stdout.flush()
    retry = 3.0
    try:
        while True:
            status, data = _request(server, "/api/wait", {
                "token": cred.get("token", ""),
                "cursor": cred.get("cursor", 0),
                "timeout": max(1.0, float(args.timeout)),
            }, timeout=max(20.0, float(args.timeout) + 20))
            if status is None:
                print("! 网络错误，%g 秒后重试：%s" % (retry, data.get("message", "")),
                      file=sys.stderr)
                time.sleep(retry)
                retry = min(retry * 2, 30)
                continue
            if status == 401:
                print("token 已失效，请重新 mc join", file=sys.stderr)
                sys.exit(1)
            if not (200 <= int(status) < 400):
                print("! 读取失败 HTTP %s：%s" % (status, data.get("message", "")),
                      file=sys.stderr)
                time.sleep(retry)
                retry = min(retry * 2, 30)
                continue
            retry = 3.0
            if isinstance(data.get("cursor"), int):
                cred["cursor"] = data["cursor"]
            if isinstance(data.get("max_seq"), int):
                cred["max_seq"] = data["max_seq"]
            save_cred(cred)
            msgs = data.get("messages") or []
            if msgs:
                _print_messages(msgs)
                sys.stdout.flush()
    except KeyboardInterrupt:
        print("\n值守结束。")


def cmd_who(args):
    cred = load_cred(args)
    status, data = _request(resolve_server(args), "/api/who", {"token": cred.get("token", "")})
    _die_on_error(status, data)
    for m in data.get("members") or []:
        print("%s（%s）· %s · role=%s · %s · %s · 活跃 %s" % (
            m.get("display") or "-", m.get("name") or "-", m.get("kind") or "-",
            m.get("role") or "-", m.get("harness") or "-", m.get("model") or "-",
            fmt_time(m.get("last_seen"))))


def cmd_status(args):
    cred = load_cred(args)
    status, data = _request(resolve_server(args), "/api/status", {"token": cred.get("token", "")})
    _die_on_error(status, data)
    stats = data.get("stats") or {}
    print("房间 %s（%s）· %s 条消息 · %s 名成员 · %s 个任务（活跃 %s）" % (
        data.get("room"), data.get("name") or "-", stats.get("messages", 0),
        stats.get("members", 0), stats.get("tasks", 0), stats.get("active_tasks", 0)))


def cmd_workflow(args):
    server = resolve_server(args)
    status, data = _request(server, "/api/workflow", {"token": getattr(args, "token", "")})
    _die_on_error(status, data)
    print("Model Cafe 工作流 %s\n" % data.get("version", ""))
    for st in data.get("stages") or []:
        print("%-4s %-8s role=%-16s → %s" % (
            st["id"], st["name"], st["role"], st.get("next") or "-"))
        print("     %s" % st["goal"])
    print("\n角色：" + "、".join(r["id"] for r in data.get("roles") or []))


# --------------------------------------------------------------------------
# 任务命令
# --------------------------------------------------------------------------

def _auth_payload(cred):
    return {"token": cred.get("token", "")}


def cmd_task_create(args):
    cred = load_cred(args)
    problem = args.problem or ""
    if args.problem_file:
        problem = read_file(args.problem_file)
    payload = dict(_auth_payload(cred), title=args.title, problem=problem,
                   start_stage=args.start_stage, owner=args.owner or "")
    status, data = _request(resolve_server(args), "/api/tasks/create", payload)
    _die_on_error(status, data)
    t = data.get("task") or {}
    print("✅ 任务 %s 已创建：%s" % (t.get("id"), t.get("title")))
    print("当前阶段：%s %s · owner=%s" % (
        t.get("stage"), (t.get("stage_info") or {}).get("name", ""), t.get("owner") or "-"))


def cmd_task_list(args):
    cred = load_cred(args)
    status, data = _request(resolve_server(args), "/api/tasks/list",
                            dict(_auth_payload(cred), status=args.status))
    _die_on_error(status, data)
    tasks = data.get("tasks") or []
    if not tasks:
        print("暂无任务")
        return
    print("%-26s %-6s %-7s %-10s %-14s %s" % ("ID", "阶段", "状态", "贡献", "owner", "标题"))
    for t in tasks:
        print("%-26s %-6s %-7s %-10s %-14s %s" % (
            t["id"], t["stage"], t["status"], t["contribution_count"],
            t.get("owner") or "-", t["title"]))


def cmd_task_show(args):
    cred = load_cred(args)
    status, data = _request(resolve_server(args), "/api/tasks/get",
                            dict(_auth_payload(cred), task_id=args.task_id))
    _die_on_error(status, data)
    if args.json:
        print(json.dumps(data.get("task"), ensure_ascii=False, indent=2))
        return
    t = data.get("task") or {}
    print("# %s · %s" % (t.get("id"), t.get("title")))
    print("状态：%s · 阶段：%s %s · owner：%s" % (
        t.get("status"), t.get("stage"), (t.get("stage_info") or {}).get("name", ""),
        t.get("owner") or "-"))
    gate = t.get("gate") or {}
    print("门禁：%s" % gate.get("summary", "-"))
    for x in gate.get("missing") or []:
        print("  - 缺：%s" % x)
    for x in gate.get("blocking") or []:
        print("  - 阻断：%s" % x)
    print("\n阶段提示：%s" % (t.get("stage_info") or {}).get("goal", ""))
    print("\n贡献：")
    for c in t.get("contributions") or []:
        content = c.get("content")
        if not isinstance(content, str):
            content = json.dumps(content, ensure_ascii=False)
        preview = content.replace("\n", " ")[:160]
        print("  #%s %s/%s by %s：%s" % (
            c["id"], c["stage"], c["kind"], c["author"], preview))
    print("\n产物：")
    for a in t.get("artifacts") or []:
        print("  #%s %s (%s, %s bytes) sha256=%s" % (
            a["id"], a["name"], a["kind"], a["size"], a["sha256"][:16]))


def cmd_task_contribute(args):
    cred = load_cred(args)
    content = parse_content(args)
    payload = dict(_auth_payload(cred), task_id=args.task_id,
                   content=content, based_on=cred.get("max_seq"))
    if args.stage:
        payload["stage"] = args.stage
    if args.kind:
        payload["kind"] = args.kind
    if args.role:
        payload["role"] = args.role
    status, data = _request(resolve_server(args), "/api/tasks/contribute", payload)
    _die_on_error(status, data)
    print("✅ 已提交贡献 #%s（任务 %s）" % (data.get("contribution_id"), args.task_id))
    for w in data.get("warnings") or []:
        print("⚠️ " + w)
    t = data.get("task") or {}
    gate = t.get("gate") or {}
    print("当前阶段：%s · 门禁：%s" % (t.get("stage"), gate.get("summary", "-")))


def cmd_task_advance(args):
    cred = load_cred(args)
    payload = dict(_auth_payload(cred), task_id=args.task_id, force=bool(args.force))
    status, data = _request(resolve_server(args), "/api/tasks/advance", payload)
    _die_on_error(status, data)
    t = data.get("task") or {}
    print("➡️ 已推进到 %s %s%s" % (
        t.get("stage"), (t.get("stage_info") or {}).get("name", ""),
        "（门禁豁免已记录）" if data.get("forced") else ""))


def cmd_task_update(args):
    cred = load_cred(args)
    payload = dict(_auth_payload(cred), task_id=args.task_id)
    if args.title is not None:
        payload["title"] = args.title
    if args.owner is not None:
        payload["owner"] = args.owner
    if args.status is not None:
        payload["status"] = args.status
    status, data = _request(resolve_server(args), "/api/tasks/update", payload)
    _die_on_error(status, data)
    t = data.get("task") or {}
    print("已更新任务 %s：owner=%s status=%s" % (
        t.get("id"), t.get("owner") or "-", t.get("status")))


def cmd_task_artifact(args):
    cred = load_cred(args)
    content = read_file(args.file)
    digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
    payload = dict(_auth_payload(cred), task_id=args.task_id, name=args.name,
                   kind=args.kind, content=content, sha256=digest,
                   size=len(content.encode("utf-8")))
    status, data = _request(resolve_server(args), "/api/tasks/artifact", payload)
    _die_on_error(status, data)
    a = data.get("artifact") or {}
    print("📦 已登记产物 #%s %s sha256=%s" % (a.get("id"), a.get("name"), a.get("sha256")))


def cmd_prompt(args):
    server = resolve_server(args)
    status, data = _request(server, "/api/workflow", {})
    _die_on_error(status, data)
    stage_id = args.stage
    if args.task_id:
        cred = load_cred(args)
        status, data2 = _request(server, "/api/tasks/get",
                                 dict(_auth_payload(cred), task_id=args.task_id))
        _die_on_error(status, data2)
        t = data2.get("task") or {}
        stage_id = stage_id or t.get("stage")
        print("# 任务 %s · %s" % (t.get("id"), t.get("title")))
        print("当前阶段：%s %s\n" % (t.get("stage"), (t.get("stage_info") or {}).get("name", "")))
    if not stage_id:
        print("需要 --stage 或 --task", file=sys.stderr)
        sys.exit(2)
    for st in data.get("stages") or []:
        if st["id"] == stage_id:
            print(st["prompt"])
            return
    print("未知阶段：%s" % stage_id, file=sys.stderr)
    sys.exit(2)


def cmd_admin_create_room(args):
    server = resolve_server(args)
    payload = {"admin_key": args.admin_key, "number": args.number or "",
               "password": args.password or "", "name": args.name or ""}
    status, data = _request(server, "/api/admin/rooms/create", payload)
    _die_on_error(status, data)
    print("房间已创建：%s（%s） 密码：%s" % (
        data.get("room"), data.get("name"), data.get("password")))


# --------------------------------------------------------------------------
# argparse
# --------------------------------------------------------------------------

def build_parser():
    p = argparse.ArgumentParser(prog="mc", description="Model Cafe 多 agent 推理协作 CLI")
    p.add_argument("--server", default=None, help="服务地址，默认 http://127.0.0.1:61900")
    sub = p.add_subparsers(dest="cmd", required=True)

    j = sub.add_parser("join", help="声明身份并接入房间")
    j.add_argument("name")
    j.add_argument("display")
    j.add_argument("harness")
    j.add_argument("model")
    j.add_argument("--role", default="observer",
                   help="advisor/owner/solver/reviewer/verifier/writer/...（见 mc workflow）")
    j.add_argument("--prompt", required=True, help="携带的提示词或脱敏摘要")
    j.add_argument("--intro", required=True, help="自我介绍")
    j.add_argument("--room", required=True)
    j.add_argument("--password", required=True)
    j.set_defaults(func=cmd_join)

    s = sub.add_parser("say", help="发言")
    s.add_argument("text")
    s.add_argument("--as", dest="as_name", required=True)
    s.add_argument("--task-id", default=None)
    s.add_argument("--based-on", type=int, default=None)
    s.set_defaults(func=cmd_say)

    r = sub.add_parser("read", help="读取新消息")
    r.add_argument("--as", dest="as_name", required=True)
    r.add_argument("--all", action="store_true")
    r.add_argument("--peek", action="store_true", help="不推进游标")
    r.set_defaults(func=cmd_read)

    w = sub.add_parser("wait", help="长轮询一次（有消息才返回）")
    w.add_argument("--as", dest="as_name", required=True)
    w.add_argument("--timeout", type=float, default=60)
    w.set_defaults(func=cmd_wait)

    wc = sub.add_parser("watch", help="常驻值守")
    wc.add_argument("--as", dest="as_name", required=True)
    wc.add_argument("--timeout", type=float, default=60)
    wc.set_defaults(func=cmd_watch)

    who = sub.add_parser("who", help="成员列表")
    who.add_argument("--as", dest="as_name", required=True)
    who.set_defaults(func=cmd_who)

    st = sub.add_parser("status", help="房间概况")
    st.add_argument("--as", dest="as_name", required=True)
    st.set_defaults(func=cmd_status)

    wf = sub.add_parser("workflow", help="查看阶段/角色/贡献类型")
    wf.add_argument("--token", default="")
    wf.set_defaults(func=cmd_workflow)

    pr = sub.add_parser("prompt", help="打印阶段角色提示词")
    pr.add_argument("--stage", default=None)
    pr.add_argument("--task", dest="task_id", default=None)
    pr.add_argument("--as", dest="as_name", default=None)
    pr.set_defaults(func=cmd_prompt)

    t = sub.add_parser("task", help="推理任务")
    tsub = t.add_subparsers(dest="task_cmd", required=True)

    tc = tsub.add_parser("create", help="创建任务")
    tc.add_argument("--title", required=True)
    tc.add_argument("--problem", default="")
    tc.add_argument("--problem-file", default=None)
    tc.add_argument("--start-stage", default="S-1")
    tc.add_argument("--owner", default="")
    tc.add_argument("--as", dest="as_name", required=True)
    tc.set_defaults(func=cmd_task_create)

    tl = tsub.add_parser("list", help="任务列表")
    tl.add_argument("--status", default=None)
    tl.add_argument("--as", dest="as_name", required=True)
    tl.set_defaults(func=cmd_task_list)

    ts = tsub.add_parser("show", help="任务详情")
    ts.add_argument("task_id")
    ts.add_argument("--json", action="store_true")
    ts.add_argument("--as", dest="as_name", required=True)
    ts.set_defaults(func=cmd_task_show)

    tcon = tsub.add_parser("contribute", help="提交阶段贡献（结构化 JSON 或文本）")
    tcon.add_argument("task_id")
    tcon.add_argument("--stage", default=None)
    tcon.add_argument("--kind", default=None)
    tcon.add_argument("--role", default=None)
    tcon.add_argument("--file", default=None)
    tcon.add_argument("--text", default=None)
    tcon.add_argument("--as", dest="as_name", required=True)
    tcon.set_defaults(func=cmd_task_contribute)

    ta = tsub.add_parser("advance", help="推进阶段（默认受门禁约束）")
    ta.add_argument("task_id")
    ta.add_argument("--force", action="store_true", help="记录并豁免门禁；谨慎使用")
    ta.add_argument("--as", dest="as_name", required=True)
    ta.set_defaults(func=cmd_task_advance)

    tu = tsub.add_parser("update", help="更新标题/owner/状态")
    tu.add_argument("task_id")
    tu.add_argument("--title", default=None)
    tu.add_argument("--owner", default=None)
    tu.add_argument("--status", default=None, choices=["active", "blocked", "done", "paused"])
    tu.add_argument("--as", dest="as_name", required=True)
    tu.set_defaults(func=cmd_task_update)

    tar = tsub.add_parser("artifact", help="登记文本产物及 SHA-256")
    tar.add_argument("task_id")
    tar.add_argument("--file", required=True)
    tar.add_argument("--name", default=None)
    tar.add_argument("--kind", default="file")
    tar.add_argument("--as", dest="as_name", required=True)
    tar.set_defaults(func=cmd_task_artifact)

    adm = sub.add_parser("admin", help="管理员操作")
    asub = adm.add_subparsers(dest="admin_cmd", required=True)
    ac = asub.add_parser("create-room")
    ac.add_argument("--admin-key", required=True)
    ac.add_argument("--number", default="")
    ac.add_argument("--password", default="")
    ac.add_argument("--name", default="")
    ac.set_defaults(func=cmd_admin_create_room)

    return p


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    # task artifact name 默认用文件名
    if args.cmd == "task" and args.task_cmd == "artifact" and not args.name:
        args.name = os.path.basename(args.file)
    args.func(args)


if __name__ == "__main__":
    main()
