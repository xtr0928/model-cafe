#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""四道闸的判定（M7 T2，契约第 4 节）。

本模块**只判定，不起进程**：给一份探针产出的证据表，判过没过、缺哪几项。
实跑在 providers/probe.py 里。

四道闸与判定口径（契约第 4 节，硬约束 30）：

    tool_calls     真的出现过工具调用事件，每条都有 toolCallId 与 title
    streaming      session/update 分片多于一块、最终文本完整、seq 递增
    context_params 握手拿到 configOptions、参数被接受、模型在清单里
    min_e2e        一轮跑完并落盘产物，sha256 是 64 位十六进制、字节数大于 0

**保守原则**：证据字段缺失、类型不对，或是"未跑"（None／"unknown"／"skipped"），
一律判缺；只有四项全过 passed 才是真。判定不抛异常。

**不许用"模型回答 ok"代替证据**：每一条判定都只看探针写进证据表里的
结构化字段，模型说什么不算数。

只用 Python 3.13 标准库，零依赖。
"""

from __future__ import annotations

import re
from copy import deepcopy

__all__ = [
    "GATE_NAMES",
    "judge",
    "apply_to_profile",
]

#: 四道闸。顺序即 missing 的返回顺序。
GATE_NAMES = ("tool_calls", "streaming", "context_params", "min_e2e")

#: "未跑"的几种写法（保守原则：出现这些一律判缺）。
_NOT_RUN = (None, "unknown", "skipped", "not_run", "not-run", "failed", "error")

#: sha256 的形状：64 位十六进制。
_SHA256_RE = re.compile(r"^[0-9a-fA-F]{64}$")

#: 密钥样式。档案里不许出现密钥值（硬约束 28）。
_SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*"),
)

#: 脱敏后的占位。
REDACTED = "***"


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------


def _is_not_run(value) -> bool:
    """这个值是不是"未跑"。"""
    if value is None:
        return True
    if isinstance(value, str):
        return value.strip().lower() in ("unknown", "skipped", "not_run", "not-run", "")
    return False


#: 证据段里 status 取这些值时算"跑成了"。
_STATUS_OK = ("succeeded", "ok", "passed", "completed", "success")


def _status_problem(section):
    """证据段的 status 有没有妨碍。

    status 缺省不算妨碍（任务书只对 min_e2e 明确要求 status == "succeeded"）；
    status 写了但不是"跑成了"那些值（"unknown"／"skipped" 等），就是没跑成。

    返回 (有没有妨碍, 原因)。
    """
    if "status" not in section:
        return False, ""
    value = section.get("status")
    if isinstance(value, str) and value.strip().lower() in _STATUS_OK:
        return False, ""
    return True, "未跑（status=%r）" % (value,)


def _section(evidence, name):
    """取某一道闸的证据段；不是字典就是 None。"""
    if not isinstance(evidence, dict):
        return None
    value = evidence.get(name)
    return value if isinstance(value, dict) else None


def _nonempty(value) -> bool:
    """非空容器／非空字符串。"""
    if isinstance(value, (list, tuple, set, dict, str, bytes)):
        return len(value) > 0
    return False


def _is_int(value) -> bool:
    """是整数（bool 不算）。"""
    return isinstance(value, int) and not isinstance(value, bool)


def _present(value) -> bool:
    """字段存在且有内容：不是 None，空字符串不算。"""
    if value is None:
        return False
    if isinstance(value, str):
        return bool(value.strip())
    return True


# --------------------------------------------------------------------------
# 四道闸的判定
# --------------------------------------------------------------------------


def _judge_tool_calls(section):
    """tool_calls：真的有工具调用事件，每条都有 toolCallId 与 title。

    只在文本里说"我会调用工具"不算——那种情况根本没有 tool_call 事件。
    """
    if section is None:
        return False, "没有 tool_calls 证据段"
    problem, reason = _status_problem(section)
    if problem:
        return False, reason
    events = section.get("tool_call_events")
    if not isinstance(events, list):
        return False, "tool_call_events 不是列表"
    if not events:
        return False, "没有工具调用事件（只有文字说明不算）"
    for index, item in enumerate(events):
        if not isinstance(item, dict):
            return False, "第 %d 条工具调用事件不是对象" % (index,)
        if not _present(item.get("toolCallId")):
            return False, "第 %d 条工具调用事件缺 toolCallId" % (index,)
        if not _present(item.get("title")):
            return False, "第 %d 条工具调用事件缺 title" % (index,)
    return True, "工具调用事件 %d 条，字段齐全" % (len(events),)


#: streaming 的 seq 列表可能叫这些名字（探针写的是 "seq"）。
_SEQ_KEYS = ("seq", "seqs", "chunk_seq", "chunk_seqs", "sequence", "seq_list")


def _seq_list(section):
    """取 seq 列表；没有就返回 None。"""
    for key in _SEQ_KEYS:
        if key in section:
            value = section[key]
            return value if isinstance(value, list) else None
    return None


def _judge_streaming(section):
    """streaming：分片多于一块、最终文本完整、seq 递增。

    seq 列表在就用它判递增；探针没写 seq 列表时退回 "seq_monotonic" 标记，
    那个标记也必须是显式的 True 才算数。
    """
    if section is None:
        return False, "没有 streaming 证据段"
    problem, reason = _status_problem(section)
    if problem:
        return False, reason
    chunks = section.get("chunks")
    if not _is_int(chunks):
        return False, "chunks 不是整数（%r）" % (chunks,)
    if chunks <= 1:
        return False, "只有 %d 块分片，不算流式" % (chunks,)
    if section.get("final_text_complete") is not True:
        return False, "final_text_complete 不是显式 True（%r）" % (
            section.get("final_text_complete"),
        )
    seqs = _seq_list(section)
    if seqs is not None:
        if not seqs:
            return False, "seq 列表是空的"
        previous = None
        for index, value in enumerate(seqs):
            if not _is_int(value):
                return False, "第 %d 个 seq 不是整数（%r）" % (index, value)
            if previous is not None and value <= previous:
                return False, "seq 不是递增的（第 %d 个：%r 之后是 %r）" % (
                    index,
                    previous,
                    value,
                )
            previous = value
        return True, "分片 %d 块，最终文本完整，seq 递增" % (chunks,)
    if section.get("seq_monotonic") is not True:
        return False, "没有 seq 列表，seq_monotonic 也不是显式 True"
    return True, "分片 %d 块，最终文本完整，seq 单调（探针标记）" % (chunks,)


def _judge_context_params(section):
    """context_params：参数被接受、握手拿到 configOptions、模型在清单里。

    M7-T6（加法）：证据里带 model_requested／model_applied 时，
    还要「实际生效的模型等于请求的模型」才算过——声明值不算数。
    这两个字段缺省时**维持现有口径**（只看 model_listed）。
    """
    if section is None:
        return False, "没有 context_params 证据段"
    problem, reason = _status_problem(section)
    if problem:
        return False, reason
    if section.get("accepted") is not True:
        return False, "握手没有接受参数（accepted=%r）" % (section.get("accepted"),)
    if not _nonempty(section.get("config_options")):
        return False, "握手没有拿到 configOptions"
    if section.get("model_listed") is not True:
        return False, "模型不在清单里（model_listed=%r）" % (
            section.get("model_listed"),
        )
    ok, reason = _judge_applied_model(section)
    if not ok:
        return False, reason
    return True, "参数被接受，configOptions 非空，模型在清单里"


def _judge_applied_model(section):
    """M7-T6：请求的模型与实际生效的模型必须一致。

    两个字段都缺省 → 维持现有口径（通过，交给上面的判定）。
    缺一个、或者不相等 → 判缺（不许拿声明值冒充实际生效值）。
    applied_ok 存在时也必须是显式真值。
    """
    has_requested = "model_requested" in section
    has_applied = "model_applied" in section
    if not has_requested and not has_applied:
        return True, ""
    if not has_requested:
        return False, "证据里有 model_applied 但没有 model_requested（取不到请求值）"
    if not has_applied:
        return False, "证据里有 model_requested 但没有 model_applied（取不到实际生效值）"
    requested = section.get("model_requested")
    applied = section.get("model_applied")
    if not (isinstance(requested, str) and requested.strip()):
        return False, "model_requested 不是非空字符串（%r）" % (requested,)
    if not (isinstance(applied, str) and applied.strip()):
        return False, "model_applied 不是非空字符串（%r）" % (applied,)
    if applied.strip() != requested.strip():
        return False, "实际生效的模型与请求的不一致（%r != %r）" % (applied, requested)
    if "applied_ok" in section and section.get("applied_ok") is not True:
        return False, "applied_ok 不是显式 True（%r）" % (section.get("applied_ok"),)
    return True, ""


def _judge_min_e2e(section):
    """min_e2e：一轮跑完、产物 sha256 是 64 位十六进制、字节数大于 0。"""
    if section is None:
        return False, "没有 min_e2e 证据段"
    status = section.get("status")
    if _is_not_run(status):
        return False, "min_e2e 未跑（status=%r）" % (status,)
    if status != "succeeded":
        return False, "这一轮没有跑完（status=%r）" % (status,)
    digest = section.get("artifact_sha256")
    if not isinstance(digest, str) or not _SHA256_RE.match(digest):
        return False, "artifact_sha256 不是 64 位十六进制（%r）" % (digest,)
    size = section.get("artifact_bytes")
    if not _is_int(size):
        return False, "artifact_bytes 不是整数（%r）" % (size,)
    if size <= 0:
        return False, "artifact_bytes 不大于 0（%r）" % (size,)
    return True, "一轮跑完，产物 sha256 与字节数齐全"


_JUDGES = (
    ("tool_calls", _judge_tool_calls),
    ("streaming", _judge_streaming),
    ("context_params", _judge_context_params),
    ("min_e2e", _judge_min_e2e),
)


# --------------------------------------------------------------------------
# 对外接口
# --------------------------------------------------------------------------


def judge(evidence) -> dict:
    """判定一份证据表。

    返回：

        {"passed": bool,
         "gates": {闸名: {"ok": bool, "reason": str}},
         "missing": [缺项, ...]}   # 按 GATE_NAMES 顺序

    evidence 不是 dict 时返回四项全缺，不抛异常。
    """
    if not isinstance(evidence, dict):
        gates = {
            name: {"ok": False, "reason": "证据不是字典，四道闸全部判缺"}
            for name in GATE_NAMES
        }
        return {"passed": False, "gates": gates, "missing": list(GATE_NAMES)}

    gates = {}
    missing = []
    for name, checker in _JUDGES:
        ok, reason = checker(_section(evidence, name))
        gates[name] = {"ok": bool(ok), "reason": reason}
        if not ok:
            missing.append(name)
    return {"passed": not missing, "gates": gates, "missing": missing}


def _scrub_secrets(value):
    """把字符串里的密钥样式换成 ***（硬约束 28：档案里只许有环境变量名）。"""
    if isinstance(value, dict):
        return {key: _scrub_secrets(item) for key, item in value.items()}
    if isinstance(value, list):
        return [_scrub_secrets(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_scrub_secrets(item) for item in value)
    if isinstance(value, str):
        out = value
        for pattern in _SECRET_PATTERNS:
            out = pattern.sub(REDACTED, out)
        return out
    return value


def apply_to_profile(profile, verdict, *, verified_by, now) -> dict:
    """把判定结论写进档案，返回**新的** dict（不改传入对象）。

    写 verified（四道闸名 -> bool）、verified_at=now、verified_by=verified_by，
    其余原有字段原样保留。

    只有 verdict 里显式 ok 为真的闸才算过闸；verdict 缺项一律记 False
    （保守原则）。返回的档案里不许出现密钥值。
    """
    base = deepcopy(profile) if isinstance(profile, dict) else {}
    gates = verdict.get("gates") if isinstance(verdict, dict) else None
    verified = {}
    for name in GATE_NAMES:
        ok = False
        if isinstance(gates, dict):
            item = gates.get(name)
            if isinstance(item, dict):
                ok = item.get("ok") is True
        verified[name] = ok
    base["verified"] = verified
    base["verified_at"] = now
    base["verified_by"] = verified_by
    return _scrub_secrets(base)
