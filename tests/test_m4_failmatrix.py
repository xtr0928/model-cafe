#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""失败矩阵的验收测试（契约第 7 节）。

运行：python3 tests/test_m4_failmatrix.py

覆盖：
- 契约 7.1 的表逐字照抄：键名、动作、可重试、事件、终态；
- 表里每一行都能被 describe，且描述出来的字段与表一致；
- 表里没有的分类落到 unknown，且带 unknown 标记、动作 stop、终态 failed、
  不可重试、事件 failure.classified（不允许吞掉失败）；
- terminal 取值合法：只允许 failed / blocked / waiting_human / None；
- 每个失败类别都有事件类型；
- 不允许「卡住不动」：terminal 为 None 的行必须写明下一步动作；
- 重试类的行有 max_retries。

所有断言都在内存里跑，不往工作区里写运行产物。
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner.failmatrix import (  # noqa: E402
    EVENT_TYPES,
    FAILURE_MATRIX,
    NEXT_ACTION,
    TERMINAL_VALUES,
    UNKNOWN_CATEGORY,
    UNKNOWN_ROW,
    classify,
    describe,
    validate,
)

#: 契约 7.1 的原表：键名与取值照抄，独立抄一遍当基准。
CONTRACT_TABLE = {
    "baseline_not_a_repo": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "workspace_dirty": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "flow_invalid": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "binding_missing_role": {
        "action": "reject",
        "retryable": False,
        "event": "run.rejected",
        "terminal": "failed",
    },
    "harness_missing": {
        "action": "reject",
        "retryable": False,
        "event": "preflight.blocked",
        "terminal": "blocked",
    },
    "preflight_blocked": {
        "action": "reject",
        "retryable": False,
        "event": "preflight.blocked",
        "terminal": "blocked",
    },
    "handshake_timeout": {
        "action": "kill_retry",
        "retryable": True,
        "event": "failure.classified",
        "terminal": None,
    },
    "turn_timeout": {
        "action": "cancel_retry",
        "retryable": True,
        "event": "failure.classified",
        "terminal": None,
    },
    "usage_limit": {
        "action": "stop",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "blocked",
    },
    "permission_denied": {
        "action": "fail_stage",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "failed",
    },
    "readonly_violation": {
        "action": "fail_stage",
        "retryable": False,
        "event": "readonly.violation",
        "terminal": "failed",
    },
    "artifact_schema": {
        "action": "retry_once",
        "retryable": True,
        "event": "artifact.rejected",
        "terminal": None,
    },
    "mustfix_open": {
        "action": "block_gate",
        "retryable": False,
        "event": "mustfix.gate.blocked",
        "terminal": "blocked",
    },
    "sync_unknown": {
        "action": "hold",
        "retryable": False,
        "event": "outbox.sync_unknown",
        "terminal": None,
    },
    "human_not_decided": {
        "action": "wait",
        "retryable": False,
        "event": "failure.classified",
        "terminal": "waiting_human",
    },
}

#: 重试类的行：action → max_retries。
RETRY_ACTIONS = {"retry_once": 1, "kill_retry": 1, "cancel_retry": 1}


class MatrixTableCase(unittest.TestCase):
    """表本身：键名与取值照抄契约 7.1。"""

    def test_keys_match_contract(self):
        self.assertEqual(sorted(FAILURE_MATRIX), sorted(CONTRACT_TABLE))

    def test_row_values_match_contract(self):
        for name, expected in CONTRACT_TABLE.items():
            row = FAILURE_MATRIX[name]
            for field, value in expected.items():
                self.assertEqual(
                    row[field], value, "%s 的 %s 与契约不一致" % (name, field)
                )

    def test_retry_rows_have_max_retries(self):
        for name, row in FAILURE_MATRIX.items():
            action = row["action"]
            if action in RETRY_ACTIONS:
                self.assertEqual(
                    row.get("max_retries"),
                    RETRY_ACTIONS[action],
                    "%s 的 max_retries 不对" % (name,),
                )
            elif row.get("retryable"):
                self.fail("%s 可重试但没有 max_retries" % (name,))

    def test_no_extra_row_keys(self):
        """除了 max_retries，行里不许多出别的键。"""
        allowed = {"action", "retryable", "event", "terminal", "max_retries"}
        for name, row in FAILURE_MATRIX.items():
            self.assertTrue(set(row).issubset(allowed), "%s 有多余的键" % (name,))

    def test_validate_reports_ok(self):
        report = validate()
        self.assertTrue(report["ok"], report["problems"])


class DescribeCase(unittest.TestCase):
    """describe：表里每一行都能被描述。"""

    def test_every_row_describable(self):
        for name, row in FAILURE_MATRIX.items():
            described = describe(row)
            self.assertEqual(
                sorted(described),
                sorted(
                    [
                        "category",
                        "action",
                        "retryable",
                        "terminal",
                        "event",
                        "max_retries",
                    ]
                ),
                "%s 的描述键不对" % (name,),
            )
            self.assertEqual(described["category"], name)
            self.assertEqual(described["action"], row["action"])
            self.assertEqual(described["retryable"], row["retryable"])
            self.assertEqual(described["terminal"], row["terminal"])
            self.assertEqual(described["event"], row["event"])

    def test_describe_of_classify_result(self):
        for name in FAILURE_MATRIX:
            result = classify(name)
            described = describe(result)
            self.assertEqual(described["category"], name)
            self.assertEqual(described["event"], FAILURE_MATRIX[name]["event"])

    def test_describe_by_name(self):
        described = describe("usage_limit")
        self.assertEqual(described["category"], "usage_limit")
        self.assertEqual(described["action"], "stop")
        self.assertEqual(described["terminal"], "blocked")

    def test_describe_of_copied_row_keeps_category(self):
        """复制一行以后仍然认得出是哪一类。"""
        for name, row in FAILURE_MATRIX.items():
            described = describe(row.copy())
            self.assertEqual(described["category"], name)

    def test_unknown_row_reachable_by_name(self):
        """兜底行可以直接按名字取到。"""
        self.assertEqual(FAILURE_MATRIX["unknown"]["action"], "stop")
        self.assertEqual(FAILURE_MATRIX["unknown"]["terminal"], "failed")
        self.assertFalse(FAILURE_MATRIX["unknown"]["retryable"])
        self.assertEqual(FAILURE_MATRIX["unknown"]["event"], "failure.classified")

    def test_matrix_key_set_is_contract_only(self):
        """表里的键就是契约那 15 个，遍历时不多不少。"""
        self.assertEqual(sorted(FAILURE_MATRIX), sorted(CONTRACT_TABLE))
        self.assertEqual(len(FAILURE_MATRIX), 15)

    def test_describe_keeps_unknown_marker(self):
        """回归：映射不到的失败在 describe 之后不许把 unknown 标记丢掉。

        丢了就等于在事件 payload 里静默吞掉（契约 7.2、硬约束第 13 条）。
        """
        described = describe(classify("完全没见过的失败"))
        self.assertIs(described.get("unknown"), True)
        self.assertEqual(described["category"], UNKNOWN_CATEGORY)

    def test_describe_keeps_unknown_marker_with_explicit_category(self):
        described = describe(classify("完全没见过的失败"), category="unknown")
        self.assertIs(described.get("unknown"), True)
        self.assertEqual(described["action"], "stop")
        self.assertEqual(described["terminal"], "failed")
        self.assertEqual(described["event"], "failure.classified")

    def test_describe_of_unknown_row_keeps_marker(self):
        """直接把兜底行交给 describe，标记也得在。"""
        described = describe(dict(UNKNOWN_ROW))
        self.assertIs(described.get("unknown"), True)
        self.assertEqual(described["category"], UNKNOWN_CATEGORY)

    def test_describe_of_known_row_has_no_unknown_marker(self):
        """已知类别不该被标成 unknown。"""
        for name, row in FAILURE_MATRIX.items():
            described = describe(row)
            self.assertNotEqual(
                described.get("unknown"), True, "%s 被误标成 unknown" % (name,)
            )

    def test_describe_explicit_category_overrides_row(self):
        """显式给的 category 优先于行自带的。"""
        described = describe({"category": "usage_limit"}, category="turn_timeout")
        self.assertEqual(described["category"], "turn_timeout")
        self.assertEqual(described["action"], "cancel_retry")


class UnknownCase(unittest.TestCase):
    """映射不到必须落到 unknown，不允许吞掉。"""

    def test_unmapped_category_goes_unknown(self):
        result = classify("no_such_failure_category")
        self.assertTrue(result["unknown"])
        self.assertEqual(result["category"], UNKNOWN_CATEGORY)
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["terminal"], "failed")
        self.assertFalse(result["retryable"])
        self.assertEqual(result["event"], "failure.classified")

    def test_unmapped_error_category_goes_unknown(self):
        result = classify(ErrorCategory.INTERNAL)
        self.assertTrue(result["unknown"])
        self.assertEqual(result["category"], UNKNOWN_CATEGORY)
        self.assertEqual(result["terminal"], "failed")
        self.assertEqual(result["action"], "stop")

    def test_explicit_unknown_failure_name_goes_unknown(self):
        result = classify("timeout", {"failure": "not_in_the_table"})
        self.assertTrue(result["unknown"])
        self.assertEqual(result["category"], UNKNOWN_CATEGORY)
        self.assertEqual(result["event"], "failure.classified")

    def test_unknown_row_fields(self):
        self.assertEqual(UNKNOWN_ROW["action"], "stop")
        self.assertEqual(UNKNOWN_ROW["terminal"], "failed")
        self.assertFalse(UNKNOWN_ROW["retryable"])
        self.assertEqual(UNKNOWN_ROW["event"], "failure.classified")

    def test_describe_unknown_keeps_fields(self):
        described = describe(dict(UNKNOWN_ROW))
        self.assertEqual(described["category"], UNKNOWN_CATEGORY)
        self.assertEqual(described["action"], "stop")
        self.assertEqual(described["terminal"], "failed")
        self.assertEqual(described["event"], "failure.classified")

    def test_every_error_category_classifies(self):
        """每个 ErrorCategory 都要能分类，不许抛异常，也不许丢字段。"""
        for category in ErrorCategory:
            result = classify(category)
            for field in (
                "category",
                "action",
                "retryable",
                "event",
                "terminal",
                "max_retries",
                "unknown",
            ):
                self.assertIn(field, result)
            self.assertIn(result["terminal"], TERMINAL_VALUES)


class TerminalCase(unittest.TestCase):
    """终态取值合法；不允许卡住不动。"""

    def test_terminal_values_allowed(self):
        for name, row in FAILURE_MATRIX.items():
            self.assertIn(row["terminal"], TERMINAL_VALUES, "%s 终态非法" % (name,))
        self.assertIn(UNKNOWN_ROW["terminal"], TERMINAL_VALUES)

    def test_every_category_has_event_type(self):
        for name, row in FAILURE_MATRIX.items():
            self.assertIsInstance(row["event"], str)
            self.assertTrue(row["event"], "%s 没有事件类型" % (name,))
            self.assertIn(row["event"], EVENT_TYPES, "%s 的事件类型不在清单里" % (name,))
        self.assertEqual(UNKNOWN_ROW["event"], "failure.classified")

    def test_no_stuck_rows(self):
        """terminal 为 None 的行必须写明下一步动作。"""
        for name, row in FAILURE_MATRIX.items():
            if row["terminal"] is None:
                self.assertTrue(
                    NEXT_ACTION.get(name), "%s 没有终态也没有下一步动作" % (name,)
                )

    def test_next_action_covers_every_none_terminal_row(self):
        for name, row in FAILURE_MATRIX.items():
            if row["terminal"] is None:
                self.assertIn(name, NEXT_ACTION)


class ClassifyCase(unittest.TestCase):
    """classify 的映射行为。"""

    def test_direct_category_name(self):
        result = classify("readonly_violation")
        self.assertFalse(result["unknown"])
        self.assertEqual(result["category"], "readonly_violation")
        self.assertEqual(result["action"], "fail_stage")
        self.assertEqual(result["terminal"], "failed")
        self.assertEqual(result["event"], "readonly.violation")

    def test_explicit_failure_in_detail(self):
        result = classify(ErrorCategory.PRECONDITION_FAILED, {"failure": "workspace_dirty"})
        self.assertFalse(result["unknown"])
        self.assertEqual(result["category"], "workspace_dirty")
        self.assertEqual(result["event"], "run.rejected")

    def test_usage_limit(self):
        result = classify(ErrorCategory.USAGE_LIMIT)
        self.assertFalse(result["unknown"])
        self.assertEqual(result["category"], "usage_limit")
        self.assertEqual(result["action"], "stop")
        self.assertEqual(result["terminal"], "blocked")

    def test_permission_denied(self):
        result = classify(ErrorCategory.PERMISSION_DENIED)
        self.assertFalse(result["unknown"])
        self.assertEqual(result["category"], "permission_denied")
        self.assertEqual(result["terminal"], "failed")

    def test_timeout_scope_handshake(self):
        result = classify(ErrorCategory.TIMEOUT, {"scope": "handshake"})
        self.assertEqual(result["category"], "handshake_timeout")
        self.assertEqual(result["action"], "kill_retry")
        self.assertEqual(result["max_retries"], 1)

    def test_timeout_scope_turn(self):
        result = classify(ErrorCategory.TIMEOUT, {"scope": "turn"})
        self.assertEqual(result["category"], "turn_timeout")
        self.assertEqual(result["action"], "cancel_retry")

    def test_timeout_without_scope(self):
        result = classify(ErrorCategory.TIMEOUT)
        self.assertFalse(result["unknown"])
        self.assertIn(result["category"], ("turn_timeout", "handshake_timeout"))

    def test_platform_error_input(self):
        err = PlatformError(
            ErrorCategory.PERMISSION_DENIED, "被拒", details={"scope": "edit"}
        )
        result = classify(err)
        self.assertEqual(result["category"], "permission_denied")
        self.assertEqual(result["terminal"], "failed")

    def test_retry_exhausted_goes_terminal(self):
        """重试次数用完就不许再卡住，要进终态。"""
        result = classify(ErrorCategory.TIMEOUT, {"scope": "turn", "attempt": 2})
        self.assertEqual(result["category"], "turn_timeout")
        self.assertEqual(result["terminal"], "failed")
        self.assertFalse(result["retryable"])
        self.assertEqual(result["action"], "stop")

    def test_retry_within_budget_stays_open(self):
        result = classify(ErrorCategory.TIMEOUT, {"scope": "turn", "attempt": 1})
        self.assertIsNone(result["terminal"])
        self.assertTrue(result["retryable"])


if __name__ == "__main__":
    unittest.main()
