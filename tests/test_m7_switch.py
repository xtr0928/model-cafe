#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7 T3 验收测试：切换提议（不写盘）与切换留痕。

夹具一律在 tempfile 里造：
- 绑定文件：临时目录里的 platform.toml。
- provider 档案：**只在临时 profiles 目录里造**
  （<temp>/providers/<harness>/<provider>.json）。
  绝不往 platform/profiles/providers/ 写任何文件。

本测试不起真实 harness 会话：USAGE_LIMIT 用注入的失败验。

运行：python3 tests/test_m7_switch.py
"""

import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from providers import switch as switch_mod  # noqa: E402
from providers.profiles import GATES  # noqa: E402
from runner import binding as binding_mod  # noqa: E402

CLI = os.path.join(ROOT, "platform", "cli.py")
PROFILES = os.path.join(ROOT, "platform", "profiles")
PKG = os.path.join(ROOT, "examples", "flow-packages", "plan-then-review")

#: 密钥样式的扫描正则（硬约束 28）。
SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")
BEARER_RE = re.compile(r"(?i)bearer\s+\S{8,}")

#: M2–M6 已知的事件类型（封闭清单）。跑完之后只许剩下 M7 的三个。
KNOWN_EVENT_TYPES = frozenset(
    [
        # M2
        "project.detected",
        "project.initialized",
        "project.baseline_committed",
        "project.dirty_recorded",
        "run.started",
        "run.finished",
        "run.failed",
        "process.started",
        "process.exited",
        "acp.initialize.completed",
        "acp.session.created",
        "turn.started",
        "agent.text",
        "agent.thought",
        "tool.call.started",
        "tool.call.completed",
        "permission.requested",
        "permission.resolved",
        "turn.completed",
        "turn.failed",
        "turn.cancelled",
        "error.raised",
        "mirror.failed",
        "acp.session.update",
        # M3
        "flow.loaded",
        "flow.validated",
        "binding.loaded",
        "preflight.completed",
        "preflight.blocked",
        "preflight.downgraded",
        "run.state.changed",
        "stage.state.changed",
        "attempt.state.changed",
        "stage.dispatched",
        "prompt.rendered",
        "artifact.submitted",
        "artifact.validated",
        "artifact.committed",
        "artifact.rejected",
        "stage.result.written",
        # M4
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
        # M5
        "command.proposed",
        "command.approved",
        "command.denied",
        "command.executing",
        "command.executed",
        "command.failed",
        "command.expired",
        "command.conflict",
        "approval.granted",
        "approval.denied",
        "run.cancel_requested",
        "command.cancelled",
        "run.cancel_not_effective",
        # M6
        "assistant.session.started",
        "assistant.session.ended",
        "assistant.tool.called",
        "assistant.tool.denied",
        "assistant.command.proposed",
        "agent.guidance.queued",
        "agent.guidance.injected",
        "agent.guidance.rejected",
    ]
)

#: M7 允许新增的事件类型（契约第 7 节）。
M7_EVENT_TYPES = frozenset(
    ["provider.gate.checked", "provider.exhausted", "provider.switched"]
)


def sha256_of(path) -> str:
    """文件的 sha256（十六进制，不带前缀）。"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def provider_archive(harness, provider, *, model, verified) -> dict:
    """造一份 provider 档案（只在临时目录里用）。"""
    return {
        "name": harness,
        "version": "2.10.0",
        "headless": "acp",
        "command": ["no-such-harness", "acp"],
        "mcp": True,
        "provider": {
            "id": provider,
            "label": provider,
            "channel": "unknown",
            "base_url": None,
            "api_key_env": "TEST_API_KEY",
        },
        "model": model,
        "verified": dict(verified),
        "verified_at": "2026-12-11T00:00:00+08:00",
        "verified_by": "test",
    }


def binding_text(roles) -> str:
    """造一份绑定全文（角色名 -> provider）。"""
    lines = [
        "# 临时绑定（测试夹具）",
        "",
        "schema = 1",
        "",
        "[defaults]",
        "timeout_s = 900",
        "max_steps = 60",
        "",
    ]
    for role, provider in roles:
        lines.extend(
            [
                "[bind.%s]" % role,
                'harness = "kimi"',
                'provider = "%s"' % provider,
                'model = "kimi-k2"',
                "",
            ]
        )
    lines.extend(
        [
            "[env.kimi]",
            'KIMI_DATA_DIR = "~/.platform/accounts/kimi"',
            "",
        ]
    )
    return "\n".join(lines)


class TempFixture(unittest.TestCase):
    """公共夹具：临时绑定、临时 profiles 目录。"""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="cafe-m7-switch-")
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)
        self.binding = self.base / "platform.toml"
        self.binding.write_text(
            binding_text([("writer", "moonshot"), ("reviewer", "moonshot")]),
            encoding="utf-8",
        )
        self.profiles = self.base / "profiles"
        (self.profiles / "providers" / "kimi").mkdir(parents=True)

    def write_provider(self, provider, *, model="alt-model", verified=None, harness="kimi"):
        """在临时 profiles 目录里造一份 provider 档案。"""
        if verified is None:
            verified = {name: True for name in GATES}
        path = self.profiles / "providers" / harness / ("%s.json" % provider)
        path.write_text(
            json.dumps(
                provider_archive(harness, provider, model=model, verified=verified),
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )
        return path

    def plan(self, **kwargs):
        params = {
            "binding_path": self.binding,
            "role": "writer",
            "to_provider": "alt",
            "profiles_dir": self.profiles,
            "reason": "额度耗尽",
        }
        params.update(kwargs)
        return switch_mod.plan_switch(**params)


# --------------------------------------------------------------------------
# plan_switch：只提议，不写盘
# --------------------------------------------------------------------------
class PlanSwitchNoWriteTest(TempFixture):
    def test_01_does_not_touch_binding_file(self):
        self.write_provider("alt")
        before_sha = sha256_of(self.binding)
        before_mtime = os.stat(self.binding).st_mtime_ns
        before_size = self.binding.stat().st_size

        plan = self.plan()

        self.assertEqual(sha256_of(self.binding), before_sha)
        self.assertEqual(os.stat(self.binding).st_mtime_ns, before_mtime)
        self.assertEqual(self.binding.stat().st_size, before_size)
        self.assertNotEqual(plan["new_text"], self.binding.read_text(encoding="utf-8"))

    def test_02_only_target_role_provider_changed(self):
        self.write_provider("alt")
        before = self.binding.read_text(encoding="utf-8")

        plan = self.plan()

        after = plan["new_text"]
        # 目标角色换了 provider。
        self.assertIn('provider = "alt"', after)
        self.assertNotIn('provider = "alt"', before)
        # 别的角色的段逐字不变。
        for role in ("reviewer",):
            marker = "[bind.%s]" % role
            self.assertIn(marker, after)
        reviewer_before = before.split("[bind.reviewer]", 1)[1]
        reviewer_after = after.split("[bind.reviewer]", 1)[1]
        self.assertEqual(reviewer_before, reviewer_after)
        # defaults 段逐字不变。
        defaults_before = before.split("[defaults]", 1)[1].split("[bind.writer]", 1)[0]
        defaults_after = after.split("[defaults]", 1)[1].split("[bind.writer]", 1)[0]
        self.assertEqual(defaults_before, defaults_after)
        # 新全文能过 load_binding 解析。
        new_file = self.base / "proposed.toml"
        new_file.write_text(after, encoding="utf-8")
        parsed = binding_mod.load_binding(new_file)
        self.assertEqual(parsed.roles["writer"].provider, "alt")
        self.assertEqual(parsed.roles["reviewer"].provider, "moonshot")
        self.assertEqual(parsed.roles["writer"].harness, "kimi")

    def test_03_diff_and_shape(self):
        self.write_provider("alt")
        plan = self.plan()

        self.assertEqual(set(plan), {
            "role", "from", "to", "diff", "new_text",
            "current_sha256", "gate_missing", "blocked", "reason",
        })
        self.assertEqual(plan["role"], "writer")
        self.assertEqual(plan["reason"], "额度耗尽")
        self.assertFalse(plan["blocked"])
        self.assertEqual(plan["gate_missing"], [])
        self.assertEqual(set(plan["from"]), {"harness", "provider", "model"})
        self.assertEqual(set(plan["to"]), {"harness", "provider", "model"})
        self.assertEqual(plan["from"]["provider"], "moonshot")
        self.assertEqual(plan["to"]["provider"], "alt")
        self.assertEqual(plan["to"]["model"], "alt-model")
        self.assertTrue(plan["diff"].strip())
        self.assertIn("-provider = \"moonshot\"", plan["diff"])
        self.assertIn("+provider = \"alt\"", plan["diff"])
        self.assertTrue(plan["current_sha256"].startswith("sha256:"))
        self.assertEqual(
            plan["current_sha256"],
            "sha256:" + sha256_of(self.binding),
        )

    def test_04_missing_gates_blocks(self):
        self.write_provider(
            "alt",
            verified={
                "tool_calls": True,
                "streaming": False,
                "context_params": True,
                "min_e2e": False,
            },
        )
        plan = self.plan()

        self.assertTrue(plan["blocked"])
        self.assertEqual(plan["gate_missing"], ["streaming", "min_e2e"])

    def test_05_missing_provider_archive_raises_precondition_failed(self):
        with self.assertRaises(PlatformError) as ctx:
            self.plan(to_provider="no-such-provider")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_06_missing_role_raises_precondition_failed(self):
        self.write_provider("alt")
        with self.assertRaises(PlatformError) as ctx:
            self.plan(role="nobody")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)

    def test_07_role_without_provider_line_gets_one(self):
        text = self.binding.read_text(encoding="utf-8")
        self.binding.write_text(
            text.replace('provider = "moonshot"\nmodel = "kimi-k2"\n\n[bind.reviewer]',
                         'model = "kimi-k2"\n\n[bind.reviewer]'),
            encoding="utf-8",
        )
        self.write_provider("alt")
        plan = self.plan()

        self.assertIn('provider = "alt"', plan["new_text"])
        new_file = self.base / "proposed2.toml"
        new_file.write_text(plan["new_text"], encoding="utf-8")
        parsed = binding_mod.load_binding(new_file)
        self.assertEqual(parsed.roles["writer"].provider, "alt")


# --------------------------------------------------------------------------
# record_switch：留痕
# --------------------------------------------------------------------------
class RecordSwitchTest(TempFixture):
    def setUp(self):
        super().setUp()
        self.data = self.base / "data"
        self.store = EventStore(self.data)
        self.addCleanup(self.store.close)

    def test_08_event_type_and_payload(self):
        payload = switch_mod.record_switch(
            self.store,
            run_id="run_x",
            role="writer",
            from_identity={"harness": "kimi", "provider": "moonshot", "model": "kimi-k2"},
            to_identity={"harness": "kimi", "provider": "alt", "model": "alt-model"},
            reason="额度耗尽",
            confirmed=True,
            impact="已产出产物不受影响",
        )

        self.assertEqual(set(payload), {
            "role", "from", "to", "reason", "confirmed", "impact",
        })
        events = self.store.read()
        switched = [e for e in events if e.type == "provider.switched"]
        self.assertEqual(len(switched), 1, [e.type for e in events])
        event = switched[0]
        self.assertEqual(event.run_id, "run_x")
        self.assertEqual(set(event.payload), {
            "role", "from", "to", "reason", "confirmed", "impact",
        })
        self.assertEqual(event.payload["role"], "writer")
        self.assertEqual(event.payload["from"]["provider"], "moonshot")
        self.assertEqual(event.payload["to"]["provider"], "alt")
        self.assertEqual(event.payload["reason"], "额度耗尽")
        self.assertIs(event.payload["confirmed"], True)
        self.assertEqual(event.payload["impact"], "已产出产物不受影响")

    def test_09_confirmed_and_impact_defaults(self):
        switch_mod.record_switch(
            self.store,
            run_id=None,
            role="writer",
            from_identity={"harness": "kimi", "provider": "moonshot", "model": "kimi-k2"},
            to_identity={"harness": "kimi", "provider": "alt", "model": "alt-model"},
            reason="额度耗尽",
            confirmed=False,
            impact="",
        )
        event = [e for e in self.store.read() if e.type == "provider.switched"][0]
        self.assertIs(event.payload["confirmed"], False)
        self.assertEqual(event.payload["impact"], "none")

    def test_10_event_type_closure(self):
        # 留痕这一路径只许落 provider.switched。
        switch_mod.record_switch(
            self.store,
            run_id="run_x",
            role="writer",
            from_identity={"harness": "kimi", "provider": "moonshot", "model": "kimi-k2"},
            to_identity={"harness": "kimi", "provider": "alt", "model": "alt-model"},
            reason="额度耗尽",
            confirmed=True,
            impact="none",
        )
        types = {e.type for e in self.store.read()}
        unknown = types - KNOWN_EVENT_TYPES
        self.assertTrue(unknown <= M7_EVENT_TYPES, sorted(unknown))


# --------------------------------------------------------------------------
# 工头：USAGE_LIMIT 落 provider.exhausted，且不许自动换 provider
# --------------------------------------------------------------------------
class RunnerUsageLimitTest(TempFixture):
    """注入一次 USAGE_LIMIT 失败跑工头。

    不起真实会话：用桩会话在 prompt 阶段抛 USAGE_LIMIT。
    """

    def setUp(self):
        super().setUp()
        from runner import runner as R

        self.R = R
        self.project = self.base / "project"
        self.project.mkdir()
        self.data = self.base / "data"

        class FakeSession(object):
            """桩会话：一轮就报额度耗尽。"""

            def __init__(self, **kwargs):
                self.kwargs = kwargs

            def start(self):
                pass

            def prompt(self, text):
                raise PlatformError(
                    ErrorCategory.USAGE_LIMIT,
                    "额度耗尽（注入）",
                    details={"scope": "turn"},
                )

            def close(self):
                pass

            def frames_path(self):
                return str(self.base / "frames.jsonl")

        self._orig_session = R.AcpSession
        R.AcpSession = FakeSession
        self.addCleanup(lambda: setattr(R, "AcpSession", self._orig_session))
        # 这里注入的是桩会话，不应依赖宿主是否真的安装了 kimi 可执行文件；
        # 否则干净 CI 会在 _resolve_binary 处提前报 harness_missing。
        self._orig_resolve_binary = R._resolve_binary
        R._resolve_binary = lambda name: "/bin/true"
        self.addCleanup(
            lambda: setattr(R, "_resolve_binary", self._orig_resolve_binary)
        )

    def test_11_exhausted_event_landed_and_no_auto_switch(self):
        binding_before = self.binding.read_bytes()
        sha_before = sha256_of(self.binding)

        raised = None
        try:
            self.R.run_workflow(
                flow_pkg=PKG,
                project=self.project,
                data_dir=self.data,
                binding_path=self.binding,
                profiles_dir=PROFILES,
                inputs={"brief": "测试用的需求"},
            )
        except PlatformError as exc:
            raised = exc

        self.assertIsNotNone(raised, "注入的 USAGE_LIMIT 必须让工头失败")
        self.assertEqual(raised.category, ErrorCategory.USAGE_LIMIT)

        store = EventStore(self.data)
        try:
            events = store.read()
        finally:
            store.close()
        types = [e.type for e in events]
        self.assertIn("provider.exhausted", types, sorted(set(types)))

        exhausted = [e for e in events if e.type == "provider.exhausted"]
        self.assertEqual(len(exhausted), 1, types)
        payload = exhausted[0].payload
        for key in ("run_id", "stage_id", "attempt_id", "harness", "provider", "model"):
            self.assertIn(key, payload)
        self.assertTrue(payload["run_id"])
        self.assertTrue(payload["stage_id"])
        self.assertTrue(payload["attempt_id"])
        self.assertEqual(payload["harness"], "kimi")
        self.assertEqual(payload["provider"], "moonshot")
        self.assertEqual(payload["model"], "kimi-k2")
        self.assertEqual(exhausted[0].run_id, payload["run_id"])
        self.assertEqual(exhausted[0].stage_id, payload["stage_id"])
        self.assertEqual(exhausted[0].attempt_id, payload["attempt_id"])

        # 工头不许自己换 provider：没有 provider.switched，绑定一个字节没变。
        self.assertNotIn("provider.switched", types)
        self.assertEqual(self.binding.read_bytes(), binding_before)
        self.assertEqual(sha256_of(self.binding), sha_before)

        # 事件清单封闭性：去掉 M2–M6 已知类型后，只许有 M7 的三个。
        unknown = set(types) - KNOWN_EVENT_TYPES
        self.assertTrue(unknown <= M7_EVENT_TYPES, sorted(unknown))


# --------------------------------------------------------------------------
# CLI：provider 子命令
# --------------------------------------------------------------------------
class CliProviderTest(TempFixture):
    def run_cli(self, argv):
        """跑 CLI，返回 (退出码, stdout, stderr)。"""
        proc = subprocess.run(
            [sys.executable, CLI] + argv,
            capture_output=True,
            text=True,
            cwd=ROOT,
            check=False,
        )
        return proc.returncode, proc.stdout, proc.stderr

    def test_12_switch_blocked_exits_nonzero(self):
        self.write_provider(
            "alt",
            verified={
                "tool_calls": True,
                "streaming": False,
                "context_params": False,
                "min_e2e": True,
            },
        )
        sha_before = sha256_of(self.binding)

        code, out, err = self.run_cli(
            [
                "provider", "switch",
                "--role", "writer",
                "--to", "alt",
                "--reason", "额度耗尽",
                "--binding", str(self.binding),
                "--profiles", str(self.profiles),
            ]
        )

        self.assertNotEqual(code, 0)
        self.assertIn("streaming", err)
        self.assertIn("context_params", err)
        self.assertEqual(sha256_of(self.binding), sha_before)

    def test_13_switch_ok_prints_diff_and_binding_unchanged(self):
        self.write_provider("alt")
        sha_before = sha256_of(self.binding)

        code, out, err = self.run_cli(
            [
                "provider", "switch",
                "--role", "writer",
                "--to", "alt",
                "--reason", "额度耗尽",
                "--binding", str(self.binding),
                "--profiles", str(self.profiles),
            ]
        )

        self.assertEqual(code, 0, err)
        self.assertIn("diff", out)
        self.assertIn("+provider", out)
        self.assertIn("alt", out)
        # 只提议，不落盘。
        self.assertEqual(sha256_of(self.binding), sha_before)

    def test_14_list_and_gate_are_readonly(self):
        self.write_provider("alt")
        sha_before = sha256_of(self.binding)

        code, out, err = self.run_cli(
            ["provider", "list", "--profiles", str(self.profiles)]
        )
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertTrue(payload["ok"])
        self.assertIn("kimi", payload["harnesses"])
        entry = payload["harnesses"]["kimi"][0]
        self.assertEqual(entry["provider"], "alt")
        self.assertEqual(entry["missing"], [])
        self.assertTrue(entry["passed"])
        for name in GATES:
            self.assertIn(name, entry["gates"])

        code, out, err = self.run_cli(
            ["provider", "gate", "kimi", "alt", "--profiles", str(self.profiles)]
        )
        self.assertEqual(code, 0, err)
        payload = json.loads(out)
        self.assertTrue(payload["passed"])
        self.assertEqual(payload["missing"], [])

        # 档案不存在：非零退出并写明原因。
        code, out, err = self.run_cli(
            ["provider", "gate", "kimi", "nope", "--profiles", str(self.profiles)]
        )
        self.assertNotEqual(code, 0)
        self.assertIn("不存在", err)

        self.assertEqual(sha256_of(self.binding), sha_before)

    def test_15_no_secret_in_output(self):
        self.write_provider("alt")
        outputs = []
        for argv in (
            ["provider", "list", "--profiles", str(self.profiles)],
            ["provider", "gate", "kimi", "alt", "--profiles", str(self.profiles)],
            [
                "provider", "switch",
                "--role", "writer",
                "--to", "alt",
                "--reason", "额度耗尽",
                "--binding", str(self.binding),
                "--profiles", str(self.profiles),
            ],
        ):
            code, out, err = self.run_cli(argv)
            outputs.append(out)
            outputs.append(err)
        blob = "\n".join(outputs)
        self.assertIsNone(SECRET_RE.search(blob), blob)
        self.assertIsNone(BEARER_RE.search(blob), blob)

    def test_16_stats_ready_outputs_aggregate(self):
        # M7-T4 落盘后 providers/usage.py 已存在：stats 不再是「未就绪」，
        # 而是正常输出按 (harness, provider, model) 聚合的统计。
        code, out, err = self.run_cli(["provider", "stats", "--data-dir", str(self.base / "d")])
        self.assertEqual(code, 0, err + out)
        self.assertIn('"stats"', out)


if __name__ == "__main__":
    unittest.main(verbosity=2)
