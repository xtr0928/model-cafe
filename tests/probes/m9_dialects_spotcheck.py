#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9-T2 独立抽查（主会话自写，不看子代理的测试与报告）。

Qoder CN 与 MCode 的契约事实：
  P 注册与既有 dialect 不被改坏
  Q Qoder：二进制、入口、登录、会话丢失、取消宽限、提问、无 plan 模式
  R MCode：permissionMode 走 config option、三档映射、未知值不瞎猜、exec 门禁
  S 解析与事件封闭：未知 kind 不丢、不新增事件类型
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M9_SPOT_PLATFORM") or (ROOT / "platform"))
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


#: 平台允许 dialect 产出的事件类型（M2/M9 既有清单，dialect 不许新造）。
ALLOWED_EVENT_TYPES = {
    "agent.text", "agent.thought", "tool.call.started", "tool.call.completed",
    "tool.call.updated", "permission.requested", "permission.resolved",
    "acp.session.update", "turn.completed", "turn.failed", "turn.cancelled",
    "agent.question", "tool.call.failed",
}


def part_p():
    print("== P 注册与既有 dialect ==")
    import host.dialects as d
    from host.dialects.kimi import KimiDialect

    names = d.dialect_names()
    # M9-T1 起多注册了 zcode（不是 ACP，只占名字）；原来的三个必须还在。
    check("P01 kimi/qoder/mcode/zcode 都在",
          {"kimi", "qoder", "mcode", "zcode"} <= set(names), names)
    kimi_a = d.get_dialect("kimi")
    kimi_b = d.get_dialect("kimi")
    check("P02 kimi 仍是原来那个类", isinstance(kimi_a, KimiDialect), type(kimi_a))
    check("P03 kimi 形状没被改成 qoder/mcode",
          isinstance(kimi_b, KimiDialect) and not isinstance(kimi_a, type(d.get_dialect("qoder"))))
    q = d.get_dialect("qoder")
    m = d.get_dialect("mcode")
    check("P04 qoder/mcode 取到不同类型", type(q) is not type(m))
    check("P05 大小写与空格容错", d.get_dialect(" QODER ") is not None)
    try:
        d.get_dialect("nosuch")
        raised = False
    except KeyError:
        raised = True
    check("P06 不认识的名字抛 KeyError", raised)
    check("P07 DIALECT_NAMES 与 dialect_names 一致",
          tuple(d.dialect_names()) == tuple(d.DIALECT_NAMES))
    from runner import runner as runner_mod
    check("P08 HARNESSES 里有 qoder 与 mcode",
          "qoder" in runner_mod.HARNESSES and "mcode" in runner_mod.HARNESSES,
          sorted(runner_mod.HARNESSES))


def part_q():
    print("== Q Qoder CN ==")
    from host.dialects.qoder import QoderDialect
    from core.errors import ErrorCategory, PlatformError
    q = QoderDialect()

    tmp = Path(tempfile.mkdtemp(prefix="m9spot-q-"))
    try:
        # 二进制名：qoderclicn 优先（不许只找 qodercn）
        bindir = tmp / "bin"
        bindir.mkdir()
        found = QoderDialect.resolve_binary(path=str(bindir), extra_dirs=())
        check("Q01 目录里没有二进制时返回 None", found is None, found)
        (bindir / "qodercn").write_text("#!/bin/sh\n", encoding="utf-8")
        os.chmod(bindir / "qodercn", 0o755)
        (bindir / "qoderclicn").write_text("#!/bin/sh\n", encoding="utf-8")
        os.chmod(bindir / "qoderclicn", 0o755)
        found2 = QoderDialect.resolve_binary(path=str(bindir), extra_dirs=())
        check("Q02 两个都在时优先 qoderclicn",
              found2 is not None and found2.endswith("qoderclicn"), found2)

        argv = QoderDialect.launch_argv("/tmp/qoderclicn")
        check("Q03 入口带 --acp", "--acp" in argv, argv)

        # 登录判定
        cfg = tmp / "cfg"
        env = {"QODERCN_CONFIG_DIR": str(cfg)}
        state = q.login_state(env)
        check("Q04 配置目录为空时判未登录", state["logged_in"] is False, state)
        auth = cfg / ".auth"
        auth.mkdir(parents=True)
        check("Q05 .auth 空目录仍判未登录", q.login_state(env)["logged_in"] is False)
        (auth / "token").write_text("x", encoding="utf-8")
        check("Q06 .auth 有内容判已登录", q.login_state(env)["logged_in"] is True)
        check("Q07 登录状态带来源（不冒充实跑查询）",
              state.get("source") == "config_dir_auth", state.get("source"))

        empty_env = {"QODERCN_CONFIG_DIR": str(tmp / "nothing")}
        try:
            q.ensure_logged_in(empty_env)
            raised = None
        except PlatformError as exc:
            raised = exc
        check("Q08 未登录抛 AUTH_FAILED",
              raised is not None and raised.category == ErrorCategory.AUTH_FAILED,
              getattr(raised, "category", None))
        check("Q09 错误里写明未登录与下一步",
              raised is not None and "未登录" in raised.message
              and raised.details.get("next_step") == "qoderclicn login",
              raised.details if raised else None)

        # 会话丢失 → handoff
        check("Q10 Invalid session identifier 判会话丢失",
              q.is_session_lost_error("Invalid session identifier: abc") is True)
        handoff = q.session_lost_handoff("Invalid session identifier: abc")
        check("Q11 会话丢失走 handoff", handoff.get("action") == "handoff", handoff)

        # 取消宽限：3 秒，可注入时钟
        check("Q12 宽限是 3 秒", QoderDialect.CANCEL_GRACE_SECONDS == 3,
              QoderDialect.CANCEL_GRACE_SECONDS)
        check("Q13 2.9 秒未到期", q.cancel_grace_expired(2.9) is False)
        check("Q14 3.0 秒到期", q.cancel_grace_expired(3.0) is True)
        clock = {"t": 100.0}
        grace = q.cancel_grace(clock=lambda: clock["t"])
        grace.start()
        clock["t"] += 1.0
        check("Q15 注入时钟后 elapsed 正确", abs(grace.elapsed() - 1.0) < 1e-6, grace.elapsed())
        check("Q16 注入时钟后未到期", grace.expired() is False)
        clock["t"] += 2.5
        check("Q17 注入时钟后到期", grace.expired() is True)

        # 提问识别
        # 两种提问形状都要认：tool_call 的 title=="Ask user"（update 侧），
        # 以及 elicitation/create 表单（反向请求侧，问题写在字段描述里）。
        update = {"sessionUpdate": "tool_call", "title": "Ask user"}
        check("Q18a tool_call 标题 Ask user 判为提问",
              q.is_question_update(update) is True, update)
        form = {
            "sessionId": "s",
            "message": "Answer Questions",
            "requestedSchema": {"properties": {
                "choice": {"title": "选择", "description": "选哪个？",
                           "oneOf": [{"const": "a"}, {"const": "b"}]}}},
        }
        check("Q18b elicitation 表单判为提问",
              q.is_question_request(form) is True, form)
        payload = q.question_from_request(form)
        check("Q18c 提问载荷里带出问题与选项",
              isinstance(payload, dict)
              and payload["questions"][0]["question"] == "选哪个？"
              and payload["questions"][0]["options"] == ["a", "b"], payload)
        other = {"sessionId": "s", "toolCall": {"title": "Run command"}}
        check("Q19 不是提问的形状不误判", q.is_question_request(other) is False)

        # 没有 plan 模式：明确拒绝，不静默降级
        try:
            q.set_mode_params("s", "plan")
            plan_error = None
        except PlatformError as exc:
            plan_error = exc
        check("Q20 plan 模式明确报错", plan_error is not None,
              getattr(plan_error, "message", None))
        check("Q21 报错里说明用补偿方式",
              plan_error is not None
              and plan_error.details.get("compensation") == "ask+deny_writes",
              plan_error.details if plan_error else None)
        check("Q22 报错后没有偷偷给出别的 modeId",
              plan_error is not None)
        # Qoder 自己的模式集是 acceptEdits/auto/default/dontAsk/yolo（实测映射表）；
        # 平台的 readonly 走 plan→报错→补偿档，所以这里用 Qoder 真有的档位验正向路径。
        check("Q23 认识 Qoder 自己的模式", q.set_mode_params("s", "dontAsk")
              .get("modeId") is not None)
        try:
            q.set_mode_params("s", "nosuchmode")
            unknown = None
        except PlatformError as exc:
            unknown = exc
        check("Q24 不认识模式也报错", unknown is not None)
    finally:
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)


def part_r():
    print("== R MCode ==")
    from host.dialects.mcode import MCodeDialect
    from core.errors import PlatformError
    m = MCodeDialect()

    check("R01 ask → default", m.permission_mode_value("ask") == "default")
    check("R02 auto → auto", m.permission_mode_value("auto") == "auto")
    check("R03 bypass → bypassPermissions",
          m.permission_mode_value("bypass") == "bypassPermissions")
    try:
        m.permission_mode_value("yolo")
        unknown = None
    except PlatformError as exc:
        unknown = exc
    check("R04 未知档位报错（不瞎猜默认）", unknown is not None)
    check("R05 报错里列出可用档位",
          unknown is not None and "known_modes" in unknown.details,
          unknown.details if unknown else None)

    params = m.set_config_option_params("sess", "auto")
    check("R06 走 config option 不是 set_mode",
          params.get("configId") == MCodeDialect.PERMISSION_CONFIG_ID, params)
    check("R07 configId 是 permissionMode",
          params.get("configId") == "permissionMode", params.get("configId"))
    check("R08 参数形状是 sessionId/configId/value",
          set(params) == {"sessionId", "configId", "value"}, sorted(params))
    check("R09 值按映射走", params.get("value") == "auto")

    allowed, why = MCodeDialect.exec_stage_allowed(readonly=True, snapshot_compared=True)
    check("R10 exec 只读＋快照比对才允许", allowed is True, why)
    allowed2, why2 = MCodeDialect.exec_stage_allowed(readonly=True, snapshot_compared=False)
    check("R11 没做快照比对就拒绝 exec", allowed2 is False, why2)
    allowed3, why3 = MCodeDialect.exec_stage_allowed(readonly=False, snapshot_compared=True)
    check("R12 可写阶段拒绝 exec", allowed3 is False, why3)

    check("R13 续跑优先 resume（有 resume_params）",
          callable(getattr(m, "resume_params", None)))


def part_s():
    print("== S 解析与事件封闭 ==")
    import host.dialects as d

    for name in ("kimi", "qoder", "mcode"):
        dialect = d.get_dialect(name)
        unknown_kind = {"sessionUpdate": "some_future_kind", "foo": "bar"}
        specs = dialect.parse_update(unknown_kind)
        types = [s.get("type") for s in specs if isinstance(s, dict)]
        check("S01 %s 解析未知 kind 不炸也不丢" % name,
              isinstance(specs, list) and len(specs) >= 1, specs)
        check("S02 %s 产出的事件类型都在清单内" % name,
              all(t in ALLOWED_EVENT_TYPES for t in types), types)

    q = d.get_dialect("qoder")
    specs = q.parse_update({"sessionUpdate": "agent_message_chunk",
                            "content": {"type": "text", "text": "hi"}})
    check("S03 Qoder 文本块解析成 agent.text",
          any(s.get("type") == "agent.text" for s in specs), specs)
    m = d.get_dialect("mcode")
    specs2 = m.parse_update({"sessionUpdate": "agent_message_chunk",
                             "content": {"type": "text", "text": "hi"}})
    check("S04 MCode 文本块解析成 agent.text",
          any(s.get("type") == "agent.text" for s in specs2), specs2)


def main():
    part_p()
    part_q()
    part_r()
    part_s()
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
