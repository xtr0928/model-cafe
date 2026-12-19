#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""产物提交与最小 JSON Schema 校验器的验收测试（契约第 8.2、8.3 节）。

运行：python3 tests/test_m3_artifacts.py

覆盖：
- core.jsonschema.validate：契约列出的每个关键字各测一例，未知关键字忽略不报错，
  错误信息带字段路径；
- ArtifactStore.collect：缺文件整体失败、绝对路径与含 ".." 的路径拒绝、
  符号链接与硬链接拒绝、超过 max_bytes 拒绝、json 不合 schema 拒绝；
- 成功时写不可变存储与 artifact.json，sha256 与字节数可复算；
- 重复 collect 同一个 artifact_id 不得覆盖，抛 PlatformError（INTERNAL）。

所有落盘都在临时目录里，不往工作区里写运行产物。
"""

import hashlib
import importlib.util
import json
import os
import shutil
import sys
import tempfile
import types
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.ids import CROCKFORD_ALPHABET  # noqa: E402
from core.jsonschema import SUPPORTED_KEYWORDS, validate  # noqa: E402


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


artifacts = _load_module("m3_artifacts", os.path.join(ROOT, "platform", "runner", "artifacts.py"))


class JsonSchemaCase(unittest.TestCase):
    """契约第 8.3 节：最小校验器。"""

    def test_supported_keywords_list(self):
        self.assertEqual(SUPPORTED_KEYWORDS, (
            "type", "required", "properties", "items", "enum",
            "additionalProperties", "minimum", "maximum",
            "minLength", "maxLength", "pattern",
        ))

    def test_type_keyword(self):
        self.assertEqual(validate("x", {"type": "string"}), [])
        errs = validate(1, {"type": "string"})
        self.assertEqual(len(errs), 1)
        self.assertIn("$", errs[0])
        self.assertIn("应为 string", errs[0])

    def test_required_keyword(self):
        errs = validate({}, {"type": "object", "required": ["verdict"]})
        self.assertEqual(len(errs), 1)
        self.assertIn("verdict", errs[0])
        self.assertEqual(validate({"verdict": "pass"}, {"type": "object", "required": ["verdict"]}), [])

    def test_properties_keyword(self):
        schema = {"type": "object", "properties": {"a": {"type": "object",
                                                        "properties": {"b": {"type": "string"}}}}}
        errs = validate({"a": {"b": 1}}, schema)
        self.assertEqual(len(errs), 1)
        self.assertIn("$.a.b", errs[0])  # 错误信息带字段路径
        self.assertEqual(validate({"a": {"b": "x"}}, schema), [])

    def test_items_keyword(self):
        schema = {"type": "array", "items": {"type": "object",
                                             "properties": {"id": {"type": "string"}}}}
        errs = validate([{"id": "a"}, {"id": 2}], schema)
        self.assertEqual(len(errs), 1)
        self.assertIn("$[1].id", errs[0])
        self.assertEqual(validate([{"id": "a"}], schema), [])

    def test_enum_keyword(self):
        errs = validate("ok", {"type": "string", "enum": ["pass", "fail"]})
        self.assertEqual(len(errs), 1)
        self.assertIn("pass", errs[0])
        self.assertEqual(validate("pass", {"type": "string", "enum": ["pass", "fail"]}), [])

    def test_additional_properties_keyword(self):
        schema = {"type": "object", "properties": {"a": {}}, "additionalProperties": False}
        errs = validate({"a": 1, "b": 2}, schema)
        self.assertEqual(len(errs), 1)
        self.assertIn("b", errs[0])
        self.assertEqual(validate({"a": 1}, schema), [])

    def test_minimum_keyword(self):
        errs = validate(0, {"type": "integer", "minimum": 1})
        self.assertEqual(len(errs), 1)
        self.assertIn("$", errs[0])
        self.assertEqual(validate(1, {"type": "integer", "minimum": 1}), [])

    def test_maximum_keyword(self):
        errs = validate(5, {"type": "number", "maximum": 3})
        self.assertEqual(len(errs), 1)
        self.assertEqual(validate(3, {"type": "number", "maximum": 3}), [])

    def test_min_length_keyword(self):
        errs = validate("ab", {"type": "string", "minLength": 3})
        self.assertEqual(len(errs), 1)
        self.assertEqual(validate("abc", {"type": "string", "minLength": 3}), [])

    def test_max_length_keyword(self):
        errs = validate("abcd", {"type": "string", "maxLength": 3})
        self.assertEqual(len(errs), 1)
        self.assertEqual(validate("abc", {"type": "string", "maxLength": 3}), [])

    def test_pattern_keyword(self):
        errs = validate("abc", {"type": "string", "pattern": "^z+$"})
        self.assertEqual(len(errs), 1)
        self.assertEqual(validate("zzz", {"type": "string", "pattern": "^z+$"}), [])

    def test_unknown_keywords_are_ignored(self):
        schema = {
            "type": "object",
            "$schema": "https://json-schema.org/draft/2020-12/schema",
            "$comment": "随便写的",
            "x-vendor-extra": {"whatever": True},
            "if": {"type": "object"},
            "then": {"required": ["never"]},
            "unevaluatedProperties": False,
            "properties": {"a": {"type": "string", "contentEncoding": "base64",
                                 "contentMediaType": "text/plain"}},
        }
        self.assertEqual(validate({"a": "x"}, schema), [])

    def test_error_lists_are_independent(self):
        errs = validate(1, {"type": "string"})
        errs.append("x")
        self.assertEqual(validate(1, {"type": "string"}), ["$: 应为 string，实际是 int"])

    def test_m1_review_schema_still_validates(self):
        # M1 的 submit_review schema：错一个字段就报错，路径与原文一致
        schema = {
            "type": "object",
            "properties": {
                "verdict": {"type": "string", "enum": ["pass", "fail"]},
                "summary": {"type": "string", "minLength": 1},
            },
            "required": ["verdict", "summary"],
            "additionalProperties": False,
        }
        errs = validate({"verdict": "ok"}, schema)
        self.assertEqual(errs, [
            "$: 缺少必填字段 summary",
            "$.verdict: 只能取 ['pass', 'fail'] 之一，实际是 'ok'",
        ])


class ArtifactStoreCase(unittest.TestCase):
    """契约第 8.2 节：产物存储。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="cafe-artifacts-")
        self.data_dir = os.path.join(self.tmp, "data")
        self.schema_root = os.path.join(self.tmp, "pkg")
        os.makedirs(os.path.join(self.schema_root, "schemas"), exist_ok=True)
        self.store = artifacts.ArtifactStore(self.data_dir)
        self.attempt_id = "att_01TEST"
        self.stage_id = "stg_01TEST"
        self.stage_area = self.store.stage_area(self.attempt_id)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---------- 帮手 ----------

    def write_stage_file(self, rel, content):
        path = os.path.join(str(self.stage_area), rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        mode = "wb" if isinstance(content, bytes) else "w"
        with open(path, mode) as f:
            f.write(content)
        return path

    def write_schema(self, rel, schema):
        path = os.path.join(self.schema_root, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(schema, f, ensure_ascii=False)
        return path

    def declare(self, name, kind, path, schema=None, required=True):
        return {"name": name, "kind": kind, "path": path, "schema": schema, "required": required}

    def collect(self, outputs, **kwargs):
        params = {
            "attempt_id": self.attempt_id,
            "stage_id": self.stage_id,
            "declared_outputs": outputs,
            "upstream": (),
            "schema_root": self.schema_root,
        }
        params.update(kwargs)
        return self.store.collect(**params)

    def artifacts_dir(self):
        return os.path.join(self.data_dir, "artifacts")

    def assert_nothing_committed(self):
        root = self.artifacts_dir()
        if os.path.isdir(root):
            self.assertEqual(os.listdir(root), [])

    # ---------- 校验 ----------

    def test_missing_file_fails_whole_collect(self):
        self.write_stage_file("plan.md", "计划")
        outputs = [self.declare("plan", "text", "plan.md"),
                   self.declare("review", "text", "review.md")]
        with self.assertRaises(PlatformError) as ctx:
            self.collect(outputs)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_absolute_path_is_rejected(self):
        self.write_stage_file("plan.md", "计划")
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("plan", "text", "/etc/hosts")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_parent_dir_path_is_rejected(self):
        self.write_stage_file("plan.md", "计划")
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("plan", "text", "../escape.md")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_symlink_is_rejected(self):
        self.write_stage_file("real.md", "真的")
        os.symlink(os.path.join(str(self.stage_area), "real.md"),
                   os.path.join(str(self.stage_area), "plan.md"))
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("plan", "text", "plan.md")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_hardlink_is_rejected(self):
        path = self.write_stage_file("plan.md", "计划")
        os.link(path, os.path.join(self.tmp, "other.md"))
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("plan", "text", "plan.md")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_too_large_is_rejected(self):
        self.write_stage_file("plan.md", "x" * 100)
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("plan", "text", "plan.md")], max_bytes=10)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_json_not_parseable_is_rejected(self):
        self.write_stage_file("out.json", "这不是 JSON")
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("out", "json", "out.json")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_json_not_matching_schema_is_rejected(self):
        self.write_schema("schemas/out.schema.json",
                          {"type": "object", "required": ["a"], "properties": {"a": {"type": "string"}}})
        self.write_stage_file("out.json", json.dumps({"b": 1}))
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("out", "json", "out.json", schema="schemas/out.schema.json")])
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assert_nothing_committed()

    def test_json_schema_error_carries_field_path(self):
        self.write_schema("schemas/out.schema.json",
                          {"type": "object", "properties": {"a": {"type": "string"}}})
        self.write_stage_file("out.json", json.dumps({"a": 1}))
        with self.assertRaises(PlatformError) as ctx:
            self.collect([self.declare("out", "json", "out.json", schema="schemas/out.schema.json")])
        self.assertIn("$.a", ctx.exception.message)

    def test_json_with_unknown_schema_keywords_passes(self):
        # 包内 schema 可能是 2020-12 写法：未知关键字忽略不报错
        self.write_schema("schemas/out.schema.json",
                          {"$schema": "https://json-schema.org/draft/2020-12/schema",
                           "type": "object", "properties": {"a": {"type": "string"}},
                           "unevaluatedProperties": False})
        self.write_stage_file("out.json", json.dumps({"a": "x"}))
        got = self.collect([self.declare("out", "json", "out.json", schema="schemas/out.schema.json")])
        self.assertEqual(len(got), 1)

    # ---------- 成功 ----------

    def test_success_writes_immutable_store(self):
        self.write_schema("schemas/out.schema.json",
                          {"type": "object", "required": ["a"], "properties": {"a": {"type": "string"}}})
        self.write_stage_file("plan.md", "# 计划\n")
        self.write_stage_file("out.json", json.dumps({"a": "x"}))

        got = self.collect([
            self.declare("plan", "text", "plan.md"),
            self.declare("out", "json", "out.json", schema="schemas/out.schema.json"),
        ])
        self.assertEqual(len(got), 2)
        self.assertIsInstance(got, tuple)

        by_name = {a.name: a for a in got}
        self.assertEqual(sorted(by_name), ["out", "plan"])

        plan = by_name["plan"]
        self.assertEqual(plan.kind, "text")
        self.assertEqual(plan.stage_id, self.stage_id)
        self.assertEqual(plan.attempt_id, self.attempt_id)
        self.assertEqual(plan.upstream, ())
        self.assertTrue(plan.artifact_id.startswith("art_"))
        self.assertEqual(len(plan.artifact_id), len("art_") + 26)
        self.assertTrue(all(ch in CROCKFORD_ALPHABET for ch in plan.artifact_id[4:]))

        # 路径相对 data_dir
        self.assertEqual(plan.path, "artifacts/%s/plan.md" % plan.artifact_id)
        body = os.path.join(self.data_dir, plan.path)
        self.assertTrue(os.path.isfile(body))
        with open(body, "rb") as f:
            data = f.read()
        self.assertEqual(data, "# 计划\n".encode("utf-8"))
        # sha256 与字节数可复算
        self.assertEqual(plan.sha256, hashlib.sha256(data).hexdigest())
        self.assertEqual(plan.bytes, len(data))

        # artifact.json 字段与 Artifact 一致
        meta_path = os.path.join(self.artifacts_dir(), plan.artifact_id, "artifact.json")
        self.assertTrue(os.path.isfile(meta_path))
        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)
        self.assertEqual(meta["artifact_id"], plan.artifact_id)
        self.assertEqual(meta["stage_id"], plan.stage_id)
        self.assertEqual(meta["attempt_id"], plan.attempt_id)
        self.assertEqual(meta["name"], "plan")
        self.assertEqual(meta["kind"], "text")
        self.assertEqual(meta["path"], plan.path)
        self.assertEqual(meta["sha256"], plan.sha256)
        self.assertEqual(meta["bytes"], plan.bytes)
        self.assertEqual(meta["upstream"], [])

        # get / read / list_stage
        self.assertEqual(self.store.get(plan.artifact_id), plan)
        self.assertEqual(self.store.read(plan.artifact_id), data)
        listed = self.store.list_stage(self.stage_id)
        self.assertEqual(len(listed), 2)
        self.assertEqual({a.artifact_id for a in listed}, {a.artifact_id for a in got})
        self.assertEqual(self.store.list_stage("stg_other"), ())

    def test_collect_accepts_port_like_objects(self):
        self.write_stage_file("plan.md", "计划")
        port = types.SimpleNamespace(id="plan", type="text", path="plan.md",
                                      schema=None, required=True)
        got = self.collect([port])
        self.assertEqual(got[0].name, "plan")
        self.assertEqual(got[0].kind, "text")

    def test_collect_accepts_mapping_of_port_like_objects(self):
        self.write_stage_file("plan.md", "计划")
        port = types.SimpleNamespace(id="plan", type="text", path="plan.md",
                                      schema=None, required=True)
        got = self.collect({"plan": port})
        self.assertEqual(len(got), 1)
        self.assertEqual(got[0].name, "plan")
        self.assertEqual(got[0].kind, "text")

    def test_upstream_is_recorded(self):
        self.write_stage_file("plan.md", "计划")
        got = self.collect([self.declare("plan", "text", "plan.md")], upstream=("art_X",))
        self.assertEqual(got[0].upstream, ("art_X",))
        meta_path = os.path.join(self.artifacts_dir(), got[0].artifact_id, "artifact.json")
        with open(meta_path, "r", encoding="utf-8") as f:
            self.assertEqual(json.load(f)["upstream"], ["art_X"])

    def test_duplicate_artifact_id_is_not_overwritten(self):
        self.write_stage_file("plan.md", "计划")
        fixed = "art_" + "0" * 26
        original = artifacts.new_artifact_id
        artifacts.new_artifact_id = lambda: fixed
        try:
            first = self.collect([self.declare("plan", "text", "plan.md")])
            self.assertEqual(first[0].artifact_id, fixed)
            body = os.path.join(self.artifacts_dir(), fixed, "plan.md")
            with open(body, "r", encoding="utf-8") as f:
                self.assertEqual(f.read(), "计划")

            with self.assertRaises(PlatformError) as ctx:
                self.collect([self.declare("plan", "text", "plan.md")])
            self.assertEqual(ctx.exception.category, ErrorCategory.INTERNAL)
            with open(body, "r", encoding="utf-8") as f:
                self.assertEqual(f.read(), "计划")  # 旧内容没被动过
        finally:
            artifacts.new_artifact_id = original

    def test_missing_artifact_raises(self):
        with self.assertRaises(PlatformError):
            self.store.get("art_" + "0" * 26)


if __name__ == "__main__":
    unittest.main(verbosity=2)
