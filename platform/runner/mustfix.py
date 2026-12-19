#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mustFix 闭环（契约第 6 节；v6 第 5.4 节第 2 条）。

四个函数：
    parse_review(payload, *, stage_id) -> {"items": [...], "generated": [...], "errors": [...]}
    check_responses(review_items, responses) -> {"ok", "unanswered", "invalid", "errors"}
    check_verdicts(review_items, verdicts) -> {"ok", "open", "missing", "errors"}
    gate(review_items, responses, verdicts) -> {"ok", "open", "unanswered", "reason"}

规则（契约第 3 节第 9、10 条）：
- 评审产物的 mustFix 每条要有 id、location、problem、requirement；
- 缺 id 时平台生成 MF-<stage_id 末 6 位>-<n>（n 从 1 开始，按出现顺序），并放进 generated；
- 评审没给任何 mustFix 条目（空数组或没有 mustFix 字段）一律算错，
  不允许「没问题」这种无 id 结论通过；
- id 在整个评审产物里必须唯一，重复算错；
- 修复阶段逐条回应 {id, status: fixed|rejected, reason, evidence}，
  rejected 必须同时有 reason 与 evidence，缺一个算错；
- 回应里出现评审里没有的 id 算错；
- 验证阶段逐条判定 {id, verdict: closed|open}；
- 存在未回应或 open 的 id 时门禁拦下（ok 为 False）。

一切错误信息都带 id，方便定位。

只用标准库，零依赖。
"""

from __future__ import annotations

__all__ = [
    "MustFixError",
    "parse_review",
    "check_responses",
    "check_verdicts",
    "gate",
]

# 回应与判定的合法取值
RESPONSE_STATUSES = ("fixed", "rejected")
VERDICTS = ("closed", "open")

# 条目字段的别名。契约用 location/problem/requirement，
# 旧的 mustfix-review/v1 schema 用 title 表示问题。
_PROBLEM_KEYS = ("problem", "title", "issue", "description")
_LOCATION_KEYS = ("location", "file", "path")
_REQUIREMENT_KEYS = ("requirement", "required_change", "expectation")

# 生成的 id 前缀与 stage_id 末位数
ID_PREFIX = "MF-"
ID_STAGE_TAIL = 6


class MustFixError(str):
    """一条错误信息。

    是 str 的子类，可以直接拼进日志或报告；同时带 id 与 message 属性，
    方便调用方按 id 定位。
    """

    def __new__(cls, message, *, id=None):
        obj = super().__new__(cls, message)
        obj.id = id
        obj.message = str(message)
        return obj

    def get(self, key, default=None):
        """兼容 dict 风格的读取：只认 "id" 与 "message"。"""
        if key == "id":
            return self.id
        if key == "message":
            return self.message
        return default

    def to_dict(self) -> dict:
        return {"id": self.id, "message": self.message}


def _first_str(entry, keys):
    """按 keys 顺序取第一个非空字符串值，都没有则返回 None。"""
    if not isinstance(entry, dict):
        return None
    for key in keys:
        value = entry.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def _stage_suffix(stage_id) -> str:
    """stage_id 的末 6 位，作为生成 id 的中间段。"""
    text = str(stage_id).strip() if stage_id is not None else ""
    if not text:
        return "unknown"
    return text[-ID_STAGE_TAIL:]


def _review_ids(review_items):
    """从评审条目里取 id 列表（按出现顺序，去重）。"""
    ids = []
    seen = set()
    for item in review_items or ():
        if not isinstance(item, dict):
            continue
        value = item.get("id")
        if not (isinstance(value, str) and value.strip()):
            continue
        rid = value.strip()
        if rid in seen:
            continue
        seen.add(rid)
        ids.append(rid)
    return ids


def parse_review(payload: dict, *, stage_id: str) -> dict:
    """从评审产物里取 mustFix 数组。

    返回 {"items": [...], "generated": [...], "errors": [...]}：
    - items：归一化后的条目，每条至少有 id / location / problem / requirement；
    - generated：平台补出来的 id（字符串列表，按出现顺序）；
    - errors：错误信息列表，每条尽量带 id。
    """
    errors = []
    items = []
    generated = []

    if not isinstance(payload, dict):
        errors.append(MustFixError(
            "评审产物必须是对象，实际是 %s" % (type(payload).__name__,)))
        return {"items": items, "generated": generated, "errors": errors}

    raw = payload.get("mustFix")
    if raw is None:
        errors.append(MustFixError(
            "评审产物缺少 mustFix 字段：不允许「没问题」这种无 id 结论通过"))
        return {"items": items, "generated": generated, "errors": errors}
    if not isinstance(raw, list):
        errors.append(MustFixError(
            "评审产物的 mustFix 必须是数组，实际是 %s" % (type(raw).__name__,)))
        return {"items": items, "generated": generated, "errors": errors}
    if not raw:
        errors.append(MustFixError(
            "评审产物的 mustFix 为空：不允许「没问题」这种无 id 结论通过"))
        return {"items": items, "generated": generated, "errors": errors}

    # 先收集评审显式给出的 id，生成时避开它们
    explicit = set()
    for entry in raw:
        if not isinstance(entry, dict):
            continue
        value = entry.get("id")
        if isinstance(value, str) and value.strip():
            explicit.add(value.strip())

    suffix = _stage_suffix(stage_id)
    counter = 0
    for position, entry in enumerate(raw, start=1):
        if not isinstance(entry, dict):
            errors.append(MustFixError(
                "mustFix 第 %d 条不是对象" % (position,)))
            continue

        item = dict(entry)
        value = entry.get("id")
        if not (isinstance(value, str) and value.strip()):
            # 缺 id：平台生成 MF-<stage_id 末 6 位>-<n>
            counter += 1
            new_id = "%s%s-%d" % (ID_PREFIX, suffix, counter)
            while new_id in explicit or any(i.get("id") == new_id for i in items):
                counter += 1
                new_id = "%s%s-%d" % (ID_PREFIX, suffix, counter)
            item["id"] = new_id
            generated.append(new_id)
        else:
            item["id"] = value.strip()

        problem = _first_str(entry, _PROBLEM_KEYS)
        if problem is None:
            errors.append(MustFixError(
                "%s 缺少问题描述（problem）" % (item["id"],), id=item["id"]))
        item["problem"] = problem
        item["location"] = _first_str(entry, _LOCATION_KEYS)
        item["requirement"] = _first_str(entry, _REQUIREMENT_KEYS)
        items.append(item)

    # id 唯一性
    seen = {}
    for position, item in enumerate(items, start=1):
        rid = item["id"]
        if rid in seen:
            errors.append(MustFixError(
                "mustFix id 重复：%s（第 %d 条与第 %d 条）" % (rid, seen[rid], position),
                id=rid))
        else:
            seen[rid] = position

    return {"items": items, "generated": generated, "errors": errors}


def check_responses(review_items, responses) -> dict:
    """核对修复阶段的逐条回应。

    返回 {"ok": bool, "unanswered": [...], "invalid": [...], "errors": [...]}：
    - unanswered：评审里有、回应里没有的 id；
    - invalid：不合规的回应（id 不认识、重复、status 非法、rejected 缺 reason/evidence）；
    - errors：错误信息列表，每条带 id。
    """
    errors = []
    invalid = []
    item_ids = _review_ids(review_items)

    if responses is None:
        responses = []
    if not isinstance(responses, (list, tuple)):
        errors.append(MustFixError(
            "responses 必须是数组，实际是 %s" % (type(responses).__name__,)))
        responses = []

    answered = {}
    for position, response in enumerate(responses, start=1):
        if not isinstance(response, dict):
            errors.append(MustFixError(
                "第 %d 条回应不是对象" % (position,)))
            invalid.append("")
            continue

        value = response.get("id")
        if not (isinstance(value, str) and value.strip()):
            errors.append(MustFixError(
                "回应缺少 id（第 %d 条）" % (position,)))
            invalid.append("")
            continue
        rid = value.strip()

        if rid not in item_ids:
            errors.append(MustFixError(
                "回应里的 id 不在评审 mustFix 里：%s" % (rid,), id=rid))
            invalid.append(rid)
            continue

        if rid in answered:
            errors.append(MustFixError(
                "回应重复：%s（第 %d 条与第 %d 条）" % (rid, answered[rid], position),
                id=rid))
            invalid.append(rid)
            continue
        answered[rid] = position

        status = response.get("status")
        if status not in RESPONSE_STATUSES:
            errors.append(MustFixError(
                "%s 的回应 status 非法：%r（只允许 %s）"
                % (rid, status, " 或 ".join(RESPONSE_STATUSES)),
                id=rid))
            invalid.append(rid)
            continue

        if status == "rejected":
            missing = []
            if _first_str(response, ("reason",)) is None:
                missing.append("reason")
            if _first_str(response, ("evidence",)) is None:
                missing.append("evidence")
            if missing:
                errors.append(MustFixError(
                    "%s 的 rejected 回应缺少 %s" % (rid, " 与 ".join(missing)), id=rid))
                invalid.append(rid)

    unanswered = [rid for rid in item_ids if rid not in answered]
    ok = not unanswered and not errors
    return {
        "ok": ok,
        "unanswered": unanswered,
        "invalid": invalid,
        "errors": errors,
    }


def check_verdicts(review_items, verdicts) -> dict:
    """核对验证阶段的逐条判定。

    返回 {"ok": bool, "open": [...], "missing": [...], "errors": [...]}：
    - open：判为 open 的 id；
    - missing：评审里有、判定里没有的 id；
    - errors：错误信息列表，每条带 id。
    """
    errors = []
    open_ids = []
    item_ids = _review_ids(review_items)

    if verdicts is None:
        verdicts = []
    if not isinstance(verdicts, (list, tuple)):
        errors.append(MustFixError(
            "verdicts 必须是数组，实际是 %s" % (type(verdicts).__name__,)))
        verdicts = []

    judged = {}
    for position, entry in enumerate(verdicts, start=1):
        if not isinstance(entry, dict):
            errors.append(MustFixError(
                "第 %d 条判定不是对象" % (position,)))
            continue

        value = entry.get("id")
        if not (isinstance(value, str) and value.strip()):
            errors.append(MustFixError(
                "判定缺少 id（第 %d 条）" % (position,)))
            continue
        vid = value.strip()

        if vid not in item_ids:
            errors.append(MustFixError(
                "判定里的 id 不在评审 mustFix 里：%s" % (vid,), id=vid))
            continue

        if vid in judged:
            errors.append(MustFixError(
                "判定重复：%s（第 %d 条与第 %d 条）" % (vid, judged[vid], position),
                id=vid))
            continue
        judged[vid] = position

        verdict = entry.get("verdict")
        if verdict not in VERDICTS:
            errors.append(MustFixError(
                "%s 的 verdict 非法：%r（只允许 %s）"
                % (vid, verdict, " 或 ".join(VERDICTS)),
                id=vid))
            continue
        if verdict == "open":
            open_ids.append(vid)

    missing = [rid for rid in item_ids if rid not in judged]
    ok = not open_ids and not missing and not errors
    return {
        "ok": ok,
        "open": open_ids,
        "missing": missing,
        "errors": errors,
    }


def gate(review_items, responses, verdicts) -> dict:
    """汇总回应与判定，给出放行结论。

    返回 {"ok": bool, "open": [...], "unanswered": [...], "reason": str}。
    存在未回应、open 或校验错误时 ok 必须是 False。
    """
    resp = check_responses(review_items, responses)
    verd = check_verdicts(review_items, verdicts)

    item_ids = _review_ids(review_items)
    problems = []
    if not item_ids:
        problems.append("评审没有任何 mustFix 条目")

    reasons = []
    if resp["unanswered"]:
        reasons.append("存在未回应的 mustFix id：%s" % ("、".join(resp["unanswered"]),))
    if verd["open"]:
        reasons.append("存在未闭环（open）的 mustFix id：%s" % ("、".join(verd["open"]),))
    if resp["errors"]:
        reasons.append("回应校验不通过：%s" % (resp["errors"][0],))
    if verd["errors"]:
        reasons.append("判定校验不通过：%s" % (verd["errors"][0],))
    problems.extend(reasons)

    ok = not problems
    if ok:
        reason = "全部 %d 条 mustFix 已闭环" % (len(item_ids),)
    else:
        reason = "；".join(problems)

    return {
        "ok": ok,
        "open": list(verd["open"]),
        "unanswered": list(resp["unanswered"]),
        "reason": reason,
    }
