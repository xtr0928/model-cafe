#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M7-T4 归因与统计的测试。

运行：python3 tests/test_m7_usage.py
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))
if str(ROOT / "tests") not in sys.path:
    sys.path.insert(0, str(ROOT / "tests"))

from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from providers.usage import aggregate, aggregate_db  # noqa: E402


def ev(etype, attempt_id, payload):
    return {"type": etype, "attempt_id": attempt_id, "payload": payload}


def dispatch(attempt_id, harness, provider, model, applied=None):
    return ev("stage.dispatched", attempt_id, {
        "harness": harness, "provider": provider, "model": model,
        "model_requested": model, "model_applied": applied,
    })


def result_written(attempt_id, *, applied=None, status="succeeded", usage=None):
    payload = {"status": status, "model_applied": applied}
    if usage is not None:
        payload["usage"] = usage
    return ev("stage.result.written", attempt_id, payload)


def ended(attempt_id, end_reason="completed"):
    return ev("attempt.state.changed", attempt_id, {"to": "ended", "end_reason": end_reason})


class AggregateCase(unittest.TestCase):
    def test_two_harness_triples_are_two_groups(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "kimi-code/k3.1-pro", "kimi-code/k3.1-pro"),
            result_written("att_1", applied="kimi-code/k3.1-pro"),
            ended("att_1"),
            dispatch("att_2", "zcode", "bigmodel", "GLM-5.3-Flash", "GLM-5.3-Flash"),
            result_written("att_2", applied="GLM-5.3-Flash"),
            ended("att_2"),
        ]
        groups = aggregate(events)
        self.assertEqual(len(groups), 2)
        self.assertTrue(all(set(g["identity"]) == {"harness", "provider", "model"}
                            for g in groups))
        self.assertEqual({g["identity"]["harness"] for g in groups}, {"kimi", "zcode"})

    def test_same_harness_different_model_is_two_groups(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "kimi-code/k3.1-pro", "kimi-code/k3.1-pro"),
            result_written("att_1", applied="kimi-code/k3.1-pro"),
            dispatch("att_2", "kimi", "moonshot", "kimi-code/k3", "kimi-code/k3"),
            result_written("att_2", applied="kimi-code/k3"),
        ]
        groups = aggregate(events)
        self.assertEqual(len(groups), 2)
        self.assertEqual({g["identity"]["model"] for g in groups},
                         {"kimi-code/k3.1-pro", "kimi-code/k3"})

    def test_missing_usage_is_unknown_string_not_zero(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "m1", "m1"),
            result_written("att_1", applied="m1"),
        ]
        groups = aggregate(events)
        self.assertEqual(groups[0]["usage"], "unknown")
        self.assertNotEqual(groups[0]["usage"], 0)
        self.assertIsNotNone(groups[0]["usage"])

    def test_partial_usage_marks_partial(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "m1", "m1"),
            result_written("att_1", applied="m1", usage={"input_tokens": 5, "output_tokens": 3}),
            dispatch("att_2", "kimi", "moonshot", "m1", "m1"),
            result_written("att_2", applied="m1"),
        ]
        groups = aggregate(events)
        self.assertEqual(len(groups), 1)
        self.assertTrue(groups[0]["usage_partial"])
        self.assertEqual(groups[0]["usage"], "unknown")

    def test_usage_is_summed_when_all_present(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "m1", "m1"),
            result_written("att_1", applied="m1", usage={"input_tokens": 5, "output_tokens": 3}),
            dispatch("att_2", "kimi", "moonshot", "m1", "m1"),
            result_written("att_2", applied="m1", usage={"input_tokens": 7, "output_tokens": 2}),
        ]
        groups = aggregate(events)
        self.assertEqual(groups[0]["usage"], {"input_tokens": 12, "output_tokens": 5})
        self.assertFalse(groups[0]["usage_partial"])

    def test_failed_attempt_counted_as_failed_not_succeeded(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "m1", "m1"),
            result_written("att_1", applied="m1"),
            ended("att_1"),
            dispatch("att_2", "kimi", "moonshot", "m1", "m1"),
            ev("failure.classified", "att_2", {"category": "usage_limit"}),
            ended("att_2", "usage_limit"),
        ]
        groups = aggregate(events)
        self.assertEqual(groups[0]["attempts"], 2)
        self.assertEqual(groups[0]["succeeded"], 1)
        self.assertEqual(groups[0]["failed"], 1)

    def test_unknown_identity_is_not_dropped(self):
        events = [ev("attempt.state.changed", "att_x", {"to": "ended", "end_reason": "error"})]
        groups = aggregate(events)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["identity"],
                         {"harness": "unknown", "provider": "unknown", "model": "unknown"})
        self.assertEqual(groups[0]["attempts"], 1)

    def test_order_is_stable_under_shuffle(self):
        events = [
            dispatch("att_1", "zcode", "bigmodel", "mz", "mz"),
            result_written("att_1", applied="mz"),
            dispatch("att_2", "kimi", "moonshot", "mk", "mk"),
            result_written("att_2", applied="mk"),
            dispatch("att_3", "mcode", "minimax", "mm", "mm"),
            result_written("att_3", applied="mm"),
        ]
        forward = aggregate(events)
        backward = aggregate(list(reversed(events)))
        self.assertEqual(forward, backward)
        self.assertEqual([g["identity"]["harness"] for g in forward],
                         ["kimi", "mcode", "zcode"])

    def test_model_prefers_applied_and_counts_mismatch(self):
        events = [
            dispatch("att_1", "kimi", "moonshot", "declared-model", "applied-model"),
            result_written("att_1", applied="applied-model"),
            dispatch("att_2", "kimi", "moonshot", "applied-model", "applied-model"),
            result_written("att_2", applied="applied-model"),
        ]
        groups = aggregate(events)
        self.assertEqual(len(groups), 1)
        self.assertEqual(groups[0]["identity"]["model"], "applied-model")
        self.assertEqual(groups[0]["model_declared_mismatch"], 1)
        self.assertEqual(groups[0]["attempts"], 2)


class DbCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="m7u-db-"))
        self.data = self.tmp / "data"
        self.store = EventStore(str(self.data))
        self.store.append("stage.dispatched", attempt_id="att_1",
                          payload={"harness": "kimi", "provider": "moonshot",
                                   "model": "m1", "model_requested": "m1"})
        self.store.append("stage.result.written", attempt_id="att_1",
                          payload={"status": "succeeded", "model_applied": "m1",
                                   "usage": {"input_tokens": 1, "output_tokens": 2}})
        self.store.close()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_aggregate_and_readonly(self):
        db = self.data / "platform.db"
        before = hashlib.sha256(db.read_bytes()).hexdigest()
        groups = aggregate_db(db)
        after = hashlib.sha256(db.read_bytes()).hexdigest()
        self.assertEqual(before, after)
        self.assertEqual(groups[0]["identity"]["harness"], "kimi")
        self.assertEqual(groups[0]["usage"], {"input_tokens": 1, "output_tokens": 2})

    def test_missing_db_raises_precondition(self):
        with self.assertRaises(PlatformError) as caught:
            aggregate_db(self.tmp / "nope.db")
        self.assertEqual(caught.exception.category.value, "precondition_failed")

    def test_db_without_events_table_raises(self):
        import sqlite3
        bad = self.tmp / "empty.db"
        conn = sqlite3.connect(str(bad))
        conn.execute("CREATE TABLE other (x INTEGER)")
        conn.commit()
        conn.close()
        with self.assertRaises(PlatformError):
            aggregate_db(bad)


class ResultAccountCase(unittest.TestCase):
    def test_result_json_has_account_and_no_secret(self):
        import test_m4_wiring as wiring
        from runner import runner as runner_mod

        base = wiring.WiringTestBase("run")
        base.setUp()
        old = os.environ.get("CAFE_ACCOUNT")
        os.environ["CAFE_ACCOUNT"] = "sk-liveFAKE0123456789abcd"
        try:
            base._patch(runner_mod.flow_mod, "load_flow",
                        lambda pkg: wiring._Flow([wiring._Node("n1", mode="edit")]))
            base.run_workflow()
            result = base.run_workflow()
            # 第二次会因工作区脏被拒；用第一次结果
        except Exception:
            result = None
        finally:
            if old is None:
                os.environ.pop("CAFE_ACCOUNT", None)
            else:
                os.environ["CAFE_ACCOUNT"] = old
            base.tearDown()
        # 单独跑一次干净环境拿结果（避免上面复跑干扰）
        base2 = wiring.WiringTestBase("run")
        base2.setUp()
        try:
            os.environ["CAFE_ACCOUNT"] = "sk-liveFAKE0123456789abcd"
            base2._patch(runner_mod.flow_mod, "load_flow",
                         lambda pkg: wiring._Flow([wiring._Node("n1", mode="edit")]))
            res = base2.run_workflow()
            doc = json.loads(Path(res["stages"][0]["result_json"]).read_text(encoding="utf-8"))
            self.assertIn("account", doc)
            self.assertIsInstance(doc["account"], str)
            self.assertNotIn("sk-liveFAKE", doc["account"])
            blob = json.dumps(doc, ensure_ascii=False)
            self.assertNotIn("sk-liveFAKE", blob)
            events = base2.events(base2.only_run_id())
            written = [e for e in events if e["type"] == "stage.result.written"][0]
            self.assertIn("account", written["payload"])
            self.assertNotIn("sk-liveFAKE", json.dumps(written["payload"], ensure_ascii=False))
        finally:
            os.environ.pop("CAFE_ACCOUNT", None)
            base2.tearDown()


if __name__ == "__main__":
    unittest.main(verbosity=1)
