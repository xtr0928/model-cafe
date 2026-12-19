#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""命令核心验收测试（M5 契约第 3、4、9、13 节）。

运行：python3 tests/test_m5_commands.py

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import json
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from control.commands import (  # noqa: E402
    ALLOWED_PARAMS,
    COMMAND_STATES,
    COMMAND_TRANSITIONS,
    EVENT_BY_STATE,
    FORBIDDEN,
    REGISTERED_REFUSED,
    RISK,
    TARGET_KIND_BY_TYPE,
    TARGET_KINDS,
    TERMINAL_STATES,
    CommandStore,
    action_hash,
    canonical_json,
    request_hash,
)
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core.ids import PREFIXES, new_id  # noqa: E402

REVISION = "sha256:" + "a" * 64
UNKNOWN_REVISION = "sha256:unknown"

COMMAND_ID = "cmd_0123456789ABCDEFGHJKMNPQ"


def make_request(**overrides):
    """一份合法的 run.start 请求。"""
    request = {
        "command_id": COMMAND_ID,
        "type": "run.start",
        "target": {"kind": "workflow", "id": "review-then-fix"},
        "params": {"flow_pkg": "/tmp/pkg", "project": "/tmp/proj"},
        "expected_revision": REVISION,
        "requester": {"type": "human", "id": "alice"},
        "dry_run": False,
        "reason": "跑一次评审",
    }
    request.update(overrides)
    return request


class CommandCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-m5-commands-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data_dir)
        self.commands = CommandStore(self.store)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 工具 ----------

    def events_of(self, event_type):
        return [e for e in self.store.read() if e.type == event_type]

    def event_types(self):
        return [e.type for e in self.store.read()]

    # ---------- 规范化与哈希 ----------

    def test_canonical_json_sorts_keys(self):
        self.assertEqual(
            canonical_json({"b": 1, "a": 2}), '{"a":2,"b":1}'
        )
        self.assertEqual(canonical_json({"a": 1}), canonical_json({"a": 1}))

    def test_hashes_are_sha256_prefixed(self):
        request = make_request()
        for digest in (request_hash(request), action_hash(request)):
            self.assertTrue(digest.startswith("sha256:"))
            body = digest[len("sha256:"):]
            self.assertEqual(len(body), 64)
            self.assertEqual(body, body.lower())
            int(body, 16)

    def test_hash_key_order_does_not_matter(self):
        a = make_request()
        b = {
            "reason": "跑一次评审",
            "dry_run": False,
            "requester": {"type": "human", "id": "alice"},
            "expected_revision": REVISION,
            "params": {"project": "/tmp/proj", "flow_pkg": "/tmp/pkg"},
            "target": {"id": "review-then-fix", "kind": "workflow"},
            "type": "run.start",
            "command_id": COMMAND_ID,
        }
        self.assertEqual(request_hash(a), request_hash(b))
        self.assertEqual(action_hash(a), action_hash(b))

    def test_action_hash_excludes_command_id_requester_reason(self):
        base = make_request()
        changed = make_request(command_id="cmd_OTHER", reason="别的理由")
        changed["requester"] = {"type": "assistant", "id": "bot"}
        self.assertEqual(action_hash(base), action_hash(changed))

    def test_action_hash_tracks_params_and_revision(self):
        base = make_request()
        self.assertNotEqual(
            action_hash(base),
            action_hash(make_request(params={"flow_pkg": "/tmp/other", "project": "/tmp/proj"})),
        )
        self.assertNotEqual(
            action_hash(base),
            action_hash(make_request(expected_revision="sha256:" + "b" * 64)),
        )

    # ---------- 幂等 ----------

    def test_duplicate_is_idempotent(self):
        request = make_request()
        first = self.commands.propose(request)
        self.assertEqual(first["code"], "created")
        self.assertTrue(first["ok"])

        before = len(self.store.read())
        second = self.commands.propose(make_request())
        self.assertEqual(second["code"], "duplicate")
        self.assertEqual(second["command"]["state"], "proposed")
        self.assertEqual(len(self.store.read()), before)

    def test_same_id_different_body_conflicts(self):
        first = self.commands.propose(make_request())
        self.assertEqual(first["code"], "created")
        before = len(self.store.read())

        other = self.commands.propose(make_request(reason="换个理由"))
        self.assertEqual(other["code"], "conflict")
        self.assertFalse(other["ok"])

        conflicts = self.events_of("command.conflict")
        self.assertEqual(len(conflicts), 1)
        payload = conflicts[0].payload
        self.assertEqual(payload["command_id"], COMMAND_ID)
        self.assertEqual(payload["reason"], "request_hash_mismatch")
        self.assertIn("request_hash", payload)
        self.assertIn("action_hash", payload)

        # 原记录一个字都没改。
        self.assertEqual(len(self.store.read()), before + 1)
        record = self.commands.get(COMMAND_ID)
        self.assertEqual(record["state"], "proposed")
        self.assertEqual(record["request_hash"], first["command"]["request_hash"])
        self.assertEqual(record["request_reason"], "跑一次评审")

    # ---------- 分类 ----------

    def test_risk_table(self):
        self.assertEqual(
            RISK,
            {
                "run.validate": "L1",
                "binding.propose_update": "L1",
                "run.start": "L2",
                "run.cancel": "L2",
                "binding.apply_update": "L2",
                # M6-T3 起 agent.send_guidance 是 L2 可执行命令（queue 档）。
                "agent.send_guidance": "L2",
            },
        )
        self.assertEqual(set(RISK.keys()), set(ALLOWED_PARAMS.keys()))
        self.assertEqual(set(RISK.keys()), set(TARGET_KIND_BY_TYPE.keys()))
        self.assertEqual(TARGET_KINDS, {"run", "stage", "binding", "workflow"})
        self.assertTrue(set(TARGET_KIND_BY_TYPE.values()) <= TARGET_KINDS)

    def test_each_executable_type_creates_with_right_risk(self):
        cases = {
            "run.validate": {"kind": "workflow", "id": "wf-1"},
            "binding.propose_update": {"kind": "binding", "id": "platform.toml"},
            "run.start": {"kind": "workflow", "id": "wf-1"},
            "run.cancel": {"kind": "run", "id": "run_1"},
            "binding.apply_update": {"kind": "binding", "id": "platform.toml"},
        }
        for index, (ctype, target) in enumerate(cases.items()):
            request = make_request(
                command_id="cmd_%032d" % index,
                type=ctype,
                target=target,
                params={},
            )
            result = self.commands.propose(request)
            self.assertEqual(result["code"], "created", ctype)
            self.assertEqual(result["command"]["risk"], RISK[ctype])
            self.assertEqual(result["command"]["state"], "proposed")

    def _assert_rejected(self, request, expected_reason):
        result = self.commands.propose(request)
        self.assertEqual(result["code"], "rejected", result)
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], expected_reason)
        self.assertEqual(result["command"]["state"], "rejected")
        types = self.event_types()
        self.assertIn("command.proposed", types)
        self.assertIn("command.denied", types)
        denied = self.events_of("command.denied")
        self.assertTrue(denied)
        payload = denied[-1].payload
        self.assertEqual(payload["command_id"], request["command_id"])
        self.assertEqual(payload["reason"], expected_reason)
        self.assertTrue(payload.get("explanation"))
        self.assertTrue(payload.get("next_step"))
        return result

    def test_registered_refused_is_rejected_with_reason(self):
        for ctype, explanation in REGISTERED_REFUSED.items():
            request = make_request(
                command_id="cmd_%s" % ctype.replace(".", "_"),
                type=ctype,
            )
            self._assert_rejected(request, "not_implemented")
            payload = self.events_of("command.denied")[-1].payload
            self.assertIn(explanation, payload["explanation"])

    def test_forbidden_l3_is_rejected(self):
        for ctype, category in FORBIDDEN.items():
            if category != "l3":
                continue
            request = make_request(
                command_id="cmd_%s" % ctype.replace(".", "_"),
                type=ctype,
            )
            self._assert_rejected(request, "l3_forbidden")

    def test_forbidden_illegal_bypass_is_rejected(self):
        for ctype, category in FORBIDDEN.items():
            if category != "illegal_bypass":
                continue
            request = make_request(
                command_id="cmd_%s" % ctype.replace(".", "_"),
                type=ctype,
            )
            self._assert_rejected(request, "illegal_bypass")

    def test_unknown_type_is_rejected(self):
        request = make_request(command_id="cmd_unknown", type="totally.unknown")
        self._assert_rejected(request, "unknown_type")

    def test_invalid_params_is_rejected(self):
        request = make_request(params={"flow_pkg": "/tmp/pkg", "nope": 1})
        self._assert_rejected(request, "invalid_params")

    def test_secret_in_params_is_rejected(self):
        request = make_request(params={"flow_pkg": "/tmp/pkg", "api_key": "x"})
        self._assert_rejected(request, "secret_in_params")

    def test_wrong_target_kind_is_rejected(self):
        request = make_request(target={"kind": "run", "id": "run_1"})
        result = self._assert_rejected(request, "invalid_target")
        self.assertEqual(result["command"]["state"], "rejected")

    def test_invalid_request_creates_nothing(self):
        cases = [
            {},
            {"command_id": COMMAND_ID},
            make_request(dry_run="yes"),
            make_request(target={"kind": "workflow"}),
            make_request(target="not-a-dict"),
            make_request(requester={"type": "human"}),
            make_request(expected_revision="not-a-revision"),
            make_request(expected_revision=""),
            make_request(params=[]),
            "not-a-dict",
        ]
        for request in cases:
            result = self.commands.propose(request)
            self.assertEqual(result["code"], "invalid_request", request)
            self.assertFalse(result["ok"])
            self.assertIsNone(result["command"])
            self.assertTrue(result["reason"])
        self.assertEqual(self.store.read(), [])
        self.assertEqual(self.commands.list_commands(), [])

    # ---------- 状态机 ----------

    def test_l2_full_path(self):
        self.commands.propose(make_request())
        self.commands.transition(COMMAND_ID, "approved", reason="人批准了")
        record = self.commands.get(COMMAND_ID)
        self.assertEqual(record["state"], "approved")

        self.commands.transition(COMMAND_ID, "executing")
        self.assertEqual(self.commands.get(COMMAND_ID)["state"], "executing")

        result = self.commands.transition(
            COMMAND_ID,
            "executed",
            result={"run_id": "run_1"},
            payload={"run_id": "run_1"},
        )
        self.assertEqual(result["state"], "executed")
        self.assertEqual(result["result"], {"run_id": "run_1"})
        self.assertEqual(result["run_id"], "run_1")

        types = self.event_types()
        for state in ("approved", "executing", "executed"):
            self.assertIn(EVENT_BY_STATE[state], types)

    def test_illegal_transitions_raise(self):
        self.commands.propose(make_request())
        with self.assertRaises(PlatformError) as ctx:
            self.commands.transition(COMMAND_ID, "executed")
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(self.commands.get(COMMAND_ID)["state"], "proposed")

        self.commands.transition(COMMAND_ID, "approved")
        self.commands.transition(COMMAND_ID, "executing")
        self.commands.transition(COMMAND_ID, "executed")
        with self.assertRaises(PlatformError):
            self.commands.transition(COMMAND_ID, "executing")
        self.assertEqual(self.commands.get(COMMAND_ID)["state"], "executed")

    def test_terminal_states_have_no_out_edges(self):
        self.assertEqual(
            TERMINAL_STATES,
            frozenset({"executed", "failed", "rejected", "expired", "conflict", "cancelled"}),
        )
        for state in TERMINAL_STATES:
            self.assertEqual(COMMAND_TRANSITIONS.get(state, set()), set())

    def test_transition_payload_carries_command_id_and_state(self):
        self.commands.propose(make_request())
        self.commands.transition(COMMAND_ID, "approved", payload={"risk": "L2"})
        payload = self.events_of("command.approved")[-1].payload
        self.assertEqual(payload["command_id"], COMMAND_ID)
        self.assertEqual(payload["to_state"], "approved")
        self.assertEqual(payload["risk"], "L2")

    def test_transition_defaults_actor(self):
        self.commands.propose(make_request())
        self.commands.transition(COMMAND_ID, "approved")
        actor = self.events_of("command.approved")[-1].actor
        self.assertEqual(actor, {"type": "platform", "id": "cafe"})

    def test_transition_on_unknown_command_raises(self):
        with self.assertRaises(PlatformError):
            self.commands.transition("cmd_missing", "approved")

    # ---------- 同事务 ----------

    def test_state_and_event_land_in_one_transaction(self):
        self.commands.propose(make_request())
        original = self.store._insert_event

        def boom(*args, **kwargs):
            raise RuntimeError("事件写入炸了")

        self.store._insert_event = boom
        try:
            with self.assertRaises(RuntimeError):
                self.commands.transition(COMMAND_ID, "approved")
        finally:
            self.store._insert_event = original

        # 状态没落，事件也没落。
        self.assertEqual(self.commands.get(COMMAND_ID)["state"], "proposed")
        self.assertEqual(self.events_of("command.approved"), [])

    # ---------- 脱敏 ----------

    def test_params_are_redacted_on_disk(self):
        request = make_request(
            command_id="cmd_redact",
            params={"flow_pkg": "/tmp/pkg", "project": "/tmp/proj", "api_key": "x"},
        )
        result = self.commands.propose(request)
        record = result["command"]
        self.assertEqual(record["params"]["flow_pkg"], "/tmp/pkg")
        self.assertEqual(record["params"]["project"], "/tmp/proj")
        self.assertEqual(record["params"]["api_key"], "***")

    def test_proposed_payload_has_params_keys_only(self):
        request = make_request(params={"flow_pkg": "/tmp/pkg", "project": "/tmp/proj"})
        self.commands.propose(request)
        payload = self.events_of("command.proposed")[-1].payload
        self.assertEqual(sorted(payload["params_keys"]), ["flow_pkg", "project"])
        blob = json.dumps(payload, ensure_ascii=False)
        self.assertNotIn("/tmp/pkg", blob)
        self.assertNotIn("/tmp/proj", blob)
        self.assertEqual(payload["command_id"], COMMAND_ID)
        self.assertEqual(payload["type"], "run.start")
        self.assertEqual(payload["risk"], "L2")
        self.assertEqual(payload["action_hash"], action_hash(request))
        self.assertEqual(payload["expected_revision"], REVISION)
        self.assertFalse(payload["dry_run"])
        self.assertEqual(payload["requester"], {"type": "human", "id": "alice"})

    def test_result_and_error_are_redacted(self):
        self.commands.propose(make_request())
        self.commands.transition(COMMAND_ID, "approved")
        self.commands.transition(COMMAND_ID, "executing")
        record = self.commands.transition(
            COMMAND_ID, "failed", error={"api_key": "x", "message": "炸了"}
        )
        self.assertEqual(record["error"]["api_key"], "***")
        self.assertEqual(record["error"]["message"], "炸了")

    # ---------- 唯一性与活动命令 ----------

    def test_uniqueness_key_workflow_includes_project(self):
        self.commands.propose(make_request())
        record = self.commands.get(COMMAND_ID)
        self.assertEqual(
            self.commands.uniqueness_key(record),
            ("workflow", "review-then-fix", "/tmp/proj"),
        )

    def test_uniqueness_key_other_targets(self):
        self.commands.propose(
            make_request(
                command_id="cmd_bind",
                type="binding.propose_update",
                target={"kind": "binding", "id": "platform.toml"},
                params={"binding_path": "/tmp/platform.toml"},
            )
        )
        record = self.commands.get("cmd_bind")
        self.assertEqual(
            self.commands.uniqueness_key(record), ("binding", "platform.toml")
        )

    def test_active_for_skips_terminal(self):
        self.commands.propose(make_request())
        key = ("workflow", "review-then-fix", "/tmp/proj")
        self.assertEqual(len(self.commands.active_for(key)), 1)

        self.commands.transition(COMMAND_ID, "approved")
        self.assertEqual(len(self.commands.active_for(key)), 1)

        self.commands.transition(COMMAND_ID, "executing")
        self.commands.transition(COMMAND_ID, "executed")
        self.assertEqual(self.commands.active_for(key), [])

    def test_list_commands_filters_by_state(self):
        self.commands.propose(make_request())
        self.commands.propose(
            make_request(
                command_id="cmd_other",
                type="run.validate",
                target={"kind": "workflow", "id": "wf-2"},
                params={},
            )
        )
        self.assertEqual(len(self.commands.list_commands()), 2)
        self.assertEqual(len(self.commands.list_commands(states=["proposed"])), 2)
        self.assertEqual(len(self.commands.list_commands(states=["executed"])), 0)
        self.assertEqual(len(self.commands.list_commands(limit=1)), 1)

    # ---------- ID 前缀 ----------

    def test_new_prefixes(self):
        self.assertTrue(new_id("command").startswith("cmd_"))
        self.assertTrue(new_id("approval").startswith("apv_"))
        self.assertEqual(PREFIXES["command"], "cmd")
        self.assertEqual(PREFIXES["approval"], "apv")
        self.assertEqual(PREFIXES["event"], "evt")
        self.assertEqual(PREFIXES["run"], "run")
        self.assertEqual(PREFIXES["stage"], "stg")
        self.assertEqual(PREFIXES["attempt"], "att")
        self.assertEqual(PREFIXES["agent"], "agent")
        self.assertTrue(new_id("run").startswith("run_"))
        self.assertTrue(new_id("event").startswith("evt_"))

    # ---------- 分类表封闭性 ----------

    def test_classification_tables_are_closed(self):
        self.assertEqual(
            set(FORBIDDEN.keys()) & set(RISK.keys()),
            set(),
        )
        self.assertEqual(
            set(REGISTERED_REFUSED.keys()) & set(RISK.keys()),
            set(),
        )
        self.assertEqual(
            set(FORBIDDEN.keys()) & set(REGISTERED_REFUSED.keys()),
            set(),
        )
        self.assertEqual(len(COMMAND_STATES), 9)
        self.assertEqual(set(EVENT_BY_STATE.keys()), set(COMMAND_STATES) - {"proposed"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
