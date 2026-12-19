#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 配置项实测证据的独立抽查（主会话）。

对象：tests/probes/logs/m7/kimi-config-option-probe.json
（脚本 tests/probes/m7_config_option_probe.py 在真实 Kimi 2.10.0 上跑出来的一手证据）

抽查只读证据文件，逐条核对事实；任何一条不成立就打印「不过」行并以退出码 1 收场。
未捕获的异常一律转成「不过」行——只留非零退出码不算抓住。

运行：python3 tests/probes/m7_config_option_spotcheck.py [证据路径]
"""

import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT = os.path.join(ROOT, "tests", "probes", "logs", "m7", "kimi-config-option-probe.json")

SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}|Bearer\s+[A-Za-z0-9._\-]{8,}")

FAILED = []


def check(name, ok, detail=""):
    if ok:
        print("通过 %s" % name)
    else:
        line = "不过 %s" % name
        if detail:
            line += "：%s" % detail
        print(line)
        FAILED.append(name)


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT
    try:
        raw = open(path, encoding="utf-8").read()
        doc = json.loads(raw)
    except Exception as exc:  # noqa: BLE001
        print("不过 证据文件读不出来：%s: %s" % (type(exc).__name__, exc))
        return 1

    check("A01 证据是 JSON 对象", isinstance(doc, dict), type(doc).__name__)
    if not isinstance(doc, dict):
        return 1

    check("A02 harness 是 kimi", doc.get("harness") == "kimi", doc.get("harness"))
    check("A03 方法名是 session/set_config_option",
          doc.get("method") == "session/set_config_option", doc.get("method"))
    check("A04 脚本自身没报错", doc.get("error") in (None, ""), doc.get("error"))

    initial = doc.get("initial") or {}
    values = initial.get("model_values") or []
    check("B01 初始模型当前值是 kimi-code/k3.1-pro",
          initial.get("model_current") == "kimi-code/k3.1-pro", initial.get("model_current"))
    check("B02 初始可选清单非空", isinstance(values, list) and len(values) > 0, values)
    check("B03 可选清单全是 kimi-code/* ",
          all(isinstance(v, str) and v.startswith("kimi-code/") for v in values), values)
    check("B04 清单里没有 kimi-k2", "kimi-k2" not in values, values)
    check("B05 握手拿到 sessionId",
          isinstance(initial.get("session_id"), str) and initial.get("session_id"),
          initial.get("session_id"))

    attempts = doc.get("attempts") or []
    check("C01 尝试记录是列表且非空", isinstance(attempts, list) and len(attempts) >= 5,
          type(attempts).__name__ if not isinstance(attempts, list) else len(attempts))
    if not isinstance(attempts, list):
        return 1

    by_label = {}
    for item in attempts:
        if isinstance(item, dict) and isinstance(item.get("label"), str):
            by_label[item["label"]] = item

    good = doc.get("good_value")
    bad = doc.get("bad_value")
    check("C02 好值是 kimi-code/k3", good == "kimi-code/k3", good)
    check("C03 坏值是 kimi-k2", bad == "kimi-k2", bad)

    ok_labels = [label for label, item in by_label.items() if item.get("ok") is True]
    check("C04 至少有一种形状成功", len(ok_labels) >= 1, ok_labels)

    for label in ("A configId+type=select+value", "B configId+value", "D configId+type=id+value"):
        item = by_label.get(label)
        if not isinstance(item, dict):
            check("C05 形状 %s 有记录" % label, False, "缺这条记录")
            continue
        params = item.get("params") or {}
        check("C06 形状 %s 用的是 configId" % label,
              params.get("configId") == "model" and "id" not in params, params)
        check("C07 形状 %s 成功" % label, item.get("ok") is True, item.get("error"))
        result = item.get("result") or {}
        check("C08 形状 %s 响应里模型当前值等于请求值" % label,
              result.get("model_current") == good, result.get("model_current"))
        check("C09 形状 %s 响应带 configOptions" % label,
              isinstance(result.get("config_options_count"), int) and result["config_options_count"] > 0,
              result.get("config_options_count"))

    c_item = by_label.get("C id+value")
    if isinstance(c_item, dict):
        params = c_item.get("params") or {}
        check("C10 形状 C 用的确实是 id 键", params.get("id") == "model", params)
        check("C11 形状 C 失败", c_item.get("ok") is False, c_item.get("result"))
        detail = json.dumps(c_item.get("error") or {}, ensure_ascii=False)
        check("C12 形状 C 的错误码是 -32602", "-32602" in detail, detail[:200])
        check("C13 形状 C 的错误点名 configId", "configId" in detail, detail[:200])
    else:
        check("C10 形状 C 有记录", False, "缺这条记录")

    bad_items = [item for item in attempts
                 if isinstance(item, dict) and (item.get("params") or {}).get("value") == bad]
    check("D01 有一条坏值尝试", len(bad_items) == 1, len(bad_items))
    if bad_items:
        item = bad_items[0]
        check("D02 坏值被拒绝", item.get("ok") is False, item.get("result"))
        detail = json.dumps(item.get("error") or {}, ensure_ascii=False)
        check("D03 坏值错误码是 -32603", "-32603" in detail, detail[:200])
        check("D04 坏值错误带 Kimi 原话（not configured）",
              "not configured" in detail, detail[:300])

    updates = doc.get("config_option_updates") or []
    check("E01 收到 config_option_update 通知", isinstance(updates, list) and len(updates) > 0,
          type(updates).__name__ if not isinstance(updates, list) else len(updates))
    if isinstance(updates, list) and updates:
        check("E02 通知条数等于成功次数", len(updates) == len(ok_labels),
              "%d vs %d" % (len(updates), len(ok_labels)))
        check("E03 每条通知的模型当前值都等于请求值",
              all(isinstance(u, dict) and u.get("model_current") == good for u in updates),
              [u.get("model_current") for u in updates if isinstance(u, dict)])

    check("F01 证据里扫不出密钥样式", SECRET_RE.search(raw) is None,
          "命中 %s" % (SECRET_RE.search(raw).group(0)[:12] if SECRET_RE.search(raw) else ""))

    if FAILED:
        print("共 %d 项不过" % len(FAILED))
        return 1
    print("全部通过")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - 崩了也要留下「不过」行
        print("不过 抽查脚本自身抛错：%s: %s" % (type(exc).__name__, exc))
        sys.exit(1)
