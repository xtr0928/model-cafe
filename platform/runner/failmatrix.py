#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""失败矩阵（契约第 7 节）。

失败矩阵是一张表：失败类别 → {动作, 可重试, 留痕, 事件类型, 终态}。
不允许「卡住不动」：每一种失败都要落到一个终态，或者落到一个写明了下一步的等待态。

本模块提供三样东西：

- FAILURE_MATRIX：契约 7.1 的那张表。**键名与取值照抄，不许改**；重试行按
  任务书补 max_retries（retry_once / kill_retry / cancel_retry 都是 1）。
- classify(category, detail)：把 PlatformError 的分类（ErrorCategory 的值）与上下文
  映射到表里的一行。**映射不到就落到 "unknown"**：动作 stop、终态 failed、
  不可重试、事件 failure.classified，返回里带 "unknown": True。
  **不允许吞掉任何失败。**
- describe(row)：给事件 payload 用的规范化字典，键固定为
  category、action、retryable、terminal、event、max_retries。

classify 的判定顺序（先命中先用）：

1. detail["failure"]（或 detail["failure_kind"]）显式给出的失败类别。
   显式给的类别不在表里 → 同样落到 unknown，不吞掉。
2. category 本身是表里的类别名（大小写与首尾空白不计）。
3. category 是超时一族的 ErrorCategory（timeout / cancelled / process_lost），
   且上下文说明阶段是握手还是一轮：握手 → handshake_timeout，一轮 → turn_timeout。
4. 都不命中 → unknown。

只按契约给得出的映射，不猜：像「工作区脏」「流程不合法」「只读违规」「mustFix
未闭环」这类失败，表里的类别名与 ErrorCategory 不同名，得由调用方在
detail["failure"] 里点名；点名不了就落 unknown，unknown 也照样落
failure.classified 事件并置终态 failed，不允许静默吞掉。

事件约定（重要）：每一次分类都要落一条 failure.classified 事件，payload 用
describe() 的结果再带上原始错误。**本模块只提供分类与描述，不写事件**：本模块不
依赖 EventStore，落事件由接线时做（契约 9.8；事件类型清单见契约第 10 节）。

只用标准库，零依赖。
"""

from __future__ import annotations

from collections.abc import Mapping

from core.errors import ErrorCategory, PlatformError

#: 终态取值：只允许这四个（failed / blocked / waiting_human / None）。
TERMINAL_VALUES = ("failed", "blocked", "waiting_human", None)

#: 映射不到时的类别名。
UNKNOWN_CATEGORY = "unknown"

#: 契约第 10 节的 M4 事件类型，加上 M3 已经在用的 preflight.blocked 与
#: artifact.rejected。矩阵里的事件必须落在这一集合里。
EVENT_TYPES = frozenset(
    {
        "readonly.snapshot.taken",
        "readonly.snapshot.compared",
        "readonly.violation",
        "readonly.mode_lock",
        "permission.denied",
        "mustfix.parsed",
        "mustfix.ids_generated",
        "mustfix.responded",
        "mustfix.verified",
        "mustfix.gate.passed",
        "mustfix.gate.blocked",
        "failure.classified",
        "run.rejected",
        "outbox.enqueued",
        "outbox.sent",
        "outbox.ack",
        "outbox.sync_unknown",
        "outbox.failed",
        "preflight.blocked",
        "artifact.rejected",
    }
)


class MatrixRow(dict):
    """失败矩阵的一行。

    内容与契约 7.1 的表逐字一致（dict 子类，与同内容的普通 dict 相等），
    类别名另存在属性 category 上，不占字典键：这样每行的键集合与契约表完全
    一致，而 describe() 仍能认出这一行属于哪一类。
    """

    __slots__ = ("category",)

    def __init__(self, category, mapping):
        super().__init__(mapping)
        self.category = category

    def copy(self):
        """复制一行，类别名一起带走（否则内容相同的行认不出是哪一类）。"""
        return MatrixRow(self.category, dict(self))

    def __copy__(self):
        return self.copy()

    def __repr__(self):  # pragma: no cover - 调试用
        return "MatrixRow(%r, %r)" % (self.category, dict(self))


#: 契约 7.1 的表：键名与取值照抄；重试行按 7.2 补 max_retries。
_TABLE = {
    "baseline_not_a_repo": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "workspace_dirty": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "flow_invalid": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "binding_missing_role": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "harness_missing": {
        "action": "reject",
        "retryable": False,
        "event": "preflight.blocked",
        "terminal": "blocked",
    },
    "preflight_blocked": {
        "action": "reject",
        "retryable": False,
        "event": "preflight.blocked",
        "terminal": "blocked",
    },
    "handshake_timeout": {
        "action": "kill_retry",
        "retryable": True,
        "event": "failure.classified",
        "terminal": None,
        "max_retries": 1,
    },
    "turn_timeout": {
        "action": "cancel_retry",
        "retryable": True,
        "event": "failure.classified",
        "terminal": None,
        "max_retries": 1,
    },
    "usage_limit": {
        "action": "stop",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "blocked",
    },
    "permission_denied": {
        "action": "fail_stage",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "failed",
    },
    "readonly_violation": {
        "action": "fail_stage",
        "retryable": False,
        "event": "readonly.violation",
        "terminal": "failed",
    },
    "artifact_schema": {
        "action": "retry_once",
        "retryable": True,
        "event": "artifact.rejected",
        "terminal": None,
        "max_retries": 1,
    },
    "mustfix_open": {
        "action": "block_gate",
        "retryable": False,
        "event": "mustfix.gate.blocked",
        "terminal": "blocked",
    },
    "sync_unknown": {
        "action": "hold",
        "retryable": False,
        "event": "outbox.sync_unknown",
        "terminal": None,
    },
    "human_not_decided": {
        "action": "wait",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "waiting_human",
    },
}

class FailureMatrix(dict):
    """失败矩阵本体。

    键集合与契约 7.1 的表完全一致：遍历、len、keys()、in、get() 都只看见契约里的
    15 个类别，一个不多一个不少。unknown 不是契约表里的一行，它只是兜底口径。

    唯一的便利口子：FAILURE_MATRIX["unknown"] 会返回兜底行（dict 的 __missing__），
    方便调用方直接查兜底口径而不用另外导入 UNKNOWN_ROW。其余不存在的键照旧
    抛 KeyError。
    """

    def __missing__(self, key):
        if key == UNKNOWN_CATEGORY:
            return UNKNOWN_ROW
        raise KeyError(key)


#: 失败矩阵：失败类别 → {动作, 可重试, 留痕, 事件类型, 终态}。
FAILURE_MATRIX = FailureMatrix(
    (name, MatrixRow(name, row)) for name, row in _TABLE.items()
)

#: 映射不到时用的行：停手、终态 failed、不可重试、事件 failure.classified。
UNKNOWN_ROW = MatrixRow(
    UNKNOWN_CATEGORY,
    {
        "action": "stop",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "failed",
    },
)

#: terminal 为 None 的行必须写明下一步动作，不允许卡住不动。
NEXT_ACTION = {
    "handshake_timeout": "杀掉会话进程并重试握手（上限 1 次）；超限转 failed 终态",
    "turn_timeout": "取消本轮并终止进程组后重试（上限 1 次）；超限转 failed 终态",
    "artifact_schema": "带错误信息重试一次（上限 1 次）；超限转 failed 终态",
    "sync_unknown": "保持挂起：先按契约 3.14 / 8.4 read-back 对账，再决定重发；不盲重发",
}

#: 超时一族的 ErrorCategory：靠上下文区分握手超时与一轮超时。
TIMEOUT_CATEGORIES = frozenset(
    {
        ErrorCategory.TIMEOUT.value,
        ErrorCategory.CANCELLED.value,
        ErrorCategory.PROCESS_LOST.value,
    }
)

#: 超时一族的默认行（上下文明说阶段时改判）。
TIMEOUT_DEFAULTS = {
    ErrorCategory.TIMEOUT.value: "turn_timeout",
    ErrorCategory.CANCELLED.value: "turn_timeout",
    ErrorCategory.PROCESS_LOST.value: "handshake_timeout",
}

#: 上下文里说明阶段的键。
_SCOPE_KEYS = ("scope", "phase", "context", "stage")

#: 参与内容反查的矩阵字段。
_FIELDS = ("action", "retryable", "event", "terminal", "max_retries")


def _category_name(category) -> str:
    """把 category 归一成小写字符串。ErrorCategory 取它的 value。"""
    if isinstance(category, ErrorCategory):
        return category.value
    if isinstance(category, str):
        return category.strip().lower()
    value = getattr(category, "value", None)
    if isinstance(value, str):
        return value.strip().lower()
    return str(category).strip().lower()


def _scope_of(context) -> str:
    """从上下文里读出阶段：handshake / turn / 空字符串。"""
    for key in _SCOPE_KEYS:
        value = context.get(key)
        if not isinstance(value, str):
            continue
        lowered = value.strip().lower()
        if "handshake" in lowered:
            return "handshake"
        if "turn" in lowered:
            return "turn"
    return ""


def _match_category(source) -> str | None:
    """用行内容反查类别名。

    只有内容完全相同才算命中。契约表里几行内容相同（例如四个 reject），
    这种情况下按表序取第一个——调用方最好直接传带 category 的行。
    """
    probe = {key: source[key] for key in _FIELDS if key in source}
    if not probe:
        return None
    hits = [
        name
        for name, entry in FAILURE_MATRIX.items()
        if {key: entry[key] for key in _FIELDS if key in entry} == probe
    ]
    return hits[0] if hits else None


def classify(category, detail=None) -> dict:
    """把错误分类与上下文映射到失败矩阵的一行。

    category：ErrorCategory 的值（也接受 ErrorCategory 本身、PlatformError
    实例）、表里的类别名，或任何字符串。
    detail：上下文字典。认识的键：
      - "failure" / "failure_kind"：显式的失败类别名；不在表里 → unknown。
      - "scope" / "phase" / "context" / "stage"：阶段名，含 handshake 或 turn
        时，超时一族分别归 handshake_timeout 与 turn_timeout。
      - "attempt"：第几次尝试（从 1 起）。超过该行的 max_retries 就不再重试，
        直接进 failed 终态。

    返回固定键：category、action、retryable、event、terminal、max_retries、
    unknown、next_action。映射不到时 category 为 "unknown"、unknown 为 True，
    动作 stop、终态 failed、不可重试、事件 failure.classified。
    **不允许吞掉任何失败。**
    """
    context = {}

    if isinstance(category, PlatformError):
        err = category
        details = err.details if isinstance(err.details, Mapping) else {}
        context.update(details)
        category = err.category
    if isinstance(detail, Mapping):
        context.update(detail)

    name = _category_name(category)
    explicit = context.get("failure")
    if explicit is None:
        explicit = context.get("failure_kind")

    if isinstance(explicit, str) and explicit.strip():
        target = explicit.strip().lower()
        if target in FAILURE_MATRIX:
            unknown = False
        else:
            target = UNKNOWN_CATEGORY
            unknown = True
    elif name in FAILURE_MATRIX:
        target = name
        unknown = False
    elif name in TIMEOUT_CATEGORIES:
        scope = _scope_of(context)
        if scope == "handshake":
            target = "handshake_timeout"
        elif scope == "turn":
            target = "turn_timeout"
        else:
            target = TIMEOUT_DEFAULTS[name]
        unknown = False
    else:
        target = UNKNOWN_CATEGORY
        unknown = True

    entry = FAILURE_MATRIX.get(target, UNKNOWN_ROW)

    action = entry["action"]
    retryable = bool(entry["retryable"])
    terminal = entry["terminal"]
    max_retries = entry.get("max_retries")

    attempt = context.get("attempt")
    if (
        max_retries is not None
        and isinstance(attempt, int)
        and not isinstance(attempt, bool)
        and attempt > max_retries
    ):
        # 重试用完了：不再重试，直接进 failed 终态（不允许卡住不动）。
        action = "stop"
        retryable = False
        terminal = "failed"

    return {
        "category": target,
        "action": action,
        "retryable": retryable,
        "event": entry["event"],
        "terminal": terminal,
        "max_retries": max_retries,
        "unknown": unknown,
        "next_action": NEXT_ACTION.get(target),
    }


def describe(row, *, category=None) -> dict:
    """给事件 payload 用的规范化字典。

    键固定为：category、action、retryable、terminal、event、max_retries。
    row 是 unknown 时额外带一个 unknown: True 标记（见下面）。

    row 可以是：
      - FAILURE_MATRIX 里的原始行（MatrixRow，带 category 属性）；
      - classify() 的返回值（带 category 的扁平字典）；
      - 一个类别名字符串。

    category 关键字是显式覆盖，优先于 row 自带的 category。

    认不出类别时按 unknown 处理，但行里已给的字段照样带出去，不吞掉信息。

    **unknown 标记不许丢**：行里带了 unknown 标记，或这一行本身就归到 unknown，
    返回的字典里必须留 unknown: True。否则 T5 拿 describe(classify(...)) 拼
    failure.classified 事件时，映射不到的失败就在 payload 里消失了，等于静默
    吞掉（契约 7.2 与硬约束第 13 条「不允许静默降级」）。
    """
    source = {}
    name = None

    if isinstance(row, str):
        name = row.strip().lower()
    elif isinstance(row, Mapping):
        source = dict(row)
        raw = source.get("category")
        if isinstance(raw, str) and raw.strip():
            name = raw.strip().lower()
        else:
            attr = getattr(row, "category", None)
            if isinstance(attr, str) and attr.strip():
                name = attr.strip().lower()
            else:
                name = _match_category(source)

    if isinstance(category, str) and category.strip():
        # 显式指定的 category 优先于 row 自带的。
        name = category.strip().lower()

    if not isinstance(name, str) or name not in FAILURE_MATRIX:
        entry = UNKNOWN_ROW
        name = UNKNOWN_CATEGORY
    else:
        entry = FAILURE_MATRIX[name]

    described = {
        "category": name,
        "action": source.get("action", entry["action"]),
        "retryable": bool(source.get("retryable", entry["retryable"])),
        "terminal": source.get("terminal", entry["terminal"]),
        "event": source.get("event", entry["event"]),
        "max_retries": source.get("max_retries", entry.get("max_retries")),
    }

    # 映射不到的失败必须显式留在 payload 里：行上带了标记就带着，
    # 这一行归到 unknown 也得带上。
    if source.get("unknown") is True or name == UNKNOWN_CATEGORY:
        described["unknown"] = True

    return described


def validate() -> dict:
    """自检这张表：不许有卡住不动的行，不许有非法终态，不许没有事件。

    返回 {"ok": bool, "problems": [...]}。
    """
    problems = []

    for name, entry in FAILURE_MATRIX.items():
        for field in ("action", "retryable", "event", "terminal"):
            if field not in entry:
                problems.append("%s 缺字段 %s" % (name, field))
        terminal = entry.get("terminal")
        if terminal not in TERMINAL_VALUES:
            problems.append("%s 的 terminal 非法：%r" % (name, terminal))
        if entry.get("retryable") and not entry.get("max_retries"):
            problems.append("%s 可重试但没有 max_retries" % (name,))
        if terminal is None and not NEXT_ACTION.get(name):
            problems.append("%s 没有终态也没有写明下一步动作" % (name,))
        event = entry.get("event")
        if not isinstance(event, str) or not event:
            problems.append("%s 没有事件类型" % (name,))
        elif event not in EVENT_TYPES:
            problems.append("%s 的事件类型不在契约第 10 节清单里：%s" % (name, event))

    if UNKNOWN_ROW["action"] != "stop":
        problems.append("unknown 行的动作不是 stop")
    if UNKNOWN_ROW["retryable"] is not False:
        problems.append("unknown 行不是不可重试")
    if UNKNOWN_ROW["terminal"] != "failed":
        problems.append("unknown 行的终态不是 failed")
    if UNKNOWN_ROW["event"] != "failure.classified":
        problems.append("unknown 行的事件不是 failure.classified")

    return {"ok": not problems, "problems": problems}
