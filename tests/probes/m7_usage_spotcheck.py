#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T4 独立抽查：只读归因统计。"""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M7U_SPOT_PLATFORM") or (ROOT / "platform"))
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


def E(etype, att, payload):
    return {"type": etype, "attempt_id": att, "payload": payload}


def part_a():
    print("== A 聚合口径 ==")
    from providers.usage import aggregate
    events = [
        E("stage.dispatched", "a1", {"harness": "kimi", "provider": "moonshot",
                                     "model": "kimi-code/k3.1-pro", "model_requested": "kimi-code/k3.1-pro"}),
        E("stage.result.written", "a1", {"status": "succeeded", "model_applied": "kimi-code/k3.1-pro"}),
        E("attempt.state.changed", "a1", {"to": "ended", "end_reason": "completed"}),
        E("stage.dispatched", "a2", {"harness": "kimi", "provider": "moonshot",
                                     "model": "kimi-code/k3", "model_requested": "kimi-code/k3"}),
        E("stage.result.written", "a2", {"status": "failed", "model_applied": "kimi-code/k3"}),
        E("attempt.state.changed", "a2", {"to": "ended", "end_reason": "error"}),
        E("attempt.state.changed", "a3", {"to": "ended", "end_reason": "error"}),
    ]
    groups = aggregate(events)
    byh = {(g["identity"]["harness"], g["identity"]["model"]): g for g in groups}
    check("A01 同家不同 model 分成两组（不粗口径）",
          ("kimi", "kimi-code/k3.1-pro") in byh and ("kimi", "kimi-code/k3") in byh, list(byh))
    g1 = byh.get(("kimi", "kimi-code/k3.1-pro")) or {}
    check("A02 成功计数对", g1.get("succeeded") == 1 and g1.get("failed") == 0, g1)
    g2 = byh.get(("kimi", "kimi-code/k3")) or {}
    check("A03 失败计入 failed 不计入 succeeded",
          g2.get("failed") == 1 and g2.get("succeeded") == 0, g2)
    check("A04 身份取不到的 Attempt 归 unknown 不丢",
          any(g["identity"] == {"harness": "unknown", "provider": "unknown", "model": "unknown"}
              for g in groups), groups)
    check("A05 结果按三元组升序稳定",
          groups == sorted(groups, key=lambda g: (g["identity"]["harness"],
                                                   g["identity"]["provider"],
                                                   g["identity"]["model"])))
    check("A06 打乱输入顺序输出不变",
          aggregate(list(reversed(events))) == groups)

    # applied 优先 + mismatch 计数
    ev2 = [
        E("stage.dispatched", "b1", {"harness": "kimi", "provider": "moonshot",
                                     "model": "declared-x", "model_requested": "declared-x"}),
        E("stage.result.written", "b1", {"status": "succeeded", "model_applied": "applied-y"}),
    ]
    g = aggregate(ev2)[0]
    check("A07 model 优先取 model_applied", g["identity"]["model"] == "applied-y", g["identity"])
    check("A08 声明与实际不一致要计数", g.get("model_declared_mismatch") == 1, g)

    # 用量
    ev3 = [E("stage.result.written", "c1", {"status": "succeeded", "model_applied": "m",
                                            "usage": {"input_tokens": 2, "output_tokens": 3}})]
    gu = aggregate(ev3)[0]
    check("A09 有用量就累加",
          gu["usage"] == {"input_tokens": 2, "output_tokens": 3}, gu["usage"])
    ev4 = [E("stage.result.written", "c2", {"status": "succeeded", "model_applied": "m"})]
    check("A10 没用量写字符串 unknown（不是 0）",
          aggregate(ev4)[0]["usage"] == "unknown", aggregate(ev4)[0]["usage"])
    ev5 = ev3 + [E("stage.result.written", "c3", {"status": "succeeded", "model_applied": "m"})]
    gp = aggregate(ev5)[0]
    check("A11 部分有用量 → usage unknown 且 usage_partial 真",
          gp["usage"] == "unknown" and gp.get("usage_partial") is True, gp)


def part_b():
    print("== B 只读与错误 ==")
    from core.errors import PlatformError
    from core.events import EventStore
    from providers.usage import aggregate_db
    tmp = Path(tempfile.mkdtemp(prefix="m7usp-"))
    try:
        store = EventStore(str(tmp / "data"))
        store.append("stage.dispatched", attempt_id="att_u",
                     payload={"harness": "kimi", "provider": "moonshot", "model": "m"})
        store.append("stage.result.written", attempt_id="att_u",
                     payload={"status": "succeeded", "model_applied": "m",
                              "usage": {"input_tokens": 4}})
        store.close()
        db = tmp / "data" / "platform.db"
        before = hashlib.sha256(db.read_bytes()).hexdigest()
        groups = aggregate_db(db)
        after = hashlib.sha256(db.read_bytes()).hexdigest()
        check("B01 aggregate_db 只读（库文件 sha256 不变）", before == after)
        check("B02 aggregate_db 统计出 1 次成功的 kimi 记录",
              groups and groups[0]["identity"]["harness"] == "kimi"
              and groups[0]["succeeded"] == 1, groups)
        try:
            aggregate_db(tmp / "none.db")
            raised = None
        except PlatformError as exc:
            raised = exc
        check("B03 库不存在抛 PRECONDITION_FAILED",
              raised is not None and getattr(raised.category, "value", "") == "precondition_failed")
        bad = tmp / "bad.db"
        conn = sqlite3.connect(str(bad))
        conn.execute("CREATE TABLE t(x)")
        conn.commit()
        conn.close()
        try:
            aggregate_db(bad)
            raised2 = None
        except PlatformError as exc:
            raised2 = exc
        check("B04 没有 events 表抛 PRECONDITION_FAILED", raised2 is not None)
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    for name, fn in (("A", part_a), ("B", part_b)):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001
            check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))
    print("")
    print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for item in problems:
            print("  - %s" % item)
        return 1
    print("独立抽查全过")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
