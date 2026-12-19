#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""实测 Kimi 2.10.0 接受哪种 session/set_config_option 参数形状（只读实验）。

背景（2026-12-11 主会话核实）：platform/host/acp.py 里完全没有 model 这个词，
AcpSession 不接受模型参数，所以绑定里的 model 目前是装饰性的——平台设不了模型，
Kimi 跑的是它自己的默认模型。ACP 规范里模型选择是 category=model 的会话配置项，
客户端用 session/set_config_option 改。本脚本实测：
  1. Kimi 到底吃哪种参数形状（configId 还是 id、带不带 type）；
  2. 给一个清单里没有的值（kimi-k2）时，Kimi 是报错还是静默忽略；
  3. 改完之后 Kimi 有没有发 config_option_update 通知。

不改 platform/ 下任何文件；只起一个真实 Kimi 会话、发请求、记结果。
运行：python3 tests/probes/m7_config_option_probe.py
退出码：0 跑完（不论结论如何）；1 脚本自身抛错。
"""

import json
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects import get_dialect  # noqa: E402

SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")
METHOD = "session/set_config_option"
GOOD_VALUE = "kimi-code/k3"
BAD_VALUE = "kimi-k2"


def safe(text):
    return SECRET_RE.sub("***", str(text))


def clip(obj, limit=2000):
    text = safe(json.dumps(obj, ensure_ascii=False))
    return text if len(text) <= limit else text[:limit] + "…[截断]"


def model_option(config_options):
    """从 configOptions 里挑出模型那一项，没有就返回 None。"""
    if not isinstance(config_options, list):
        return None
    for item in config_options:
        if not isinstance(item, dict):
            continue
        if item.get("category") == "model" or item.get("id") == "model":
            return item
    return None


def summarize_result(result):
    """把一次响应压成可读的摘要：模型项的当前值与可选值。"""
    if not isinstance(result, dict):
        return {"shape": type(result).__name__, "raw": clip(result)}
    options = result.get("configOptions")
    if options is None:
        for key in ("config_options", "options"):
            if isinstance(result.get(key), list):
                options = result[key]
                break
    item = model_option(options)
    summary = {
        "keys": sorted(result.keys()),
        "config_options_count": len(options) if isinstance(options, list) else None,
        "model_current": item.get("currentValue") if isinstance(item, dict) else None,
        "model_values": [
            opt.get("value")
            for opt in (item.get("options") or [])
            if isinstance(opt, dict)
        ] if isinstance(item, dict) else None,
        "raw": clip(result),
    }
    return summary


def scan_frames(path):
    """在帧日志里找 config_option_update 通知（格式不敏感地递归找）。"""
    hits = []
    try:
        text = Path(path).read_text(encoding="utf-8")
    except OSError:
        return hits
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            frame = json.loads(line)
        except ValueError:
            continue
        stack = [frame]
        while stack:
            node = stack.pop()
            if isinstance(node, dict):
                if node.get("sessionUpdate") == "config_option_update":
                    item = model_option(node.get("configOptions"))
                    hits.append({
                        "model_current": item.get("currentValue") if isinstance(item, dict) else None,
                        "raw": clip(node, 800),
                    })
                stack.extend(node.values())
            elif isinstance(node, list):
                stack.extend(node)
    return hits


def main():
    profile_path = Path(ROOT) / "platform" / "profiles" / "kimi.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8"))
    command = profile.get("command")
    if not (isinstance(command, list) and command):
        print("档案里没有 command，起不了会话")
        return 1

    data_dir = tempfile.mkdtemp(prefix="m7-cfgopt-data-")
    workspace = Path(data_dir) / "workspace"
    workspace.mkdir(parents=True, exist_ok=True)

    env = dict(os.environ)
    env.setdefault("CAFE_DATA_DIR", data_dir)

    store = EventStore(data_dir)
    session = AcpSession(
        harness="kimi",
        argv=list(command),
        cwd=str(workspace),
        env=env,
        dialect=get_dialect("kimi"),
        events=store,
        run_id="probe-cfgopt-kimi",
        stage_id=None,
        attempt_id="probe-cfgopt-kimi",
        agent_id="m7-cfgopt-probe",
        mcp_servers=[],
        permission_policy=None,
        timeouts={"total_timeout": 300.0},
    )

    doc = {
        "harness": "kimi",
        "method": METHOD,
        "good_value": GOOD_VALUE,
        "bad_value": BAD_VALUE,
        "attempts": [],
        "error": None,
    }

    try:
        session.start()
        initial = getattr(session, "session_result", None) or {}
        initial_item = model_option(initial.get("configOptions"))
        doc["initial"] = {
            "session_id": initial.get("sessionId"),
            "config_options_count": len(initial.get("configOptions") or []),
            "model_current": initial_item.get("currentValue") if isinstance(initial_item, dict) else None,
            "model_values": [
                opt.get("value")
                for opt in (initial_item.get("options") or [])
                if isinstance(opt, dict)
            ] if isinstance(initial_item, dict) else None,
        }

        shapes = [
            ("A configId+type=select+value", {"configId": "model", "type": "select", "value": GOOD_VALUE}),
            ("B configId+value", {"configId": "model", "value": GOOD_VALUE}),
            ("C id+value", {"id": "model", "value": GOOD_VALUE}),
            ("D configId+type=id+value", {"configId": "model", "type": "id", "value": GOOD_VALUE}),
        ]

        first_ok_label = None
        first_ok_params = None
        for label, extra in shapes:
            params = dict({"sessionId": session.session_id}, **extra)
            record = {"label": label, "params": params}
            try:
                result = session._request(METHOD, params, timeout=30.0)
                record["ok"] = True
                record["result"] = summarize_result(result)
                if first_ok_label is None:
                    first_ok_label = label
                    first_ok_params = dict(extra)
            except PlatformError as exc:
                record["ok"] = False
                record["error"] = {"category": str(exc.category), "message": safe(exc.message),
                                   "details": clip(exc.to_dict(), 800)}
            except Exception as exc:  # noqa: BLE001
                record["ok"] = False
                record["error"] = {"category": type(exc).__name__, "message": safe(exc)}
            doc["attempts"].append(record)

        doc["first_ok_label"] = first_ok_label

        if first_ok_params is not None:
            bad = dict(first_ok_params)
            bad["value"] = BAD_VALUE
            params = dict({"sessionId": session.session_id}, **bad)
            record = {"label": "坏值（清单里没有的模型）", "params": params}
            try:
                result = session._request(METHOD, params, timeout=30.0)
                record["ok"] = True
                record["result"] = summarize_result(result)
            except PlatformError as exc:
                record["ok"] = False
                record["error"] = {"category": str(exc.category), "message": safe(exc.message),
                                   "details": clip(exc.to_dict(), 800)}
            except Exception as exc:  # noqa: BLE001
                record["ok"] = False
                record["error"] = {"category": type(exc).__name__, "message": safe(exc)}
            doc["attempts"].append(record)
    except PlatformError as exc:
        doc["error"] = "%s: %s" % (exc.category, safe(exc.message))
    except Exception as exc:  # noqa: BLE001
        doc["error"] = "%s: %s" % (type(exc).__name__, safe(exc))
    finally:
        try:
            frames_path = session.frames_path()
        except Exception:
            frames_path = None
        try:
            session.close()
        except Exception:
            pass

    if frames_path is not None:
        doc["config_option_updates"] = scan_frames(frames_path)

    out_dir = Path(ROOT) / "tests" / "probes" / "logs" / "m7"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "kimi-config-option-probe.json"
    out_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print("初始模型：%s" % safe((doc.get("initial") or {}).get("model_current")))
    print("初始可选：%r" % ((doc.get("initial") or {}).get("model_values"),))
    print("第一个成功的形状：%s" % doc.get("first_ok_label"))
    for record in doc["attempts"]:
        if record.get("ok"):
            got = (record.get("result") or {}).get("model_current")
            print("  [%s] ok=True 模型当前值=%s" % (record["label"], safe(got)))
        else:
            err = record.get("error") or {}
            print("  [%s] ok=False %s: %s" % (record["label"], err.get("category"), safe(err.get("message"))))
    print("config_option_update 通知条数：%d" % len(doc.get("config_option_updates") or []))
    print("error=%s" % doc.get("error"))
    print("证据：%s" % out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
