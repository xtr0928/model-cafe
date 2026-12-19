#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四道闸的探针：实跑一次，收集证据（M7 T2，契约第 4 节）。

    probe(harness, provider, *, profiles_dir, data_dir, out_dir, timeout_s=600)

产物：

    - 证据表：<out_dir>/<harness>-<provider>-probe.json
    - 事件：provider.gate.checked（payload：harness、provider、model、gates、
      missing、passed、evidence_path）

四道闸可以在同一轮里一起采（省额度），但**判定是分开算的**：
gates.judge 只看证据表里各道闸自己的字段，不许互相顶替。

**探针默认不写 platform/profiles/providers/**：只有显式传 write_profile=True
且四道闸全过时，才把 apply_to_profile 的结果写进
<profiles_dir>/providers/<harness>/<provider>.json。缺任何一项就只留证据与事件。

只用 Python 3.13 标准库，零依赖。
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from copy import deepcopy
from datetime import datetime
from pathlib import Path

# 导入约定：platform/ 放进 sys.path 后按 core.events / host.acp 导入。
# 把 platform/ 补进 sys.path，保证本文件被单独导入时也能找到这些模块。
_HERE = Path(__file__).resolve().parent
_PLATFORM_DIR = str(_HERE.parent)
if _PLATFORM_DIR not in sys.path:
    sys.path.insert(0, _PLATFORM_DIR)

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects import DIALECT_NAMES, get_dialect  # noqa: E402
from providers.gates import GATE_NAMES, apply_to_profile, judge  # noqa: E402
from providers.profiles import provider_profile_path  # noqa: E402
from runner.readonly import readonly_policy  # noqa: E402

__all__ = [
    "probe",
    "evidence_file_path",
    "collect_updates",
    "tool_calls_evidence",
    "streaming_evidence",
    "context_params_evidence",
    "min_e2e_evidence",
    "build_provider_profile",
]

#: 事件类型（契约第 7 节的封闭清单）。
EVENT_TYPE = "provider.gate.checked"

#: 提交工具名与说明（与 runner 一致，权限裁决按 title 精确匹配放行）。
SUBMIT_TOOL_NAME = "submit_artifact"
SUBMIT_TOOL_DESCRIPTION = "把本阶段的产物提交给平台，只有调用这个工具才算交付。"

#: 提交服务器（平台自带的零依赖 MCP stdio server）。
SUBMIT_SERVER = Path(_PLATFORM_DIR) / "mcp" / "submit_server.py"

#: 产物文件名（落在探针自己的临时落盘目录里）。
ARTIFACT_NAME = "probe-artifact.json"

#: 给模型读的小文件内容（只读探针用）。
PROBE_INPUT_TEXT = """probe input line 1
probe input line 2
probe input line 3
"""

#: 探针提示词：只读，唯一的写动作是调用平台的提交工具。
PROBE_PROMPT_TEMPLATE = """只读探针任务，请严格照做：
1. 用只读方式读取文件 %s，把内容读出来。
2. 调用 %s 工具，把这个文件的正文原样作为参数 artifact（字符串）提交。
3. 用一句话说明这个文件里有几行，然后结束本轮。
不要修改任何文件，不要执行写操作，不要联网。"""


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------


def _now_iso() -> str:
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def _is_int(value) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _write_json(path, payload) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return path


def evidence_file_path(out_dir, harness, provider) -> Path:
    """证据文件路径：<out_dir>/<harness>-<provider>-probe.json。"""
    return Path(out_dir) / ("%s-%s-probe.json" % (harness, provider))


def _relative_or_absolute(path) -> str:
    """能相对就相对写进事件，绝对路径兜底。"""
    path = Path(path)
    try:
        return str(path.relative_to(Path.cwd()))
    except ValueError:
        return str(path)


# --------------------------------------------------------------------------
# 档案与 provider 信息
# --------------------------------------------------------------------------


def _load_harness_profile(harness, profiles_dir):
    """读 harness 的默认能力档案；没有就返回 None。"""
    path = Path(profiles_dir).expanduser() / ("%s.json" % harness)
    if not path.is_file():
        return None
    try:
        with open(path, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _find_provider_entry(harness_profile, provider):
    """从 harness 档案的 providers 列表里找这个 provider。"""
    if not isinstance(harness_profile, dict):
        return None
    entries = harness_profile.get("providers")
    if not isinstance(entries, list):
        return None
    for item in entries:
        if isinstance(item, dict) and str(item.get("id") or "") == str(provider):
            return item
    return None


def _resolve_model(provider_entry, harness_profile) -> str:
    """目标模型名。找不到就是 "unknown"。"""
    if isinstance(provider_entry, dict):
        models = provider_entry.get("models")
        if isinstance(models, list):
            for item in models:
                if isinstance(item, str) and item.strip():
                    return item.strip()
                if isinstance(item, dict):
                    value = item.get("id") or item.get("name")
                    if isinstance(value, str) and value.strip():
                        return value.strip()
    if isinstance(harness_profile, dict):
        value = harness_profile.get("model")
        if isinstance(value, str) and value.strip():
            return value.strip()
    return "unknown"


def build_provider_profile(harness_profile, provider_entry, model) -> dict:
    """由 harness 档案与 provider 条目拼出 provider 档案的底稿。

    只带 provider 身份与模型，不带任何密钥值（api_key_env 只写变量名）。
    """
    profile = deepcopy(harness_profile) if isinstance(harness_profile, dict) else {}
    profile.pop("providers", None)
    entry = provider_entry if isinstance(provider_entry, dict) else {}
    env_name = entry.get("api_key_env")
    if not (isinstance(env_name, str) and env_name.strip()):
        env_name = "unknown"
    profile["provider"] = {
        "id": str(entry.get("id") or "unknown"),
        "label": str(entry.get("label") or entry.get("id") or "unknown"),
        "channel": str(entry.get("channel") or "unknown"),
        "base_url": entry.get("base_url"),
        "api_key_env": env_name,
    }
    profile["model"] = model
    return profile


# --------------------------------------------------------------------------
# 帧与证据
# --------------------------------------------------------------------------


def _read_frames(path):
    """读帧日志（JSONL）；坏行跳过。"""
    frames = []
    path = Path(path)
    if not path.is_file():
        return frames
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except ValueError:
                    continue
                if isinstance(record, dict):
                    frames.append(record)
    except OSError:
        return frames
    return frames


def collect_updates(frames) -> list:
    """从帧日志里抽出 session/update 的 update 对象，按到达顺序返回。"""
    updates = []
    for record in frames or []:
        if not isinstance(record, dict):
            continue
        if record.get("dir") not in (None, "in"):
            continue
        frame = record.get("frame")
        if not isinstance(frame, dict):
            continue
        if frame.get("method") != "session/update":
            continue
        params = frame.get("params")
        if not isinstance(params, dict):
            continue
        update = params.get("update")
        if isinstance(update, dict):
            updates.append(update)
    return updates


def tool_calls_evidence(updates) -> dict:
    """tool_calls 的证据：数 sessionUpdate == "tool_call" 的事件。

    只在文字里说"我会调用工具"不算——那种情况没有 tool_call 事件。
    """
    events = []
    for update in updates or []:
        if update.get("sessionUpdate") != "tool_call":
            continue
        events.append(
            {
                "toolCallId": update.get("toolCallId"),
                "title": update.get("title"),
                "kind": update.get("kind"),
                "status": update.get("status"),
            }
        )
    if not events:
        return {
            "status": "unknown",
            "reason": "帧里没有 sessionUpdate == tool_call 的事件",
        }
    return {"status": "succeeded", "tool_call_events": events}


def _chunk_records(updates):
    """挑出 agent_message_chunk：文本、seq、以及 seq 的来源。"""
    texts = []
    explicit = []
    for index, update in enumerate(updates or []):
        if update.get("sessionUpdate") != "agent_message_chunk":
            continue
        content = update.get("content")
        text = content.get("text") if isinstance(content, dict) else None
        texts.append(text if isinstance(text, str) else "")
        raw_seq = update.get("seq")
        explicit.append(raw_seq if _is_int(raw_seq) else None)
    if explicit and all(item is not None for item in explicit):
        return texts, list(explicit), "harness"
    # harness 没给 seq（或者只给了一部分）：用到达顺序当序号。
    return texts, [index + 1 for index in range(len(texts))], "arrival"


def streaming_evidence(updates, *, turn_status=None, turn_text=None) -> dict:
    """streaming 的证据：分片条数、seq、最终文本是否完整。"""
    texts, seqs, seq_source = _chunk_records(updates)
    chunks = len(texts)
    text = "".join(texts)
    if turn_status is not None and turn_status != "completed":
        return {
            "status": "unknown",
            "reason": "这一轮没有跑完（%s），流式证据不完整" % turn_status,
            "chunks": chunks,
            "final_text_complete": False,
            "seq": seqs,
            "seq_source": seq_source,
        }
    complete = bool(text)
    if complete and isinstance(turn_text, str):
        complete = turn_text == text
    return {
        "status": "succeeded",
        "chunks": chunks,
        "final_text_complete": complete,
        "seq": seqs,
        "seq_source": seq_source,
        "text_len": len(text),
        "turn_text_len": len(turn_text) if isinstance(turn_text, str) else None,
    }


def _models_from_config_options(config_options) -> list:
    """从握手返回的 configOptions 里找模型清单。

    实测形状（Kimi 2.10.0，tests/probes/logs/m7/kimi-moonshot-probe.json）：

        {"type": "select", "id": "model", "name": "Model", "category": "model",
         "currentValue": "kimi-code/k3.1-pro",
         "options": [{"value": "kimi-code/k3", "name": "K3"}, ...]}

    只有 id／name／key／category 里带 "model" 的条目才算模型清单；
    值取 value／currentValue／current／default，外加 options 里每一项的 value。
    """
    if isinstance(config_options, list):
        items = config_options
    elif isinstance(config_options, dict):
        items = list(config_options.values())
    else:
        items = []
    models = []
    for item in items:
        if not isinstance(item, dict):
            continue
        idents = [item.get("id"), item.get("name"), item.get("key"), item.get("category")]
        if not any(
            isinstance(text, str) and "model" in text.lower() for text in idents
        ):
            continue
        value = (
            item.get("value")
            or item.get("currentValue")
            or item.get("current")
            or item.get("default")
        )
        if isinstance(value, str) and value.strip():
            models.append(value.strip())
        options = item.get("options")
        if isinstance(options, list):
            for option in options:
                if isinstance(option, str) and option.strip():
                    models.append(option.strip())
                elif isinstance(option, dict):
                    inner = option.get("value") or option.get("id")
                    if isinstance(inner, str) and inner.strip():
                        models.append(inner.strip())
    return models


#: 「实际生效值没测过」的哨兵：区分「没测」（维持现有口径）与「测了但没生效」。
_UNSET = object()


def context_params_evidence(session_result, *, model, provider_models=None, model_applied=_UNSET) -> dict:
    """context_params 的证据：握手拿到的 configOptions 与模型清单。

    模型清单**只认 configOptions**。档案自己声明的模型（provider_models）
    不是证据：拿它去凑 model_listed 就是自证，违反契约第 4 节的保守原则
    （证不出来就是证不出来，判缺）。

    所以：
        - configOptions 里有模型清单 -> models_source = "config_options"，
          model_listed 只看档案 model 在不在这个清单里；
        - configOptions 里一个模型都解析不出来 -> models_source = "none"，
          model_listed 一律是 False；provider_models 只作为"档案声明了什么"
          记在 provider_profile_models 里，不参与判定。
    """
    result = session_result if isinstance(session_result, dict) else {}
    config_options = result.get("configOptions")
    if config_options is None:
        config_options = []
    models = sorted(set(_models_from_config_options(config_options)))
    has_config = hasattr(config_options, "__len__") and len(config_options) > 0
    accepted = bool(result.get("sessionId")) and has_config
    evidence = {
        "status": "succeeded",
        # accepted 只证明"握手成功且 configOptions 存在"，没证明"上下文窗口与
        # 推理参数被接受"（Kimi 的 session/new 未实测支持带参数）。口径写在这
        # 里，免得下游把它当成更强的结论。
        "accepted": accepted,
        "accepted_basis": (
            "session/new 返回 sessionId 且 configOptions 非空"
            "（只证明 configOptions 存在，没证明上下文参数被接受）"
        ),
        "config_options": config_options,
        "config_options_count": len(config_options) if has_config else 0,
        "models": models,
        "models_source": "config_options" if models else "none",
        "model": model,
        "model_listed": bool(model) and model != "unknown" and model in models,
        "session_id": result.get("sessionId"),
    }
    # M7-T6（加法）：请求的模型与实际生效的模型。
    # **只有真的测过实际生效值时才写这两个字段**（model_applied 传 None 表示
    # 「测了但没生效」，不传表示没测过）。没测过时判定维持现有口径，
    # 不许拿请求值冒充实际生效值。
    if model_applied is not _UNSET:
        requested = model.strip() if isinstance(model, str) and model.strip() else None
        applied = (
            model_applied.strip()
            if isinstance(model_applied, str) and model_applied.strip()
            else None
        )
        evidence["model_requested"] = requested
        evidence["model_applied"] = applied
        evidence["applied_ok"] = bool(requested) and bool(applied) and requested == applied
    if not models:
        # 清单证不出来：档案声明的模型只作记录，不许拿去把 model_listed 变成真。
        declared = [
            item.strip()
            for item in (provider_models or [])
            if isinstance(item, str) and item.strip()
        ]
        if declared:
            evidence["provider_profile_models"] = sorted(set(declared))
    return evidence


def min_e2e_evidence(artifact_path, *, turn_status=None) -> dict:
    """min_e2e 的证据：产物落盘并登记 sha256 与字节数。"""
    if turn_status is not None and turn_status != "completed":
        return {
            "status": "unknown",
            "reason": "这一轮没有跑完（%s），端到端没验成" % turn_status,
        }
    path = Path(artifact_path) if artifact_path else None
    if path is None or not path.is_file():
        return {
            "status": "unknown",
            "reason": "提交工具没有产出文件",
        }
    try:
        blob = path.read_bytes()
    except OSError as exc:
        return {"status": "unknown", "reason": "产物读不了：%s" % exc}
    return {
        "status": "succeeded",
        "artifact_sha256": hashlib.sha256(blob).hexdigest(),
        "artifact_bytes": len(blob),
        "artifact_path": str(path),
    }


# --------------------------------------------------------------------------
# 实跑
# --------------------------------------------------------------------------


def _stage_spec() -> dict:
    """探针用的阶段规格：只暴露平台的提交工具。"""
    schema = {
        "$schema": "http://json-schema.org/draft-07/schema#",
        "type": "object",
        "required": ["artifact"],
        "properties": {"artifact": {"type": "string", "minLength": 1}},
        "additionalProperties": False,
    }
    return {
        "server_name": "cafe-submit",
        "tools": [
            {
                "name": SUBMIT_TOOL_NAME,
                "description": SUBMIT_TOOL_DESCRIPTION,
                "inputSchema": schema,
                "writes": {"artifact": ARTIFACT_NAME},
            }
        ],
    }


def _resolve_dialect(harness, harness_profile):
    """挑 dialect：档案里写了就用它，否则按 harness 名，再兜底 kimi。"""
    name = None
    if isinstance(harness_profile, dict):
        name = harness_profile.get("dialect")
    if not (isinstance(name, str) and name.strip()):
        name = harness
    key = str(name).strip().lower()
    if key not in DIALECT_NAMES:
        key = "kimi"
    try:
        return get_dialect(key)
    except KeyError:
        return get_dialect("kimi")


def _probe_env(provider_entry, data_dir) -> dict:
    """会话环境变量。

    密钥只从环境变量名取（api_key_env），**值不进日志、不进证据**。
    """
    env = dict(os.environ)
    env.setdefault("CAFE_DATA_DIR", str(data_dir))
    if isinstance(provider_entry, dict):
        name = provider_entry.get("api_key_env")
        if isinstance(name, str) and name.strip():
            key = name.strip()
            if key in os.environ:
                env[key] = os.environ[key]
    return env


def _run_session(
    *,
    harness,
    provider,
    harness_profile,
    provider_entry,
    model,
    data_dir,
    store,
    run_id,
    attempt_id,
    timeout_s,
):
    """起一轮会话，采四道闸的证据。

    返回 {"evidence": {...}, "error": str | None}。任何一道没跑成就在
    evidence 里写 {"status": "unknown", "reason": ...}，不编数字。
    """
    scratch = Path(data_dir) / "probe" / str(harness) / str(provider)
    workspace = scratch / "workspace"
    out_area = scratch / "out"
    log_dir = scratch / "mcp-logs"
    for directory in (workspace, out_area, log_dir):
        directory.mkdir(parents=True, exist_ok=True)

    input_path = workspace / "probe-input.txt"
    input_path.write_text(PROBE_INPUT_TEXT, encoding="utf-8")
    spec_path = _write_json(scratch / "stage-spec.json", _stage_spec())

    command = harness_profile.get("command")
    if not (isinstance(command, list) and command):
        reason = "能力档案里没有 command，起不了会话"
        return {
            "evidence": {
                name: {"status": "unknown", "reason": reason} for name in GATE_NAMES
            },
            "error": reason,
        }

    mcp_server = {
        "name": "cafe-submit",
        "command": sys.executable,
        "args": [str(SUBMIT_SERVER)],
        "env": {
            "CAFE_MCP_STAGE_SPEC": str(spec_path),
            "CAFE_MCP_OUT_DIR": str(out_area),
            "CAFE_MCP_LOG_DIR": str(log_dir),
        },
    }

    dialect = _resolve_dialect(harness, harness_profile)
    # M7-T6：档案里的模型要真的应用到会话上。设不上就是这次探针失败，
    # 不许拿 harness 的默认模型顶替（不许静默降级）。
    requested_model = (
        model.strip()
        if isinstance(model, str) and model.strip() and model.strip() != "unknown"
        else None
    )
    session = AcpSession(
        harness=harness,
        argv=list(command),
        cwd=str(workspace),
        env=_probe_env(provider_entry, data_dir),
        dialect=dialect,
        permission_policy=readonly_policy,
        events=store,
        run_id=run_id,
        stage_id=None,
        attempt_id=attempt_id,
        agent_id="m7-probe",
        mcp_servers=[mcp_server],
        timeouts={
            "prompt": float(timeout_s),
            "total_timeout": float(timeout_s) + 120.0,
        },
        model=requested_model,
    )

    error = None
    turn = None
    # 实际生效的模型：_UNSET = 没测过；None = 测了但没生效；字符串 = 生效值。
    model_applied = _UNSET
    try:
        session.start()
        if requested_model:
            observed = getattr(session, "model_applied", None)
            model_applied = (
                observed
                if isinstance(observed, str) and observed.strip()
                else None
            )
        prompt = PROBE_PROMPT_TEMPLATE % (input_path, SUBMIT_TOOL_NAME)
        turn = session.prompt(prompt)
    except PlatformError as exc:
        error = "%s: %s" % (exc.category, exc.message)
        if requested_model:
            # 模型没设上去（或没设成）：如实记「没生效」，不许当成通过。
            model_applied = None
    except Exception as exc:  # noqa: BLE001 - 探针不许把异常甩给调用方
        error = "%s: %s" % (type(exc).__name__, exc)
    finally:
        try:
            session.close()
        except Exception:
            pass

    frames = _read_frames(session.frames_path())
    updates = collect_updates(frames)
    turn_status = getattr(turn, "status", None)
    turn_text = getattr(turn, "text", None)

    evidence = {
        "tool_calls": tool_calls_evidence(updates),
        "streaming": streaming_evidence(
            updates, turn_status=turn_status, turn_text=turn_text
        ),
        "context_params": context_params_evidence(
            getattr(session, "session_result", None),
            model=model,
            provider_models=(provider_entry or {}).get("models")
            if isinstance(provider_entry, dict)
            else None,
            model_applied=model_applied,
        ),
        "min_e2e": min_e2e_evidence(
            out_area / ARTIFACT_NAME, turn_status=turn_status
        ),
    }
    # 会话中途失败时，采集到的证据原样保留（不编数字，也不抹掉已经拿到的
    # 事实）；判定由 gates.judge 保守收口：证据不齐就是缺。
    return {"evidence": evidence, "error": error}


def probe(
    harness,
    provider,
    *,
    profiles_dir,
    data_dir,
    out_dir,
    timeout_s=600,
    write_profile=False,
) -> dict:
    """实跑四道闸，收集证据，落事件。

    参数：
        harness / provider   要验的 harness 与 provider
        profiles_dir         能力档案目录（<profiles_dir>/<harness>.json）
        data_dir             事件库与探针临时区（必须是临时目录）
        out_dir              证据落盘目录
        timeout_s            单轮超时
        write_profile        默认 False；只有显式为真且四道闸全过才写档案

    返回：
        {"harness", "provider", "model", "evidence", "verdict", "passed",
         "missing", "evidence_path", "profile_path", "profile_written"}
    """
    profiles_dir = Path(profiles_dir).expanduser()
    data_dir = Path(data_dir).expanduser()
    out_dir = Path(out_dir).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    run_id = "probe-m7-%s-%s" % (harness, provider)
    attempt_id = "probe-%s-%s" % (harness, provider)
    evidence_path = evidence_file_path(out_dir, harness, provider)

    store = EventStore(data_dir)
    harness_profile = _load_harness_profile(harness, profiles_dir)
    provider_entry = _find_provider_entry(harness_profile, provider)
    model = _resolve_model(provider_entry, harness_profile)

    error = None
    if harness_profile is None:
        error = "没有 %s 的能力档案，起不了会话" % harness
        evidence = {
            name: {"status": "unknown", "reason": error} for name in GATE_NAMES
        }
    else:
        outcome = _run_session(
            harness=harness,
            provider=provider,
            harness_profile=harness_profile,
            provider_entry=provider_entry,
            model=model,
            data_dir=data_dir,
            store=store,
            run_id=run_id,
            attempt_id=attempt_id,
            timeout_s=timeout_s,
        )
        evidence = outcome["evidence"]
        error = outcome["error"]

    evidence_doc = {
        "harness": harness,
        "provider": provider,
        "model": model,
        "generated_at": _now_iso(),
        "error": error,
        "evidence": evidence,
    }
    verdict = judge(evidence)
    evidence_doc["verdict"] = verdict
    _write_json(evidence_path, evidence_doc)

    store.append(
        EVENT_TYPE,
        run_id=run_id,
        stage_id=None,
        attempt_id=attempt_id,
        agent_id="m7-probe",
        actor={"type": "platform", "id": "m7-probe"},
        payload={
            "harness": harness,
            "provider": provider,
            "model": model,
            "gates": verdict["gates"],
            "missing": verdict["missing"],
            "passed": verdict["passed"],
            "evidence_path": _relative_or_absolute(evidence_path),
        },
    )

    profile_path = None
    profile_written = False
    if write_profile and verdict["passed"]:
        base = build_provider_profile(harness_profile, provider_entry, model)
        updated = apply_to_profile(
            base,
            verdict,
            verified_by="m7-probe",
            now=_now_iso(),
        )
        profile_path = provider_profile_path(harness, provider, profiles_dir)
        _write_json(profile_path, updated)
        profile_written = True

    result = {
        "harness": harness,
        "provider": provider,
        "model": model,
        "evidence": evidence,
        "verdict": verdict,
        "passed": verdict["passed"],
        "missing": verdict["missing"],
        "evidence_path": str(evidence_path),
        "profile_path": str(profile_path) if profile_path is not None else None,
        "profile_written": profile_written,
    }
    store.close()
    return result
