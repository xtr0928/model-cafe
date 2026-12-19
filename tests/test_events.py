#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""事件中心验收测试（契约第 3、4、5 节）。

运行：python3 tests/test_events.py

所有产物都落在临时目录，不往工作区里写运行产物。
"""

import copy
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.ids import CROCKFORD_ALPHABET, PREFIXES, new_id  # noqa: E402
from core.events import (  # noqa: E402
    EVENT_FIELDS,
    MAX_EVENT_BYTES,
    SCHEMA_VERSION,
    EventStore,
    redact,
)

SECRET_KEY = "sk-" + "A" * 24
SECRET_BEARER = "Bearer zzzSECRETVALUE0123456789"


class EventStoreCase(unittest.TestCase):
    """每个用例一个临时 data_dir。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-events-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.store = EventStore(self.data_dir)

    def tearDown(self):
        try:
            self.store.close()
        except Exception:
            pass
        shutil.rmtree(self.tmp, ignore_errors=True)

    def mirror_file(self, run_id=None):
        if run_id is None:
            return os.path.join(self.data_dir, "runs", "_platform", "events.jsonl")
        return os.path.join(self.data_dir, "runs", run_id, "events.jsonl")

    # ---------- 验收 1 ----------

    def test_append_100_seq_strictly_increases(self):
        seqs = []
        for index in range(100):
            event = self.store.append(
                "tool.call.started", run_id="run-x", payload={"i": index}
            )
            seqs.append(event.seq)
        self.assertEqual(len(set(seqs)), 100, "seq 出现重复")
        self.assertEqual(seqs, sorted(seqs), "seq 不是递增的")
        self.assertTrue(all(b > a for a, b in zip(seqs, seqs[1:])), "seq 不是严格递增")
        self.assertEqual(self.store.last_seq(), 100)
        self.assertEqual(len(self.store.read()), 100)

    # ---------- 验收 2 ----------

    def test_field_order_matches_event_fields(self):
        event = self.store.append("run.started", run_id="run-x", payload={"a": 1})
        self.assertEqual(tuple(event.to_dict().keys()), EVENT_FIELDS)
        self.assertEqual(event.schema, SCHEMA_VERSION)

        path = self.mirror_file("run-x")
        with open(path, "r", encoding="utf-8") as handle:
            lines = [line for line in handle.read().splitlines() if line.strip()]
        self.assertEqual(len(lines), 1)
        obj = json.loads(lines[0])
        self.assertEqual(tuple(obj.keys()), EVENT_FIELDS)

        # 多条事件下每一行的键顺序都一致。
        for index in range(3):
            self.store.append("agent.text", run_id="run-x", payload={"i": index})
        with open(path, "r", encoding="utf-8") as handle:
            for line in handle:
                if line.strip():
                    self.assertEqual(tuple(json.loads(line).keys()), EVENT_FIELDS)

    # ---------- 验收 3 ----------

    def test_oversized_payload_is_truncated(self):
        big = "x" * 60000
        event = self.store.append(
            "agent.text", run_id="run-big", payload={"blob": big}
        )
        self.assertTrue(event.payload["__truncated__"])
        self.assertEqual(
            set(event.payload.keys()), {"__truncated__", "bytes", "sha256", "head"}
        )
        self.assertIsInstance(event.payload["bytes"], int)
        self.assertGreater(event.payload["bytes"], MAX_EVENT_BYTES)
        self.assertEqual(len(event.payload["sha256"]), 64)
        self.assertEqual(len(event.payload["head"]), 2000)

        # 顶层 11 个字段不变，顺序也不变。
        self.assertEqual(tuple(event.to_dict().keys()), EVENT_FIELDS)
        self.assertEqual(event.schema, SCHEMA_VERSION)
        self.assertEqual(event.run_id, "run-big")

        # 落盘的事实库里也是截断后的 payload。
        stored = self.store.read_run("run-big")[0]
        self.assertTrue(stored.payload["__truncated__"])
        self.assertEqual(stored.payload["sha256"], event.payload["sha256"])
        self.assertNotIn(big, json.dumps(stored.to_dict(), ensure_ascii=False))
        # 截断发生在哈希链计算之前：大事件也必须通过链校验
        report = self.store.verify()
        self.assertTrue(report["chain_ok"], report["chain_errors"])

    # ---------- 验收 4 ----------

    def test_redaction_on_write_and_input_untouched(self):
        payload = {
            "api_key": "literal-key-value",
            "token": "literal-token-value",
            "access_token": "literal-access-token",
            "refresh_token": "literal-refresh-token",
            "Authorization": "literal-authorization",
            "password": "literal-password",
            "nested": {"secret": "literal-secret", "safe": "keep-me"},
            "note": SECRET_KEY,
            "header": SECRET_BEARER,
        }
        snapshot = copy.deepcopy(payload)

        event = self.store.append("tool.call.started", run_id="run-redact", payload=payload)

        self.assertEqual(payload, snapshot, "入参对象被修改了")
        self.assertNotEqual(event.payload, payload)

        stored = self.store.read_run("run-redact")[0].payload
        self.assertEqual(stored["api_key"], "***")
        self.assertEqual(stored["token"], "***")
        self.assertEqual(stored["access_token"], "***")
        self.assertEqual(stored["refresh_token"], "***")
        self.assertEqual(stored["Authorization"], "***")
        self.assertEqual(stored["password"], "***")
        self.assertEqual(stored["nested"]["secret"], "***")
        self.assertEqual(stored["nested"]["safe"], "keep-me")
        self.assertEqual(stored["note"], "***")
        self.assertEqual(stored["header"], "Bearer ***")

        with open(self.mirror_file("run-redact"), "r", encoding="utf-8") as handle:
            text = handle.read()
        self.assertNotIn(SECRET_KEY, text)
        self.assertNotIn("literal-key-value", text)
        self.assertNotIn("literal-token-value", text)
        self.assertNotIn("literal-access-token", text)
        self.assertNotIn("literal-refresh-token", text)
        self.assertNotIn("literal-authorization", text)
        self.assertNotIn("literal-password", text)
        self.assertNotIn("literal-secret", text)
        self.assertNotIn("zzzSECRETVALUE0123456789", text)
        self.assertIn("***", text)

    def test_word_matched_keys_masked_and_usage_keys_kept(self):
        """3.4 新口径：整词命中才打码；用量与计数类键名原样保留。"""
        masked = {
            "api_key": "v-api-key",
            "access_token": "v-access-token",
            "refresh_token": "v-refresh-token",
            "Authorization": "v-authorization",
            "password": "v-password",
            "apiKey": "v-camel-api-key",
            "secret": "v-secret",
            "credential": "v-credential",
        }
        kept = {
            "input_tokens": 11,
            "output_tokens": 22,
            "token_count": 33,
            "monkey": "banana",
            "inputTokens": 44,
            "tokenCount": 55,
            "total_tokens": 66,
            "usage_limit": 77,
        }
        payload = dict(masked)
        payload.update(kept)
        snapshot = copy.deepcopy(payload)

        self.store.append("agent.text", run_id="run-words", payload=payload)
        self.assertEqual(payload, snapshot, "入参对象被修改了")

        stored = self.store.read_run("run-words")[0].payload
        for key in masked:
            self.assertEqual(stored[key], "***", "键 %s 应该被打码" % key)
        for key, value in kept.items():
            self.assertEqual(stored[key], value, "键 %s 不该被脱敏" % key)

        # 落盘的 JSONL 也要符合同一口径。
        with open(self.mirror_file("run-words"), "r", encoding="utf-8") as handle:
            text = handle.read()
        for value in masked.values():
            self.assertNotIn(value, text)
        self.assertIn('"input_tokens":11', text)
        self.assertIn('"output_tokens":22', text)
        self.assertIn('"token_count":33', text)
        self.assertIn('"monkey":"banana"', text)

    # ---------- 验收 5 ----------

    def test_seq_continues_after_reopen(self):
        for index in range(5):
            self.store.append("run.started", run_id="run-x", payload={"i": index})
        self.assertEqual(self.store.last_seq(), 5)
        self.store.close()

        reopened = EventStore(self.data_dir)
        try:
            self.assertEqual(reopened.last_seq(), 5)
            event = reopened.append("run.finished", run_id="run-x")
            self.assertEqual(event.seq, 6)
            self.assertEqual(reopened.last_seq(), 6)
            seqs = [e.seq for e in reopened.read()]
            self.assertEqual(seqs, [1, 2, 3, 4, 5, 6])
        finally:
            reopened.close()

    # ---------- 验收 6 ----------

    def test_verify_ok_and_duplicate_detection(self):
        for index in range(4):
            self.store.append("run.started", run_id="run-x", payload={"i": index})
        report = self.store.verify()
        self.assertTrue(report["ok"], report)
        self.assertEqual(report["count"], 4)
        self.assertTrue(report["seq_monotonic"])
        self.assertEqual(report["duplicate_ids"], [])
        self.assertEqual(report["mirror_mismatch"], [])
        self.assertEqual(report["mirror_count"], 4)

        # 人为往事实库插一条重复 event_id。
        db_path = os.path.join(self.data_dir, "platform.db")
        conn = sqlite3.connect(db_path)
        try:
            conn.execute("DROP INDEX IF EXISTS idx_events_event_id")
            row = conn.execute(
                "SELECT event_id, seq, ts, type, actor, payload, schema FROM events "
                "ORDER BY seq ASC LIMIT 1"
            ).fetchone()
            conn.execute(
                """
                INSERT INTO events
                    (seq, event_id, ts, type, run_id, stage_id, attempt_id, agent_id,
                     actor, payload, schema)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    999,
                    row[0],
                    row[2],
                    "run.started",
                    "run-x",
                    None,
                    None,
                    None,
                    row[4],
                    row[5],
                    row[6],
                ),
            )
            conn.commit()
        finally:
            conn.close()

        report = self.store.verify()
        self.assertFalse(report["ok"], report)
        self.assertTrue(report["duplicate_ids"], report)
        self.assertEqual(len(report["duplicate_ids"]), 1)

    # ---------- 验收 6b：防篡改哈希链 ----------

    def test_verify_detects_tampered_event_content(self):
        for index in range(3):
            self.store.append("run.started", run_id="run-chain", payload={"i": index})
        report = self.store.verify()
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["chain_ok"], report)
        self.assertTrue(str(report["chain_head"]).startswith("sha256:"))

        db_path = os.path.join(self.data_dir, "platform.db")
        conn = sqlite3.connect(db_path)
        try:
            conn.execute(
                "UPDATE events SET payload = ? WHERE seq = 2",
                (json.dumps({"i": 999}),),
            )
            conn.commit()
        finally:
            conn.close()

        tampered = self.store.verify()
        self.assertFalse(tampered["ok"], tampered)
        self.assertFalse(tampered["chain_ok"], tampered)
        self.assertTrue(any(
            item.get("reason") == "content_hash_mismatch"
            for item in tampered["chain_errors"]
        ), tampered["chain_errors"])

    def test_mirror_failure_event_is_in_hash_chain(self):
        from pathlib import Path
        original = self.store.mirror_path
        self.store.mirror_path = lambda run_id: Path("/dev/null/cafe-no-such-dir/events.jsonl")
        try:
            self.store.append("run.started", run_id="run-mirror-fail", payload={"a": 1})
        finally:
            self.store.mirror_path = original
        events = self.store.read_run("run-mirror-fail")
        self.assertTrue(any(e.type == "mirror.failed" for e in events))
        report = self.store.verify()
        self.assertTrue(report["chain_ok"], report["chain_errors"])

    def test_chain_head_anchor_checks_prefix_and_detects_tamper(self):
        import json as _json
        for index in range(3):
            self.store.append("run.started", run_id="run-anchor", payload={"i": index})
        anchor_path = os.path.join(self.data_dir, "external-anchor.json")
        anchor = self.store.write_chain_anchor(anchor_path)
        self.assertEqual(anchor["event_count"], 3)
        self.assertEqual(anchor["last_seq"], 3)

        # 继续追加事件：锚点覆盖的是前缀，不应失效
        self.store.append("run.started", run_id="run-anchor", payload={"i": 3})
        report = self.store.verify(anchor_path=anchor_path)
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["anchor_checked"])
        self.assertTrue(report["anchor_ok"])
        self.assertEqual(report["anchor_seq"], 3)

        # 锚点链头被改：verify 必须失败
        tampered = _json.loads(open(anchor_path, encoding="utf-8").read())
        tampered["chain_head"] = "sha256:" + "1" * 64
        with open(anchor_path, "w", encoding="utf-8") as fh:
            _json.dump(tampered, fh)
        bad = self.store.verify(anchor_path=anchor_path)
        self.assertFalse(bad["ok"], bad)
        self.assertFalse(bad["anchor_ok"], bad)
        self.assertIn("锚点链头", bad["anchor_error"])

    # ---------- 验收 7 ----------

    def test_null_run_id_goes_to_platform_mirror(self):
        self.store.append("project.detected", payload={"ok": True})
        path = self.mirror_file(None)
        self.assertTrue(os.path.exists(path), path)
        with open(path, "r", encoding="utf-8") as handle:
            obj = json.loads(handle.readline())
        self.assertIsNone(obj["run_id"])
        self.assertEqual(obj["type"], "project.detected")
        self.assertEqual(tuple(obj.keys()), EVENT_FIELDS)

        # 空字符串 run_id 也落到 _platform。
        self.store.append("project.initialized", run_id="", payload={"ok": True})
        with open(path, "r", encoding="utf-8") as handle:
            self.assertEqual(len([l for l in handle if l.strip()]), 2)


class IdsCase(unittest.TestCase):
    # ---------- 验收 8 ----------

    def test_new_id_shape_and_order(self):
        for kind, prefix in PREFIXES.items():
            value = new_id(kind)
            self.assertTrue(value.startswith(prefix + "_"), value)
            body = value[len(prefix) + 1 :]
            self.assertEqual(len(body), 26, value)
            for char in body:
                self.assertIn(char, CROCKFORD_ALPHABET, value)

    def test_new_id_unique_within_same_millisecond(self):
        values = [new_id("event") for _ in range(1000)]
        self.assertEqual(len(set(values)), 1000)

    def test_new_id_lexicographic_order_follows_time(self):
        first = new_id("event")
        time.sleep(0.005)
        second = new_id("event")
        self.assertLess(first, second, "后生成的 ID 字典序没有更大")

    def test_new_id_rejects_unknown_kind(self):
        with self.assertRaises(KeyError):
            new_id("nope")


class RedactCase(unittest.TestCase):
    def test_redact_returns_new_object(self):
        source = {"api_key": "abc", "list": ["sk-abcdefghij", 1], "n": None}
        snapshot = copy.deepcopy(source)
        out = redact(source)
        self.assertEqual(source, snapshot)
        self.assertIsNot(out, source)
        self.assertEqual(out["api_key"], "***")
        self.assertEqual(out["list"][0], "***")
        self.assertEqual(out["list"][1], 1)
        self.assertIsNone(out["n"])


class RedactWordCase(unittest.TestCase):
    """脱敏函数本身的口径（不经过落盘）。"""

    def test_masked_keys(self):
        for key in (
            "api_key",
            "access_token",
            "refresh_token",
            "Authorization",
            "password",
            "secret",
            "credential",
            "apiKey",
            "X-Api-Key",
            "auth.token",
        ):
            self.assertEqual(redact({key: "v"})[key], "***", key)

    def test_kept_keys(self):
        for key, value in (
            ("input_tokens", 11),
            ("output_tokens", 22),
            ("token_count", 33),
            ("monkey", "banana"),
            ("inputTokens", 44),
            ("tokenCount", 55),
            ("total_tokens", 66),
            ("max_tokens", 77),
            ("quota", 88),
        ):
            self.assertEqual(redact({key: value})[key], value, key)

    def test_string_rules_unchanged(self):
        out = redact({"a": "sk-ABCDEFGH12345678", "b": "Bearer TOKENVALUE123"})
        self.assertEqual(out["a"], "***")
        self.assertEqual(out["b"], "Bearer ***")


class ErrorsCase(unittest.TestCase):
    def test_platform_error_to_dict(self):
        err = PlatformError(
            ErrorCategory.TIMEOUT, "超时了", retryable=True, details={"phase": "turn"}
        )
        data = err.to_dict()
        self.assertEqual(
            tuple(data.keys()), ("category", "message", "retryable", "details")
        )
        self.assertEqual(data["category"], "timeout")
        self.assertEqual(data["message"], "超时了")
        self.assertTrue(data["retryable"])
        self.assertEqual(data["details"], {"phase": "turn"})
        self.assertEqual(str(err), "超时了")

    def test_category_accepts_string(self):
        err = PlatformError("io_error", "坏盘")
        self.assertEqual(err.category, ErrorCategory.IO_ERROR)
        self.assertEqual(err.to_dict()["category"], "io_error")


class ImportPathCase(unittest.TestCase):
    def test_importable_from_platform_dir(self):
        """platform/ 目录进 sys.path 后，别的模块能直接 import core.events。"""
        code = (
            "import sys; sys.path.insert(0, %r); "
            "from core.events import EventStore, EVENT_FIELDS; "
            "from core.errors import PlatformError; "
            "from core.ids import new_id; "
            "print(len(EVENT_FIELDS), new_id('event').split('_')[0])"
            % (os.path.join(ROOT, "platform"),)
        )
        proc = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(proc.stdout.strip(), "11 evt")


if __name__ == "__main__":
    unittest.main(verbosity=2)
