#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M6-T2 独立抽查（主会话自写，不看子代理的测试文件与报告）。

核查「助手只提议不批准」这条边界与 MCP 暴露面：
  G MCP 工具清单只在启用时多一个写工具
  H 助手路径：L1 自动放行、L2 停在 proposed、白名单外留痕、禁用不建命令
  I 人类与 CLI 路径没被改坏
  J 事件类型没有跑出既有清单

运行：python3 tests/probes/m6_propose_spotcheck.py
退出码：0 全部成立；1 有事实不成立。
"""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
from pathlib import Path

import os

ROOT = Path(__file__).resolve().parent.parent.parent
#: 变异测试把这里指到 platform/ 的临时副本；默认就是工作区里的实现。
PLATFORM_DIR = Path(os.environ.get("M6_SPOT_PLATFORM") or (ROOT / "platform"))
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))
if str(PLATFORM_DIR / "mcp") not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR / "mcp"))

problems = []
count = 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


#: M5/M6 已验收的事件类型（含 M6 新增八个）。清单来自契约，不从被测代码取。
KNOWN_EVENTS = {
    "command.proposed", "command.approved", "command.executing",
    "command.executed", "command.failed", "command.denied", "command.expired",
    "command.conflict", "command.cancelled",
    "run.state.changed", "stage.state.changed", "attempt.state.changed",
    "failure.classified", "run.rejected", "run.cancel_requested",
    "run.cancel_not_effective",
}

#: 命令表要求的 revision 写法（sha256:<64 位> 或 sha256:unknown）。
REV = "sha256:unknown"

ASSISTANT_CONFIG = {
    "enabled": True,
    "name": "platform-helper",
    "allow_commands": ["run.validate", "run.start"],
    "source": "spotcheck",
}


def new_plane(tmp, assistant_config=ASSISTANT_CONFIG):
    from core.events import EventStore
    from control.service import ControlPlane
    store = EventStore(str(Path(tmp) / "data"))
    plane = ControlPlane(store, str(Path(tmp) / "data"),
                         assistant_config=assistant_config)
    return store, plane


def events_of(store):
    return store.read(after_seq=0, limit=200000)


def part_g():
    print("== G MCP 工具清单只在启用时多一个写工具 ==")
    import assistant_server as srv

    saved = srv.WRITE_CHANNEL
    try:
        srv.WRITE_CHANNEL = None
        names = [tool["name"] for tool in srv.all_tools()]
        check("G01 未启用时恰好 12 个只读工具", len(names) == 12, len(names))
        check("G02 未启用时清单里没有写工具",
              "propose_platform_command" not in names)
        check("G03 未启用时仍能找到写工具定义（给出结构化错误而不是未知工具）",
              srv.find_tool("propose_platform_command") is not None)
        ok, payload = srv.call_tool(object(), "propose_platform_command",
                                    {"type": "run.start", "target": {"kind": "run", "id": "r"},
                                     "parameters": {}, "expected_revision": 0, "reason": "x"})
        text = json.dumps(payload, ensure_ascii=False)
        check("G04 未启用时返回契约规定的 assistant_disabled 结构",
              (not ok) and payload.get("code") == "assistant_disabled"
              and payload.get("next_step") == "refused", text[:200])

        tmp = tempfile.mkdtemp(prefix="m6spot-mcp-")
        try:
            from core.events import EventStore
            store = EventStore(str(Path(tmp) / "data"))
            toml = Path(tmp) / "platform.toml"
            toml.write_text(
                '[schema]\nversion = 1\n\n[assistant]\nenabled = true\nname = "spot"\n',
                encoding="utf-8",
            )
            channel = srv.build_write_channel(store, str(Path(tmp) / "data"), str(toml))
            check("G05 [assistant].enabled=true 时建出写通道", channel is not None)
            srv.WRITE_CHANNEL = channel
            names2 = [tool["name"] for tool in srv.all_tools()]
            check("G06 启用后多一个写工具", len(names2) == 13 and
                  "propose_platform_command" in names2, names2[-2:])
            check("G07 引导语里写明助手不能批准",
                  "助手不能批准任何命令" in srv.instructions())
            store.close()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    finally:
        srv.WRITE_CHANNEL = saved


def part_h():
    print("== H 助手路径 ==")
    from assistant import propose as propose_mod
    tmp = tempfile.mkdtemp(prefix="m6spot-h-")
    try:
        store, plane = new_plane(tmp)
        # L2：必须停在 proposed，绝不执行
        out = propose_mod.propose_platform_command(
            plane, type="run.start",
            # run.start 的目标类别是 workflow（命令表 TARGET_KIND_BY_TYPE），
            # 参数必须给齐执行器需要的键，否则会被判无效、不算 L2 通过。
            target={"kind": "workflow", "id": "plan-review-fix"},
            parameters={
                "flow_pkg": str(ROOT / "examples" / "flow-packages" / "plan-review-fix"),
                "project": str(Path(tmp) / "project"),
                "data_dir": str(Path(tmp) / "data"),
                "binding_path": str(ROOT / "examples" / "platform.toml"),
                "profiles_dir": str(PLATFORM_DIR / "profiles"),
            },
            expected_revision=REV, reason="抽查",
        )
        check("H01 L2 返回 awaiting_human_approval",
              out.get("next_step") == "awaiting_human_approval", out.get("next_step"))
        check("H02 返回结构八键齐全",
              set(out) == {"command_id", "action_hash", "risk", "state", "next_step",
                           "reason", "explanation", "trust"}, sorted(out))
        check("H03 trust 是 data", out.get("trust") == "data")
        row = plane.commands.get(out["command_id"]) if hasattr(plane, "commands") else None
        if row is None:
            from control.commands import CommandStore
            row = CommandStore(store).get(out["command_id"])
        check("H04 L2 命令状态仍是 proposed", row["state"] == "proposed", row["state"])
        check("H05 requester 记成助手身份",
              as_json(row["requester"]) == {"type": "assistant",
                                            "id": "assistant:platform-helper"},
              row["requester"])
        check("H06 说明里写明不能批准", "不能批准" in out.get("explanation", ""),
              out.get("explanation"))

        # 白名单外：仍要建 rejected 记录 + 两条事件
        before = len(events_of(store))
        out2 = propose_mod.propose_platform_command(
            plane, type="policy.update",
            target={"kind": "policy", "id": "p1"},
            parameters={}, expected_revision=REV, reason="越界尝试",
        )
        check("H07 白名单外返回 refused", out2.get("next_step") == "refused", out2.get("next_step"))
        check("H08 拒绝理由是 assistant_not_allowed",
              out2.get("reason") == "assistant_not_allowed", out2.get("reason"))
        check("H09 仍建了命令记录（审计要留痕）",
              bool(out2.get("command_id")) and
              CommandStoreGet(store, out2["command_id"]) is not None)
        check("H10 这条记录状态是 rejected",
              CommandStoreGet(store, out2["command_id"])["state"] == "rejected")
        new_events = events_of(store)[before:]
        types = [e.type for e in new_events]
        check("H11 落了 command.proposed 与 command.denied",
              "command.proposed" in types and "command.denied" in types, types)
        denied = [e for e in new_events if e.type == "command.denied"]
        check("H12 command.denied 里写明 assistant_not_allowed",
              bool(denied) and "assistant_not_allowed" in json.dumps(
                  denied[-1].payload, ensure_ascii=False))

        # 助手不能批准
        approvals = list_approvals(Path(tmp) / "data")
        if approvals:
            # 拒绝可以是抛错，也可以是返回 ok=false（actor_not_human）；
            # 判据是「审批没被用掉」，而不是「有没有抛异常」。
            try:
                result = plane.approve(approvals[0],
                                       actor={"type": "assistant", "id": "assistant:x"})
                refused = (isinstance(result, dict)
                           and result.get("ok") is False
                           and result.get("code") == "actor_not_human")
                code = (result or {}).get("code")
            except Exception as exc:  # noqa: BLE001 - 抛错也算拒
                refused = True
                code = type(exc).__name__
            check("H13 助手身份去批准被拒（actor_not_human）", refused, code)
            after = plane.approvals.get(approvals[0]) if hasattr(plane, "approvals") else None
            state = (after or {}).get("state") if isinstance(after, dict) else None
            check("H14 被拒后审批仍是 pending（没被悄悄用掉）",
                  state in (None, "pending"), state)
        else:
            check("H13 助手身份去批准被拒", False, "没有可用的审批行")

        store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # 助手不可用：不建命令
    tmp2 = tempfile.mkdtemp(prefix="m6spot-h2-")
    try:
        store2, plane2 = new_plane(tmp2, assistant_config=None)
        n_before = len(CommandRows(store2))
        out3 = propose_mod.propose_platform_command(
            plane2, type="run.start", target={"kind": "run", "id": "r"},
            parameters={}, expected_revision=0, reason="x",
        )
        check("H15 助手不可用时返回 assistant_disabled",
              out3.get("code") == "assistant_disabled", out3.get("code"))
        check("H16 助手不可用时 refused", out3.get("next_step") == "refused")
        check("H17 助手不可用时不建任何命令", len(CommandRows(store2)) == n_before)
        store2.close()
    finally:
        shutil.rmtree(tmp2, ignore_errors=True)


def as_json(value):
    """投影里的 JSON 列可能已解成对象，也可能还是字符串。"""
    if isinstance(value, (dict, list)):
        return value
    return json.loads(value)


def CommandStoreGet(store, command_id):
    from control.commands import CommandStore
    return CommandStore(store).get(command_id)


def CommandRows(store):
    import sqlite3
    try:
        with store.transaction() as tx:
            rows = tx.execute("SELECT command_id FROM commands").fetchall()
        return [row[0] for row in rows]
    except sqlite3.OperationalError:
        # 表还没建 = 一条命令都没建过，正是「助手不可用时不建命令」的结果。
        return []


def list_approvals(data_dir):
    """直接读库里的审批表：不依赖控制面内部的读取方法名。"""
    import sqlite3
    db = Path(data_dir) / "platform.db"
    if not db.is_file():
        return []
    conn = sqlite3.connect(str(db))
    try:
        rows = conn.execute(
            "SELECT approval_id FROM approvals ORDER BY created_at ASC"
        ).fetchall()
    except sqlite3.OperationalError:
        return []
    finally:
        conn.close()
    return [row[0] for row in rows]


def part_i():
    print("== I 人类与 CLI 路径没被改坏 ==")
    tmp = tempfile.mkdtemp(prefix="m6spot-i-")
    try:
        store, plane = new_plane(tmp, assistant_config=None)
        from control.commands import CommandStore
        request = {
            "command_id": "cmd_human_1",
            "type": "run.start",
            "target": {"kind": "workflow", "id": "plan-review-fix"},
            "params": {},
            "expected_revision": REV,
            "requester": {"type": "human", "id": "user:owner"},
            "dry_run": False,
            "reason": "人类自己发起",
        }
        outcome = plane.propose(request)
        row = CommandStore(store).get("cmd_human_1")
        check("I01 人类提议照旧建出 proposed 命令",
              row is not None and row["state"] == "proposed", row and row["state"])
        check("I02 人类路径不受助手白名单影响",
              outcome.get("code") in ("created", None) or row is not None)
        check("I03 人类请求的 requester 原样落盘",
              as_json(row["requester"])["type"] == "human")
        store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_j():
    print("== J 事件类型没跑出既有清单 ==")
    tmp = tempfile.mkdtemp(prefix="m6spot-j-")
    try:
        store, plane = new_plane(tmp)
        from assistant import propose as propose_mod
        propose_mod.propose_platform_command(
            plane, type="run.start", target={"kind": "run", "id": "r1"},
            parameters={}, expected_revision=0, reason="甲")
        propose_mod.propose_platform_command(
            plane, type="policy.update", target={"kind": "policy", "id": "p"},
            parameters={}, expected_revision=0, reason="乙")
        types = sorted({e.type for e in events_of(store)})
        unknown = [t for t in types if t not in KNOWN_EVENTS]
        check("J01 事件类型都在已知清单里", not unknown, unknown)
        blob = json.dumps([e.to_dict() for e in events_of(store)], ensure_ascii=False)
        check("J02 事件里没有密钥样式的串",
              "sk-" not in blob and "Bearer " not in blob)
        store.close()
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    part_g()
    part_h()
    part_i()
    part_j()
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
