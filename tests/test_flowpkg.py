#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""flowpkg 验收测试：合法包必须通过；故意写错的包必须被十项校验逐条抓出来。

运行：python3 tests/test_flowpkg.py
"""

import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import flowpkg  # noqa: E402

GOOD = os.path.join(ROOT, "examples", "flow-packages", "review-then-fix")
BAD = os.path.join(ROOT, "examples", "flow-packages", "broken-sample")


class GoodPackageCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="flowpkg-good-")
        self.pkg = os.path.join(self.tmp, "review-then-fix")
        shutil.copytree(GOOD, self.pkg)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_manifest_then_validate(self):
        data = flowpkg.write_manifest(self.pkg)
        self.assertEqual(data["hash_algo"], "sha256")
        self.assertTrue(data["workflow_hash"].startswith("sha256:"))
        findings = flowpkg.validate(self.pkg)
        self.assertEqual([str(f) for f in findings], [])

    def test_workflow_hash_is_stable(self):
        first = flowpkg.workflow_hash(self.pkg)
        second = flowpkg.workflow_hash(self.pkg)
        self.assertEqual(first, second)

    def test_tampered_file_is_caught(self):
        flowpkg.write_manifest(self.pkg)
        path = os.path.join(self.pkg, "README.md")
        with open(path, "a", encoding="utf-8") as fh:
            fh.write("\n偷偷改一行\n")
        codes = {f.code for f in flowpkg.validate(self.pkg)}
        self.assertIn("09", codes)

    def test_unsafe_schema_path_is_rejected(self):
        # 包内 schema 路径越界：不允许读取包外文件
        outside = os.path.join(self.tmp, "outside.json")
        with open(outside, "w", encoding="utf-8") as fh:
            fh.write('{"type":"object"}')
        flow_path = os.path.join(self.pkg, "flow.json")
        flow = flowpkg.load_json(flow_path)
        changed = False
        for node in flow.get("nodes") or []:
            for port in node.get("outputs") or []:
                if isinstance(port, dict) and port.get("schema"):
                    port["schema"] = "../../outside.json"
                    changed = True
                    break
            if changed:
                break
        self.assertTrue(changed)
        with open(flow_path, "w", encoding="utf-8") as fh:
            import json
            json.dump(flow, fh, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.pkg)
        findings = flowpkg.validate(self.pkg)
        self.assertTrue(any(f.code == "06" and "越界" in f.message for f in findings), findings)

    def test_manifest_path_traversal_is_rejected(self):
        flowpkg.write_manifest(self.pkg)
        manifest_path = os.path.join(self.pkg, flowpkg.MANIFEST_NAME)
        manifest = flowpkg.load_json(manifest_path)
        manifest["files"].append({"path": "../outside.txt", "size": 1, "sha256": "0" * 64})
        with open(manifest_path, "w", encoding="utf-8") as fh:
            import json
            json.dump(manifest, fh, ensure_ascii=False, indent=2)
        findings = flowpkg.validate(self.pkg)
        self.assertTrue(any(f.code == "09" and "越界" in f.message for f in findings), findings)

    def test_symlink_in_package_is_rejected(self):
        flowpkg.write_manifest(self.pkg)
        target = os.path.join(self.tmp, "secret.txt")
        with open(target, "w", encoding="utf-8") as fh:
            fh.write("outside secret")
        link = os.path.join(self.pkg, "schemas", "leak.json")
        if os.path.lexists(link):
            os.unlink(link)
        os.symlink(target, link)
        findings = flowpkg.validate(self.pkg)
        self.assertTrue(any("符号链接" in f.message for f in findings), findings)


    def test_malformed_types_return_findings_not_crash(self):
        flow_path = os.path.join(self.pkg, "flow.json")
        flow = flowpkg.load_json(flow_path)
        flow["nodes"][0]["type"] = ["not", "a", "string"]
        if flow["nodes"][0].get("role"):
            flow["nodes"][0]["needs"] = {"bad": "type"}
        with open(flow_path, "w", encoding="utf-8") as fh:
            import json
            json.dump(flow, fh, ensure_ascii=False)
        flowpkg.write_manifest(self.pkg)
        findings = flowpkg.validate(self.pkg)
        self.assertTrue(any("节点类型必须是字符串" in f.message for f in findings), findings)

    def test_non_string_prompt_and_mode_are_findings(self):
        flow_path = os.path.join(self.pkg, "flow.json")
        flow = flowpkg.load_json(flow_path)
        node = flow["nodes"][0]
        node["mode"] = 123
        node["worktree"] = "yes"
        node["timeout_s"] = "soon"
        node["prompt"] = {"template": 123, "variables": []}
        with open(flow_path, "w", encoding="utf-8") as fh:
            import json
            json.dump(flow, fh, ensure_ascii=False)
        flowpkg.write_manifest(self.pkg)
        findings = flowpkg.validate(self.pkg)
        messages = "\n".join(f.message for f in findings)
        self.assertIn("mode 必须是字符串", messages)
        self.assertIn("worktree 必须是布尔值", messages)
        self.assertIn("timeout_s 必须是正数", messages)
        self.assertIn("prompt.template 必须是字符串", messages)

    def test_port_paths_types_and_gate_dependency_cycle(self):
        flow_path = os.path.join(self.pkg, "flow.json")
        flow = flowpkg.load_json(flow_path)
        # 同一节点输出路径重复 + 端口类型非法
        discuss = [n for n in flow["nodes"] if n.get("id") == "n_discuss"][0]
        discuss["outputs"][1]["path"] = discuss["outputs"][0]["path"]
        discuss["outputs"][1]["type"] = "binary"
        # gate 自依赖应进入拓扑成环检查
        verify = [n for n in flow["nodes"] if n.get("id") == "n_verify"][0]
        verify["gate"]["inputs"].append("n_verify.verify")
        with open(flow_path, "w", encoding="utf-8") as fh:
            import json
            json.dump(flow, fh, ensure_ascii=False)
        flowpkg.write_manifest(self.pkg)
        findings = flowpkg.validate(self.pkg)
        messages = "\n".join(f.message for f in findings)
        codes = {f.code for f in findings}
        self.assertIn("输出端口路径重复", messages)
        self.assertIn("类型不认识", messages)
        self.assertIn("03", codes)

    def test_manifest_top_level_must_be_object(self):
        with open(os.path.join(self.pkg, flowpkg.MANIFEST_NAME), "w", encoding="utf-8") as fh:
            fh.write("[]\n")
        findings = flowpkg.validate(self.pkg)
        self.assertTrue(any(f.code == "09" and "顶层必须是对象" in f.message for f in findings), findings)



class BadPackageCase(unittest.TestCase):
    def setUp(self):
        self.findings = flowpkg.validate(BAD)

    def test_every_check_fires(self):
        codes = {f.code for f in self.findings}
        for code in ("01", "02", "03", "04", "05", "06", "07", "08", "09", "10"):
            self.assertIn(code, codes, "第 %s 项没有报错" % code)

    def test_no_structural_error(self):
        codes = {f.code for f in self.findings}
        self.assertNotIn("S", codes)


if __name__ == "__main__":
    unittest.main()
