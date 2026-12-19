#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作流解析验收测试（M3 契约第 4 节）。

运行：python3 tests/test_m3_flow.py

只读示例包，不往工作区里写东西。
"""

import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from runner.flow import (  # noqa: E402
    Flow,
    Node,
    Port,
    load_flow,
    unsupported_nodes,
)

GOOD = os.path.join(ROOT, "examples", "flow-packages", "review-then-fix")
BAD = os.path.join(ROOT, "examples", "flow-packages", "broken-sample")


class GoodPackageCase(unittest.TestCase):
    """review-then-fix 包必须能解析出来。"""

    @classmethod
    def setUpClass(cls):
        cls.flow = load_flow(GOOD)

    def test_flow_identity(self):
        flow = self.flow
        self.assertIsInstance(flow, Flow)
        self.assertEqual(flow.id, "review-then-fix")
        self.assertEqual(flow.version, "1.0.0")
        self.assertTrue(flow.name)

    def test_six_nodes_parsed(self):
        self.assertEqual(len(self.flow.nodes), 6)
        for node in self.flow.nodes:
            self.assertIsInstance(node, Node)
            self.assertTrue(node.id)

    def test_topological_order(self):
        ids = [node.id for node in self.flow.nodes]
        self.assertEqual(
            ids,
            ["n_plan", "n_discuss", "n_review", "n_fix", "n_verify", "n_approve"],
        )
        self.assertLess(ids.index("n_plan"), ids.index("n_discuss"))
        self.assertLess(ids.index("n_review"), ids.index("n_fix"))
        self.assertLess(ids.index("n_fix"), ids.index("n_verify"))

    def test_workflow_hash_matches_flowpkg(self):
        self.assertEqual(self.flow.workflow_hash, flowpkg.workflow_hash(GOOD))
        self.assertTrue(self.flow.workflow_hash.startswith("sha256:"))

    def test_roles_complete(self):
        roles = self.flow.roles
        self.assertEqual(
            set(roles),
            {"planner", "reviewer", "fixer", "verifier", "chair"},
        )
        self.assertEqual(roles["planner"], ("plan",))
        self.assertEqual(roles["reviewer"], ("readonly", "forms"))
        self.assertEqual(roles["fixer"], ("edit",))
        self.assertEqual(roles["verifier"], ("readonly", "command_evidence"))
        self.assertEqual(roles["chair"], ("readonly", "forms"))

    def test_node_fields(self):
        by_id = {node.id: node for node in self.flow.nodes}

        plan = by_id["n_plan"]
        self.assertEqual(plan.type, "agent_stage")
        self.assertEqual(plan.role, "planner")
        self.assertEqual(plan.mode, "plan")
        self.assertFalse(plan.worktree)
        self.assertEqual(plan.prompt_variables, ("input.brief",))
        self.assertEqual(plan.system_file, "prompts/planner.system.md")
        self.assertIn("{{ input.brief }}", plan.prompt_template)
        self.assertEqual(plan.timeout_s, 900)
        self.assertEqual(plan.budget_tokens, 200000)
        self.assertFalse(plan.must_fix)

        brief = plan.inputs[0]
        self.assertIsInstance(brief, Port)
        self.assertEqual(brief.id, "brief")
        self.assertEqual(brief.type, "text")
        self.assertIsNone(brief.from_ref)

        out = plan.outputs[0]
        self.assertEqual(out.id, "plan")
        self.assertEqual(out.type, "file")
        self.assertEqual(out.path, "plan.md")
        self.assertTrue(out.required)
        self.assertIsNone(out.schema)

        fix = by_id["n_fix"]
        self.assertTrue(fix.worktree)
        self.assertTrue(fix.must_fix is False)
        self.assertEqual(fix.mode, "edit")

        review = by_id["n_review"]
        self.assertTrue(review.must_fix)
        self.assertEqual(review.inputs[0].from_ref, "n_discuss.consensus")

        verify = by_id["n_verify"]
        self.assertIsNotNone(verify.gate)
        self.assertEqual(verify.gate["kind"], "all-mustfix-closed")

    def test_runtime_and_globals(self):
        self.assertEqual(self.flow.runtime.get("timeout_s"), 900)
        self.assertEqual(self.flow.runtime.get("max_steps"), 60)
        self.assertTrue(self.flow.globals_prompts)
        for prompt in self.flow.globals_prompts:
            self.assertEqual(prompt.get("apply_to"), "all")
            self.assertTrue(prompt.get("text"))

    def test_unsupported_nodes(self):
        bad = unsupported_nodes(self.flow)
        ids = [node.id for node in bad]
        types = sorted(node.type for node in bad)
        self.assertIn("n_discuss", ids)
        self.assertIn("n_approve", ids)
        self.assertEqual(types, ["discussion_pool", "human"])
        # agent_stage 节点不在里面。
        for node in bad:
            self.assertNotEqual(node.type, "agent_stage")


class BadPackageCase(unittest.TestCase):
    """broken-sample 包必须被拦住。"""

    def test_load_flow_raises_precondition_failed(self):
        with self.assertRaises(PlatformError) as ctx:
            load_flow(BAD)
        error = ctx.exception
        self.assertEqual(error.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(error.category.value, "precondition_failed")

    def test_details_carry_validation_findings(self):
        with self.assertRaises(PlatformError) as ctx:
            load_flow(BAD)
        details = ctx.exception.details
        self.assertIn("findings", details)
        self.assertIn("errors", details)
        self.assertTrue(details["findings"])
        codes = set(details["codes"])
        for code in ("01", "02", "03", "04", "05", "06", "07", "08", "09", "10"):
            self.assertIn(code, codes, "校验结论里少了第 %s 项" % code)
        joined = "\n".join(details["errors"])
        self.assertIn("n_a", joined)

    def test_missing_package_is_rejected(self):
        with self.assertRaises(PlatformError) as ctx:
            load_flow(os.path.join(ROOT, "examples", "flow-packages", "no-such-pkg"))
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)


if __name__ == "__main__":
    unittest.main()
