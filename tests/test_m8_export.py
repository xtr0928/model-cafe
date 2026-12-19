#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T1 导出分享包的验收测试。

运行：python3 tests/test_m8_export.py

零依赖，只用标准库；夹具全在 tempfile 里。
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import flowpkg  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from share.export import export_package  # noqa: E402

EXAMPLE = os.path.join(ROOT, "examples", "flow-packages", "plan-review-fix")
CLI = os.path.join(ROOT, "platform", "cli.py")

#: 文本里不许出现的密钥样式。
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9_\-]{8,}"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}"),
    re.compile(r"(?i)\b(?:api[_-]?key|apikey)(?!_env)\s*[:=]"),
    re.compile(r"(?i)\b(?:password|passwd|pwd)(?!_env)\s*[:=]"),
)

#: 文本里不许出现的本机绝对路径样式。
ABS_PATTERNS = (
    re.compile(r"(?<![\w:/])/(?:Users|home|root|opt|var|tmp|etc|usr|private)(?:/|\b)"),
    re.compile(r"(?<![\w])[A-Za-z]:[\\/]"),
)


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def tree_hashes(root):
    """目录里每个文件的 sha256（相对路径 → sha256），跳过 .git。"""
    out = {}
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            full = os.path.join(base, name)
            rel = os.path.relpath(full, root).replace(os.sep, "/")
            out[rel] = sha256_file(full)
    return out


def rel_files(root):
    out = []
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d != ".git")
        for name in sorted(files):
            full = os.path.join(base, name)
            out.append(os.path.relpath(full, root).replace(os.sep, "/"))
    return sorted(out)


def read_text(path):
    with open(path, "r", encoding="utf-8") as handle:
        return handle.read()


class FakeEvents:
    """记录 append 调用的假事件中心。"""

    def __init__(self):
        self.calls = []

    def append(self, type, **kwargs):
        self.calls.append((type, kwargs))
        return None



class ExportCase(unittest.TestCase):
    """从 examples/flow-packages/plan-review-fix 导一份分享包出来。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m8-export-")
        self.src = os.path.join(self.tmp, "src", "plan-review-fix")
        shutil.copytree(EXAMPLE, self.src)
        self.out = os.path.join(self.tmp, "out", "plan-review-fix")
        self.result = export_package(self.src, self.out)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    # ---- 1. 目录结构与原包一致 ----
    def test_output_layout_matches_source(self):
        src_files = rel_files(self.src)
        out_files = rel_files(self.out)
        self.assertEqual(sorted(set(out_files) - set(src_files)), [".gitignore"])
        self.assertEqual(sorted(set(src_files) - set(out_files)), [])
        for rel in src_files:
            if rel in ("flow.json", "meta.json", "MANIFEST.sha256.json"):
                continue
            with open(os.path.join(self.src, rel), "rb") as handle:
                original = handle.read()
            with open(os.path.join(self.out, rel), "rb") as handle:
                copied = handle.read()
            self.assertEqual(original, copied, "%s 不该被改写" % rel)

    # ---- 2. 清单里的 workflow_hash 与 flowpkg 对得上，导出物过十项校验 ----
    def test_manifest_hash_and_validate(self):
        manifest = json.loads(
            read_text(os.path.join(self.out, "MANIFEST.sha256.json"))
        )
        self.assertEqual(manifest["workflow_hash"], flowpkg.workflow_hash(self.out))
        findings = flowpkg.validate(self.out)
        errors = [str(f) for f in findings if f.level == "ERROR"]
        self.assertEqual(errors, [], "导出物没过十项校验：%s" % errors)
        self.assertEqual(self.result["workflow_hash"], manifest["workflow_hash"])

    def test_meta_has_all_fields(self):
        meta = json.loads(read_text(os.path.join(self.out, "meta.json")))
        for key in (
            "format",
            "format_version",
            "source_workflow_id",
            "source_workflow_hash",
            "exported_at",
            "exporter",
        ):
            self.assertIn(key, meta, "meta.json 少了 %s" % key)
        self.assertEqual(meta["format"], "cafe.share")
        self.assertEqual(meta["format_version"], "1.0.0")
        self.assertEqual(meta["exporter"], "cafe")
        self.assertEqual(meta["source_workflow_id"], "plan-review-fix")
        self.assertEqual(
            meta["source_workflow_hash"], flowpkg.workflow_hash(self.src)
        )

    # ---- harness 一律 null ----
    def test_every_node_harness_is_null(self):
        flow = json.loads(read_text(os.path.join(self.out, "flow.json")))
        self.assertTrue(flow["nodes"])
        for node in flow["nodes"]:
            self.assertIn("harness", node)
            self.assertIsNone(node["harness"], "节点 %s 的 harness 不是 null" % node["id"])

    # ---- 没有绝对路径 ----
    def test_no_absolute_paths_in_output(self):
        for rel in rel_files(self.out):
            text = read_text(os.path.join(self.out, rel))
            self.assertNotIn(self.tmp, text, "%s 里出现了临时目录绝对路径" % rel)
            self.assertNotIn(str(ROOT), text, "%s 里出现了仓库绝对路径" % rel)
            for pattern in ABS_PATTERNS:
                self.assertIsNone(
                    pattern.search(text), "%s 里出现了绝对路径" % rel
                )
        flow = json.loads(read_text(os.path.join(self.out, "flow.json")))
        for node in flow["nodes"]:
            for port in node.get("outputs") or []:
                path = port.get("path")
                if isinstance(path, str):
                    self.assertFalse(path.startswith("/"), "绝对路径：%s" % path)
            system_file = (node.get("prompt") or {}).get("system_file")
            if isinstance(system_file, str):
                self.assertFalse(system_file.startswith("/"))
                self.assertNotIn("..", system_file.split("/"))
            for port in node.get("outputs") or []:
                schema = port.get("schema")
                if isinstance(schema, str):
                    self.assertFalse(schema.startswith("/"))
                    self.assertNotIn("..", schema.split("/"))

    # ---- 扫不出密钥样式 ----
    def test_no_secret_patterns_in_output(self):
        for rel in rel_files(self.out):
            text = read_text(os.path.join(self.out, rel))
            for pattern in SECRET_PATTERNS:
                self.assertIsNone(
                    pattern.search(text), "%s 里出现了密钥样式" % rel
                )

    # ---- .gitignore 挡得住凭据文件名 ----
    def test_gitignore_blocks_credential_names(self):
        gitignore = read_text(os.path.join(self.out, ".gitignore"))
        for name in (".env", "a.key", "my-token.txt", "credentials.json"):
            self.assertTrue(
                any(name in line or "*" in line for line in gitignore.splitlines()),
                ".gitignore 里没有 %s 的规则" % name,
            )

    # ---- 导出前后源包一个字节都不许变 ----
    def test_source_package_untouched(self):
        before = tree_hashes(self.src)
        export_package(self.src, os.path.join(self.tmp, "out2", "plan-review-fix"))
        self.assertEqual(before, tree_hashes(self.src))

    def test_example_package_in_repo_untouched(self):
        before = tree_hashes(EXAMPLE)
        export_package(EXAMPLE, os.path.join(self.tmp, "out3", "plan-review-fix"))
        self.assertEqual(before, tree_hashes(EXAMPLE))

    # ---- git=False 时不许有 .git ----
    def test_no_git_dir_when_git_false(self):
        self.assertFalse(os.path.exists(os.path.join(self.out, ".git")))
        self.assertFalse(self.result["git"])



class RejectCase(unittest.TestCase):
    """坏包、坏密钥、坏输出目录：都得住手，且不留残骸。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m8-reject-")
        self.src = os.path.join(self.tmp, "src", "plan-review-fix")
        shutil.copytree(EXAMPLE, self.src)
        self.out = os.path.join(self.tmp, "out", "plan-review-fix")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def assert_out_clean(self):
        if os.path.exists(self.out):
            self.assertEqual(
                os.listdir(self.out), [], "输出目录不许留残骸：%s" % os.listdir(self.out)
            )

    # ---- 源包被改坏 → 不许导出 ----
    def test_broken_source_is_rejected(self):
        path = os.path.join(self.src, "prompts", "writer.system.md")
        with open(path, "a", encoding="utf-8") as handle:
            handle.write("\n偷偷加一行\n")
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertFalse(os.path.exists(self.out), "坏包不许写出任何文件")
        self.assert_out_clean()

    def test_broken_flow_field_is_rejected(self):
        path = os.path.join(self.src, "flow.json")
        flow = json.loads(read_text(path))
        flow["nodes"][1]["inputs"][0]["from"] = "n_plan.does_not_exist"
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.src)
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertFalse(os.path.exists(self.out))

    # ---- 包里塞了密钥 → 脱敏或拒绝（这里按拒绝实现）----
    def test_secret_in_prompt_is_rejected(self):
        path = os.path.join(self.src, "prompts", "reviewer.system.md")
        with open(path, "a", encoding="utf-8") as handle:
            handle.write("\napi_key = \"sk-abcdef0123456789\"\n")
        flowpkg.write_manifest(self.src)
        self.assertEqual(
            [f for f in flowpkg.validate(self.src) if f.level == "ERROR"], []
        )
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertIn("密钥", ctx.exception.message)
        self.assertFalse(os.path.exists(self.out), "含密钥的包不许写出文件")
        self.assert_out_clean()

    def test_secret_field_in_flow_is_rejected(self):
        path = os.path.join(self.src, "flow.json")
        flow = json.loads(read_text(path))
        flow["nodes"][0]["password"] = "hunter2hunter2"
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.src)
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertFalse(os.path.exists(self.out))

    def test_api_key_env_keeps_only_variable_name(self):
        path = os.path.join(self.src, "flow.json")
        flow = json.loads(read_text(path))
        flow["nodes"][0]["api_key_env"] = "MOONSHOT_API_KEY"
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.src)
        export_package(self.src, self.out)
        exported = json.loads(read_text(os.path.join(self.out, "flow.json")))
        self.assertEqual(exported["nodes"][0]["api_key_env"], "MOONSHOT_API_KEY")

    def test_api_key_env_with_real_value_is_rejected(self):
        path = os.path.join(self.src, "flow.json")
        flow = json.loads(read_text(path))
        flow["nodes"][0]["api_key_env"] = "sk-abcdef0123456789"
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.src)
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertFalse(os.path.exists(self.out))

    # ---- 绝对路径不许进分享包 ----
    def test_absolute_path_in_flow_is_rejected(self):
        path = os.path.join(self.src, "flow.json")
        flow = json.loads(read_text(path))
        flow["nodes"][0]["prompt"]["system_file"] = "/etc/passwd"
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(flow, handle, ensure_ascii=False, indent=2)
        flowpkg.write_manifest(self.src)
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertFalse(os.path.exists(self.out))

    # ---- 输出目录已存在且非空 → 拒绝，不许覆盖也不许留残骸 ----
    def test_existing_nonempty_out_dir_is_rejected(self):
        os.makedirs(self.out)
        keep = os.path.join(self.out, "keep.txt")
        with open(keep, "w", encoding="utf-8") as handle:
            handle.write("原来的东西\n")
        with self.assertRaises(PlatformError) as ctx:
            export_package(self.src, self.out)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(os.listdir(self.out), ["keep.txt"])
        self.assertEqual(read_text(keep), "原来的东西\n")

    # ---- 重复导出到同一个 out_dir → 报错或干净覆盖，不许留上一轮的残骸 ----
    def test_second_export_to_same_dir_leaves_no_residue(self):
        export_package(self.src, self.out)
        first = tree_hashes(self.out)
        try:
            export_package(self.src, self.out)
        except PlatformError as exc:
            self.assertEqual(exc.category, ErrorCategory.PRECONDITION_FAILED)
        else:
            raise AssertionError("重复导出到非空目录应当报错")
        self.assertEqual(first, tree_hashes(self.out), "重复导出改动了上一轮的输出")



class GitCase(unittest.TestCase):
    """--git：输出目录里建仓、首次提交并打 tag。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m8-git-")
        self.src = os.path.join(self.tmp, "src", "plan-review-fix")
        shutil.copytree(EXAMPLE, self.src)
        self.out = os.path.join(self.tmp, "out", "plan-review-fix")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    @unittest.skipUnless(shutil.which("git"), "本机没有 git")
    def test_git_init_commit_and_tag(self):
        result = export_package(self.src, self.out, git=True)
        self.assertTrue(result["git"])
        self.assertTrue(os.path.isdir(os.path.join(self.out, ".git")))
        tags = subprocess.run(
            ["git", "tag", "-l"],
            cwd=self.out,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.split()
        self.assertIn("v1.0.0", tags)
        log = subprocess.run(
            ["git", "log", "--oneline"],
            cwd=self.out,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip().splitlines()
        self.assertEqual(len(log), 1, "应该只有首次提交")


class ReadmeCase(unittest.TestCase):
    """原包没有 README 时，按 flow 生成一份最小说明。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m8-readme-")
        self.src = os.path.join(self.tmp, "src", "plan-review-fix")
        shutil.copytree(EXAMPLE, self.src)
        os.remove(os.path.join(self.src, "README.md"))
        flowpkg.write_manifest(self.src)
        self.out = os.path.join(self.tmp, "out", "plan-review-fix")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_generated_readme(self):
        export_package(self.src, self.out)
        text = read_text(os.path.join(self.out, "README.md"))
        self.assertIn("plan-review-fix", text)
        self.assertIn("1.0.0", text)
        for role in ("writer", "reviewer", "fixer", "verifier"):
            self.assertIn(role, text, "README 里少了角色 %s" % role)
        for node_id in ("n_plan", "n_review", "n_fix", "n_verify"):
            self.assertIn(node_id, text, "README 里少了节点 %s" % node_id)
        self.assertIn("plan.md", text)
        self.assertNotIn(self.tmp, text, "生成的 README 不许带绝对路径")


class EventCase(unittest.TestCase):
    """给了 events 就落一条 share.exported。"""

    def test_share_exported_event(self):
        tmp = tempfile.mkdtemp(prefix="m8-events-")
        try:
            src = os.path.join(tmp, "src", "plan-review-fix")
            shutil.copytree(EXAMPLE, src)
            out = os.path.join(tmp, "out", "plan-review-fix")
            events = FakeEvents()
            result = export_package(src, out, events=events)
            self.assertEqual(len(events.calls), 1)
            type_name, kwargs = events.calls[0]
            self.assertEqual(type_name, "share.exported")
            payload = kwargs.get("payload") or {}
            for key in ("source", "out", "workflow_id", "workflow_hash", "file_count"):
                self.assertIn(key, payload, "事件 payload 少了 %s" % key)
            self.assertEqual(payload["workflow_hash"], result["workflow_hash"])
            self.assertEqual(payload["file_count"], result["files"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class CliCase(unittest.TestCase):
    """platform export / import 两个子命令。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m8-cli-")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_cli(self, argv):
        return subprocess.run(
            [sys.executable, CLI] + list(argv),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_export_cli(self):
        out = os.path.join(self.tmp, "plan-review-fix")
        proc = self.run_cli(["export", EXAMPLE, out])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["out"], os.path.realpath(out))
        self.assertEqual(payload["workflow_id"], "plan-review-fix")
        self.assertTrue(payload["workflow_hash"].startswith("sha256:"))
        self.assertGreater(payload["files"], 0)
        self.assertFalse(payload["git"])
        self.assertTrue(os.path.isfile(os.path.join(out, "flow.json")))
        errors = [
            str(f) for f in flowpkg.validate(out) if f.level == "ERROR"
        ]
        self.assertEqual(errors, [])

    def test_export_cli_with_out_flag(self):
        out = os.path.join(self.tmp, "share")
        proc = self.run_cli(["export", EXAMPLE, "--out", out])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue(os.path.isfile(os.path.join(out, "flow.json")))

    def test_export_cli_on_broken_package_fails(self):
        src = os.path.join(self.tmp, "src", "plan-review-fix")
        shutil.copytree(EXAMPLE, src)
        with open(os.path.join(src, "prompts", "writer.system.md"), "a", encoding="utf-8") as fh:
            fh.write("\n多一行\n")
        out = os.path.join(self.tmp, "out", "plan-review-fix")
        proc = self.run_cli(["export", src, out])
        self.assertEqual(proc.returncode, 1)
        self.assertIn("precondition_failed", proc.stderr)
        self.assertFalse(os.path.exists(out))

    def test_import_subcommand_help(self):
        proc = self.run_cli(["import", "--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("--json", proc.stdout)
        self.assertIn("--profiles", proc.stdout)
        self.assertIn("--binding", proc.stdout)

    def test_top_level_help_lists_export_and_import(self):
        proc = self.run_cli(["--help"])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("export", proc.stdout)
        self.assertIn("import", proc.stdout)


if __name__ == "__main__":
    unittest.main()
