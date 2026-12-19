#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T6 独立抽查（主会话自写，不看子代理的测试与报告）。

用最小假 harness 直接验握手期的模型设置行为：
  X 模型真的设上去了、失败时真的失败（不静默顶替）
  Y dialect 形状与错误分类
  Z 闸与归因：context_params 新判定、runner 的 model_applied／mismatch
"""

from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M7C_SPOT_PLATFORM") or (ROOT / "platform"))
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


#: 最小假 ACP harness：按 FAKE_MODEL_MODE 决定模型配置项的行为。
FAKE = r'''
import json, os, sys

MODE = os.environ.get("FAKE_MODEL_MODE", "has")
MODEL_OPTION = {
    "type": "select",
    "id": "model",
    "name": "Model",
    "category": "model",
    "currentValue": "kimi-code/k3.1-pro",
    "options": [{"value": "kimi-code/k3.1-pro"}, {"value": "kimi-code/k3"}],
}


def send(obj):
    sys.stdout.write(json.dumps(obj, ensure_ascii=False) + chr(10))
    sys.stdout.flush()


def options(current):
    item = dict(MODEL_OPTION)
    item["currentValue"] = current
    return [item]


for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    msg = json.loads(raw)
    method = msg.get("method")
    rid = msg.get("id")
    if method == "initialize":
        send({"jsonrpc": "2.0", "id": rid, "result": {"protocolVersion": 1}})
    elif method == "session/new":
        opts = options("kimi-code/k3.1-pro") if MODE != "none" else []
        send({"jsonrpc": "2.0", "id": rid,
              "result": {"sessionId": "s1", "configOptions": opts}})
    elif method == "session/set_config_option":
        if MODE == "quota":
            send({"jsonrpc": "2.0", "id": rid, "error": {
                "code": -32603,
                "message": "You have reached your monthly usage limit for this billing cycle",
                "data": {"code": "provider.api_error"}}})
            continue
        if MODE == "badvalue":
            send({"jsonrpc": "2.0", "id": rid, "error": {
                "code": -32603,
                "message": 'Model "nope" is not configured in config.toml.',
                "data": {"details": 'Model "nope" is not configured in config.toml.'}}})
            continue
        wanted = msg.get("params", {}).get("value")
        applied = wanted if MODE == "has" else "kimi-code/k3.1-pro"
        send({"jsonrpc": "2.0", "id": rid,
              "result": {"configOptions": options(applied)}})
    elif method == "session/set_mode":
        send({"jsonrpc": "2.0", "id": rid, "result": {}})
    elif method == "session/prompt":
        send({"jsonrpc": "2.0", "id": rid, "result": {"stopReason": "end_turn"}})
    else:
        send({"jsonrpc": "2.0", "id": rid,
              "error": {"code": -32601, "message": "nope"}})
'''


class Harness:
    def __init__(self, mode):
        self.tmp = Path(tempfile.mkdtemp(prefix="m7c-spot-"))
        self.script = self.tmp / "fake_acp.py"
        self.script.write_text(FAKE, encoding="utf-8")
        self.mode = mode
        self.workdir = self.tmp / "work"
        self.workdir.mkdir()
        self.data = self.tmp / "data"
        from core.events import EventStore
        self.store = EventStore(str(self.data))
        self.session = None

    def open(self, model=None):
        from host.acp import AcpSession
        from host.dialects.kimi import KimiDialect
        env = dict(os.environ)
        env["FAKE_MODEL_MODE"] = self.mode
        self.session = AcpSession(
            harness="fake", argv=[sys.executable, str(self.script)],
            cwd=str(self.workdir), env=env, dialect=KimiDialect(),
            events=self.store, run_id="run_c", stage_id="stg_c",
            attempt_id="att_c", agent_id="agent_c", model=model,
        )
        return self.session

    def frames(self):
        path = self.session.frames_path()
        if not Path(path).is_file():
            return []
        return [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]

    def events(self):
        return self.store.read_run("run_c")

    def close(self):
        try:
            if self.session is not None:
                self.session.close()
        finally:
            self.store.close()
            shutil.rmtree(self.tmp, ignore_errors=True)


def part_x():
    print("== X 模型真的设上去了／失败真的失败 ==")
    h = Harness("has")
    try:
        s = h.open(model="kimi-code/k3")
        s.start()
        check("X01 设成功后 model_applied 等于请求值",
              s.model_applied == "kimi-code/k3", s.model_applied)
        frames = h.frames()
        reqs = [f["frame"] for f in frames
                if f.get("dir") == "out" and f["frame"].get("method") == "session/set_config_option"]
        check("X02 确实发了 session/set_config_option", len(reqs) == 1, len(reqs))
        params = reqs[0].get("params") if reqs else {}
        check("X03 参数用 configId 且值是 model",
              params.get("configId") == "model", params)
        check("X04 参数里没有非法的 id 键", "id" not in params, sorted(params))
        check("X05 请求值就是绑定的模型", params.get("value") == "kimi-code/k3", params.get("value"))
        created = [e for e in h.events() if e.type == "acp.session.created"]
        check("X06 session.created 载荷带两个模型字段",
              bool(created) and created[0].payload.get("model_requested") == "kimi-code/k3"
              and created[0].payload.get("model_applied") == "kimi-code/k3",
              created[0].payload if created else None)
        types = {e.type for e in h.events()}
        check("X07 没有新增事件类型",
              types <= {"process.started", "acp.initialize.completed",
                        "acp.session.created"}, sorted(types))
    finally:
        h.close()

    # 对端不认账（回报的还是老模型）→ 必须判失败
    h2 = Harness("ignore")
    try:
        s2 = h2.open(model="kimi-code/k3")
        failed = None
        try:
            s2.start()
        except Exception as exc:  # noqa: BLE001
            failed = exc
        check("X08 设完值不生效时判失败（不静默顶替）", failed is not None,
              type(failed).__name__ if failed else "竟然成功了")
        check("X09 失败信息里写明实际值与请求值",
              failed is not None and "kimi-code/k3.1-pro" in str(failed)
              and "kimi-code/k3" in str(failed), str(failed)[:160] if failed else None)
    finally:
        h2.close()

    # harness 没有模型配置项 → 明确失败
    h3 = Harness("none")
    try:
        s3 = h3.open(model="kimi-code/k3")
        failed3 = None
        try:
            s3.start()
        except Exception as exc:  # noqa: BLE001
            failed3 = exc
        check("X10 没有模型配置项时明确失败", failed3 is not None)
        check("X11 失败说明「不暴露模型配置项」",
              failed3 is not None and "不暴露模型配置项" in str(failed3), str(failed3)[:160])
    finally:
        h3.close()

    # 坏值：对端原话要带进详情
    h4 = Harness("badvalue")
    try:
        s4 = h4.open(model="nope")
        failed4 = None
        try:
            s4.start()
        except Exception as exc:  # noqa: BLE001
            failed4 = exc
        blob = json.dumps(getattr(failed4, "details", {}), ensure_ascii=False) + str(failed4)
        check("X12 坏值时把对端原话带进错误",
              failed4 is not None and "is not configured in config.toml" in blob, blob[:200])
    finally:
        h4.close()

    # 额度类错误必须归 USAGE_LIMIT
    h5 = Harness("quota")
    try:
        s5 = h5.open(model="kimi-code/k3")
        failed5 = None
        try:
            s5.start()
        except Exception as exc:  # noqa: BLE001
            failed5 = exc
        cat = getattr(getattr(failed5, "category", None), "value", str(getattr(failed5, "category", None)))
        check("X13 额度类错误归 usage_limit（不是 model_error）", cat == "usage_limit", cat)
    finally:
        h5.close()

    # 没绑模型 → 一个字节都不改行为
    h6 = Harness("has")
    try:
        s6 = h6.open(model=None)
        s6.start()
        frames = h6.frames()
        reqs = [f for f in frames
                if f.get("dir") == "out" and f["frame"].get("method") == "session/set_config_option"]
        check("X14 没绑模型时不发 set_config_option", not reqs, len(reqs))
        check("X15 没绑模型时 model_applied 取当前值",
              s6.model_applied == "kimi-code/k3.1-pro", s6.model_applied)
    finally:
        h6.close()


def part_y():
    print("== Y dialect 形状 ==")
    from host.dialects import AcpDialect
    from host.dialects.kimi import KimiDialect
    from host.dialects.mcode import MCodeDialect

    check("Y01 基类有 set_config_option_params",
          hasattr(AcpDialect, "set_config_option_params"))
    base = AcpDialect()
    params = base.set_config_option_params("s", "model", "x/y")
    check("Y02 基类通用形状是 sessionId/configId/value",
          params.get("sessionId") == "s" and params.get("configId") == "model"
          and params.get("value") == "x/y" and "id" not in params, params)
    kimi = KimiDialect()
    kp = kimi.set_config_option_params("s", "model", "x/y")
    check("Y03 Kimi 用 configId（不许用 id）",
          kp.get("configId") == "model" and "id" not in kp, kp)
    kt = kimi.set_config_option_params("s", "model", "x/y", type="select")
    check("Y04 Kimi 传了 type 才带上", kt.get("type") == "select", kt)
    check("Y05 不传 type 就没有 type 键",
          "type" not in kimi.set_config_option_params("s", "model", "x/y"))
    mp = MCodeDialect().set_config_option_params("s", "auto")
    check("Y06 MCode 的同名方法是权限档（configId=permissionMode）",
          mp.get("configId") == "permissionMode", mp)


def part_z():
    print("== Z 闸：context_params 的模型判定 ==")
    from providers import gates as gates_mod

    def context_ok(section):
        verdict = gates_mod.judge({"context_params": section})
        return verdict["gates"]["context_params"]["ok"], verdict["gates"]["context_params"]["reason"]

    # 闸的既有前提：握手被接受、拿到 configOptions、模型在清单里。
    base = {"accepted": True, "config_options": [{"id": "model"}], "model_listed": True}
    ok, why = context_ok(dict(base, model_requested="kimi-code/k3",
                              model_applied="kimi-code/k3", applied_ok=True))
    check("Z01 请求值与实际值相等、清单里有、applied_ok 为真 → 过闸", ok is True, why)

    bad, why2 = context_ok(dict(base, model_requested="kimi-code/k3",
                                model_applied="kimi-code/k3.1-pro", applied_ok=True))
    check("Z02 实际值不等于请求值 → 判缺", bad is False, why2)

    not_listed, why3 = context_ok(dict(base, model_listed=False,
                                       model_requested="kimi-code/k3",
                                       model_applied="kimi-code/k3", applied_ok=True))
    check("Z03 清单里没有这个模型 → 判缺", not_listed is False, why3)

    half, why4 = context_ok(dict(base, model_requested="kimi-code/k3"))
    check("Z04 只给一半字段 → 判缺（不许放宽）", half is False, why4)

    lied, why5 = context_ok(dict(base, model_requested="kimi-code/k3",
                                 model_applied="kimi-code/k3", applied_ok="yes"))
    check("Z05 applied_ok 不是显式真值 → 判缺", lied is False, why5)

    absent, why6 = context_ok(dict(base, max_context=200000))
    check("Z06 两个模型字段都缺省时维持旧口径（不看模型）", absent is True, why6)


def main():
    for name, fn in (("X", part_x), ("Y", part_y), ("Z", part_z)):
        try:
            fn()
        except Exception as exc:  # noqa: BLE001 - 异常即失败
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
    sys.exit(main())
