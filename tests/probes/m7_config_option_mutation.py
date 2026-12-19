#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 配置项证据抽查的变异测试（主会话）。

做法：把证据文件拷成副本，在副本上做一种变异，用独立进程重跑
tests/probes/m7_config_option_spotcheck.py，判定「抓住」＝退出码非零
**且** stdout 里有以「不过」开头的行（只留非零退出码不算抓住）。

每种变异各自一个进程，不叠加。原始证据文件一个字节都不改，
跑完核对 sha256。

运行：python3 tests/probes/m7_config_option_mutation.py
"""

import copy
import hashlib
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EVIDENCE = os.path.join(ROOT, "tests", "probes", "logs", "m7", "kimi-config-option-probe.json")
SPOTCHECK = os.path.join(ROOT, "tests", "probes", "m7_config_option_spotcheck.py")


def find(doc, label):
    for item in doc.get("attempts") or []:
        if isinstance(item, dict) and item.get("label") == label:
            return item
    raise KeyError(label)


def m01(doc):
    doc["initial"]["model_current"] = "kimi-k2"


def m02(doc):
    doc["initial"]["model_values"].append("kimi-k2")


def m03(doc):
    item = find(doc, "C id+value")
    item["ok"] = True
    item.pop("error", None)
    item["result"] = {"model_current": doc.get("good_value"), "config_options_count": 3}


def m04(doc):
    find(doc, "A configId+type=select+value")["result"]["model_current"] = "kimi-code/k3.1-pro"


def m05(doc):
    for item in doc["attempts"]:
        if (item.get("params") or {}).get("value") == doc.get("bad_value"):
            item["ok"] = True
            item.pop("error", None)
            item["result"] = {"model_current": doc.get("bad_value"), "config_options_count": 3}


def m06(doc):
    for item in doc["attempts"]:
        if (item.get("params") or {}).get("value") == doc.get("bad_value"):
            detail = json.dumps(item.get("error") or {}, ensure_ascii=False)
            item["error"] = {"category": "ErrorCategory.MODEL_ERROR",
                             "message": "Internal error",
                             "details": detail.replace("not configured", "rejected")}


def m07(doc):
    params = find(doc, "B configId+value")["params"]
    params.pop("configId", None)
    params["id"] = "model"


def m08(doc):
    doc["config_option_updates"] = doc["config_option_updates"][:-1]


def m09(doc):
    doc["attempts"][0]["result"]["raw"] = "leak sk-abcdefgh12345678 tail"


def m10(doc):
    item = find(doc, "D configId+type=id+value")
    item["ok"] = False
    item.pop("result", None)
    item["error"] = {"category": "ErrorCategory.MODEL_ERROR", "message": "boom", "details": "{}"}


def m11(doc):
    doc["initial"]["session_id"] = ""


def m12(doc):
    item = find(doc, "C id+value")
    detail = json.dumps(item.get("error") or {}, ensure_ascii=False)
    item["error"]["details"] = detail.replace("-32602", "-32603")


MUTATIONS = [
    ("M01 初始模型当前值改成 kimi-k2", m01),
    ("M02 清单里塞进 kimi-k2", m02),
    ("M03 形状 C 改成成功", m03),
    ("M04 形状 A 响应模型值不等于请求值", m04),
    ("M05 坏值尝试改成成功", m05),
    ("M06 坏值错误去掉 Kimi 原话", m06),
    ("M07 形状 B 改用 id 键", m07),
    ("M08 少一条 config_option_update", m08),
    ("M09 证据里塞假密钥", m09),
    ("M10 形状 D 改成失败", m10),
    ("M11 初始 sessionId 置空", m11),
    ("M12 形状 C 错误码改成 -32603", m12),
]


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def main():
    with open(EVIDENCE, encoding="utf-8") as fh:
        original_text = fh.read()
    before = sha256(EVIDENCE)

    caught = 0
    missed = []
    for name, mutate in MUTATIONS:
        doc = copy.deepcopy(json.loads(original_text))
        try:
            mutate(doc)
        except Exception as exc:  # noqa: BLE001
            print("变异 %s 自己抛错：%s: %s" % (name, type(exc).__name__, exc))
            missed.append(name)
            continue
        tmp = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8")
        try:
            json.dump(doc, tmp, ensure_ascii=False)
            tmp.close()
            proc = subprocess.run(
                [sys.executable, SPOTCHECK, tmp.name],
                capture_output=True, text=True,
            )
        finally:
            try:
                os.unlink(tmp.name)
            except OSError:
                pass
        out = proc.stdout or ""
        has_fail_line = any(line.startswith("不过") for line in out.splitlines())
        if proc.returncode != 0 and has_fail_line:
            print("抓住 %s" % name)
            caught += 1
        else:
            print("漏网 %s（退出码 %s，不过行 %s）" % (name, proc.returncode, has_fail_line))
            missed.append(name)

    after = sha256(EVIDENCE)
    if before != after:
        print("不过 原始证据文件被改动了：%s → %s" % (before, after))
        return 1
    print("原始证据 sha256 未变：%s" % after)

    print("抓住 %d/%d" % (caught, len(MUTATIONS)))
    if missed:
        print("漏网：%s" % "、".join(missed))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
