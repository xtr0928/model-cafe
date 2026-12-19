#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mustFix 闭环的验收测试（契约第 6 节；v6 第 5.4 节第 2 条）。

运行：python3 tests/test_m4_mustfix.py

覆盖：
- 正常闭环：评审给 id，逐条 fixed，验证 closed，门禁放行；
- 缺 id：平台生成 MF-<stage_id 末 6 位>-<n> 并放进 generated；
- 重复 id：算错，错误信息带 id；
- rejected 缺 reason 或缺 evidence：算错，错误信息带 id；
- 漏回应一条：unanswered 里有该 id，门禁拦下；
- 验证判 open：open 里有该 id，门禁拦下；
- 空 mustFix（空数组与缺字段两种）：算错，不允许「没问题」通过；
- 回应里出现评审没有的 id：算错；
- 判定缺一条、判定 id 不认识：算错。

不落盘，全在内存里跑。
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from runner.mustfix import (  # noqa: E402
    check_responses,
    check_verdicts,
    gate,
    parse_review,
)

STAGE_ID = "stg_01HZY3ABCDEF9"


def _review(*items):
    return {"mustFix": list(items)}


def _item(mfid, **kwargs):
    data = {
        "id": mfid,
        "location": "model.py:42",
        "problem": "参数没做单位换算",
        "requirement": "改成 SI 单位并补测试",
    }
    data.update(kwargs)
    return data


def _errors_text(result):
    return " ".join(str(e) for e in result["errors"])


class ParseReviewCase(unittest.TestCase):
    """契约第 6 节：parse_review。"""

    def test_normal_review_keeps_items(self):
        parsed = parse_review(_review(_item("MF-1"), _item("MF-2")), stage_id=STAGE_ID)
        self.assertEqual(parsed["errors"], [])
        self.assertEqual([i["id"] for i in parsed["items"]], ["MF-1", "MF-2"])
        self.assertEqual(parsed["generated"], [])
        self.assertEqual(parsed["items"][0]["location"], "model.py:42")
        self.assertEqual(parsed["items"][0]["requirement"], "改成 SI 单位并补测试")

    def test_missing_id_generated(self):
        payload = _review(_item("MF-1"), {"location": "a.py:1", "problem": "缺空值检查"},
                          {"location": "b.py:2", "problem": "命名不一致"})
        parsed = parse_review(payload, stage_id=STAGE_ID)
        self.assertEqual(parsed["errors"], [])
        self.assertEqual(len(parsed["generated"]), 2)
        suffix = STAGE_ID[-6:]
        self.assertEqual(parsed["generated"][0], "MF-%s-1" % (suffix,))
        self.assertEqual(parsed["generated"][1], "MF-%s-2" % (suffix,))
        self.assertEqual([i["id"] for i in parsed["items"]],
                         ["MF-1", "MF-%s-1" % (suffix,), "MF-%s-2" % (suffix,)])

    def test_generated_id_uses_stage_tail(self):
        parsed = parse_review(_review({"problem": "问题"}), stage_id="abcdef")
        self.assertEqual(parsed["generated"], ["MF-abcdef-1"])

    def test_duplicate_id_is_error(self):
        parsed = parse_review(_review(_item("MF-1"), _item("MF-1")), stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])
        self.assertIn("MF-1", _errors_text(parsed))

    def test_duplicate_generated_id_avoids_collision(self):
        # 评审自己用了 MF-<suffix>-1，平台生成时必须躲开
        suffix = STAGE_ID[-6:]
        parsed = parse_review(
            _review(_item("MF-%s-1" % (suffix,)), {"problem": "问题"}),
            stage_id=STAGE_ID)
        self.assertEqual(parsed["generated"], ["MF-%s-2" % (suffix,)])
        self.assertEqual(parsed["errors"], [])

    def test_empty_mustfix_rejected(self):
        parsed = parse_review(_review(), stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])
        self.assertEqual(parsed["items"], [])
        self.assertIn("mustFix", _errors_text(parsed))

    def test_missing_mustfix_field_rejected(self):
        parsed = parse_review({"summary": "没问题"}, stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])
        self.assertEqual(parsed["items"], [])
        self.assertEqual(parsed["generated"], [])

    def test_mustfix_not_a_list_rejected(self):
        parsed = parse_review({"mustFix": {"id": "MF-1"}}, stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])
        self.assertEqual(parsed["items"], [])

    def test_payload_not_object_rejected(self):
        parsed = parse_review([], stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])
        self.assertEqual(parsed["items"], [])

    def test_item_not_object_rejected(self):
        parsed = parse_review({"mustFix": ["MF-1"]}, stage_id=STAGE_ID)
        self.assertTrue(parsed["errors"])


class CheckResponsesCase(unittest.TestCase):
    """契约第 6 节：check_responses。"""

    def setUp(self):
        self.items = [_item("MF-1"), _item("MF-2")]

    def test_all_answered(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed", "evidence": "commit abc"},
            {"id": "MF-2", "status": "fixed"},
        ])
        self.assertTrue(result["ok"])
        self.assertEqual(result["unanswered"], [])
        self.assertEqual(result["invalid"], [])
        self.assertEqual(result["errors"], [])

    def test_missing_one_response(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
        ])
        self.assertFalse(result["ok"])
        self.assertEqual(result["unanswered"], ["MF-2"])

    def test_rejected_without_evidence(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "rejected", "reason": "设计上不改"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-2", _errors_text(result))
        self.assertIn("evidence", _errors_text(result))
        self.assertIn("MF-2", result["invalid"])
        self.assertEqual(result["unanswered"], [])

    def test_rejected_without_reason(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "rejected", "evidence": "见 issue 12"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-2", _errors_text(result))
        self.assertIn("reason", _errors_text(result))

    def test_rejected_with_reason_and_evidence_ok(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "rejected", "reason": "超出范围", "evidence": "issue 12"},
        ])
        self.assertTrue(result["ok"])
        self.assertEqual(result["errors"], [])

    def test_unknown_id_in_response(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "fixed"},
            {"id": "MF-9", "status": "fixed"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-9", _errors_text(result))

    def test_illegal_status(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "done"},
            {"id": "MF-2", "status": "fixed"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-1", _errors_text(result))

    def test_duplicate_response(self):
        result = check_responses(self.items, [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "fixed"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-1", _errors_text(result))


class CheckVerdictsCase(unittest.TestCase):
    """契约第 6 节：check_verdicts。"""

    def setUp(self):
        self.items = [_item("MF-1"), _item("MF-2")]

    def test_all_closed(self):
        result = check_verdicts(self.items, [
            {"id": "MF-1", "verdict": "closed"},
            {"id": "MF-2", "verdict": "closed"},
        ])
        self.assertTrue(result["ok"])
        self.assertEqual(result["open"], [])
        self.assertEqual(result["missing"], [])

    def test_one_open(self):
        result = check_verdicts(self.items, [
            {"id": "MF-1", "verdict": "closed"},
            {"id": "MF-2", "verdict": "open"},
        ])
        self.assertFalse(result["ok"])
        self.assertEqual(result["open"], ["MF-2"])

    def test_missing_verdict(self):
        result = check_verdicts(self.items, [{"id": "MF-1", "verdict": "closed"}])
        self.assertFalse(result["ok"])
        self.assertEqual(result["missing"], ["MF-2"])

    def test_unknown_id(self):
        result = check_verdicts(self.items, [
            {"id": "MF-1", "verdict": "closed"},
            {"id": "MF-2", "verdict": "closed"},
            {"id": "MF-3", "verdict": "closed"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-3", _errors_text(result))

    def test_illegal_verdict(self):
        result = check_verdicts(self.items, [
            {"id": "MF-1", "verdict": "maybe"},
            {"id": "MF-2", "verdict": "closed"},
        ])
        self.assertFalse(result["ok"])
        self.assertIn("MF-1", _errors_text(result))


class GateCase(unittest.TestCase):
    """契约第 6 节：gate。"""

    def setUp(self):
        self.items = [_item("MF-1"), _item("MF-2")]
        self.responses = [
            {"id": "MF-1", "status": "fixed", "evidence": "commit abc"},
            {"id": "MF-2", "status": "fixed"},
        ]
        self.verdicts = [
            {"id": "MF-1", "verdict": "closed"},
            {"id": "MF-2", "verdict": "closed"},
        ]

    def test_gate_passes(self):
        result = gate(self.items, self.responses, self.verdicts)
        self.assertTrue(result["ok"])
        self.assertEqual(result["open"], [])
        self.assertEqual(result["unanswered"], [])
        self.assertTrue(result["reason"])

    def test_gate_blocks_on_unanswered(self):
        result = gate(self.items, self.responses[:1], self.verdicts)
        self.assertFalse(result["ok"])
        self.assertEqual(result["unanswered"], ["MF-2"])
        self.assertIn("MF-2", result["reason"])

    def test_gate_blocks_on_open(self):
        verdicts = [
            {"id": "MF-1", "verdict": "closed"},
            {"id": "MF-2", "verdict": "open"},
        ]
        result = gate(self.items, self.responses, verdicts)
        self.assertFalse(result["ok"])
        self.assertEqual(result["open"], ["MF-2"])
        self.assertIn("MF-2", result["reason"])

    def test_gate_blocks_on_invalid_response(self):
        responses = [
            {"id": "MF-1", "status": "fixed"},
            {"id": "MF-2", "status": "rejected", "reason": "不改"},
        ]
        result = gate(self.items, responses, self.verdicts)
        self.assertFalse(result["ok"])
        self.assertIn("MF-2", result["reason"])

    def test_gate_blocks_on_empty_review(self):
        result = gate([], [], [])
        self.assertFalse(result["ok"])
        self.assertTrue(result["reason"])

    def test_gate_end_to_end_with_generated_ids(self):
        parsed = parse_review(_review({"problem": "问题一"}, {"problem": "问题二"}),
                              stage_id=STAGE_ID)
        self.assertEqual(parsed["errors"], [])
        ids = [i["id"] for i in parsed["items"]]
        responses = [{"id": i, "status": "fixed", "evidence": "ok"} for i in ids]
        verdicts = [{"id": i, "verdict": "closed"} for i in ids]
        result = gate(parsed["items"], responses, verdicts)
        self.assertTrue(result["ok"])
        self.assertEqual(result["unanswered"], [])
        self.assertEqual(result["open"], [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
