#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""git 基线模块验收测试（契约 6.3 / 任务书 T2 验收 8 项）。

全部操作都在 tempfile 建的临时目录里做，不碰工作区本身。

运行：python3 tests/test_gitops.py
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

import gitops  # noqa: E402
from gitops import (  # noqa: E402
    Baseline,
    ErrorCategory,
    PlatformError,
    RepoState,
    create_worktree,
    detect,
    ensure_baseline,
    freeze_tag,
    remove_worktree,
)


def _git(args, cwd=None):
    """测试用 git 调用（argv 数组，不经 shell）。"""
    return subprocess.run(
        ["git"] + [str(a) for a in args],
        cwd=str(cwd) if cwd is not None else None,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


class GitopsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def _make_user_repo(self, project):
        """造一个干净的用户已有仓库（不用全局身份，只用 -c 临时指定）。"""
        self.assertEqual(_git(["init", "-b", "main"], project).returncode, 0)
        self.assertEqual(_git(["add", "-A"], project).returncode, 0)
        self.assertEqual(
            _git(
                [
                    "-c",
                    "user.name=User",
                    "-c",
                    "user.email=user@example.com",
                    "commit",
                    "--allow-empty",
                    "-m",
                    "user init",
                ],
                project,
            ).returncode,
            0,
        )

    # 1. 空目录跑 ensure_baseline
    def test_01_new_dir_gets_repo_baseline_and_gitignore(self):
        base = ensure_baseline(self.tmp)

        self.assertTrue(base.created_repo)
        self.assertTrue(base.baseline_commit)
        self.assertEqual(base.identity["source"], "platform_default")
        self.assertEqual(base.dirty_paths, [])
        self.assertTrue(base.gitignore_written)
        self.assertEqual(base.gitignore_appended, [])
        self.assertEqual(base.gitignore_missing, [])

        lines = (self.tmp / ".gitignore").read_text(encoding="utf-8").splitlines()
        self.assertIn(".env", lines)
        self.assertIn("*.key", lines)

        state = detect(self.tmp)
        self.assertTrue(state.is_repo)
        self.assertEqual(state.head, base.baseline_commit)
        self.assertTrue(state.clean)
        self.assertEqual(state.dirty_paths, [])

    # 2. 同一个目录再跑一次
    def test_02_second_run_is_idempotent(self):
        first = ensure_baseline(self.tmp)
        second = ensure_baseline(self.tmp)

        self.assertFalse(second.created_repo)
        self.assertEqual(second.baseline_commit, first.baseline_commit)
        self.assertFalse(second.gitignore_written)
        self.assertEqual(second.gitignore_appended, [])
        self.assertEqual(second.gitignore_missing, [])
        self.assertEqual(second.dirty_paths, [])

    # 3. 用户已有的 .gitignore
    def test_03_existing_gitignore_is_preserved_and_extended(self):
        project = self.tmp / "proj"
        project.mkdir()
        gi = project / ".gitignore"
        gi.write_text("# 用户自己写的\nmybuild/\n", encoding="utf-8")

        base = ensure_baseline(project)

        text = gi.read_text(encoding="utf-8")
        self.assertIn("# 用户自己写的", text)
        self.assertIn("mybuild/", text)
        lines = text.splitlines()
        self.assertIn(".env", lines)
        self.assertIn("*.key", lines)
        self.assertFalse(base.gitignore_written)
        self.assertIn(".env", base.gitignore_appended)
        self.assertIn("*.key", base.gitignore_appended)
        # 已有条目不重复追加
        self.assertNotIn("mybuild/", base.gitignore_appended)
        # 平台自己初始化的仓库：缺失条目已补齐，登记为空
        self.assertEqual(base.gitignore_missing, [])

    # 4. 已在仓库且工作区脏
    def test_04_dirty_repo_refused_unless_allowed(self):
        ensure_baseline(self.tmp)
        dirty = self.tmp / "dirty.txt"
        dirty.write_text("x\n", encoding="utf-8")

        with self.assertRaises(PlatformError) as ctx:
            ensure_baseline(self.tmp)
        self.assertEqual(ctx.exception.category, ErrorCategory.PRECONDITION_FAILED)
        self.assertEqual(ctx.exception.category.value, "precondition_failed")

        base = ensure_baseline(self.tmp, allow_dirty=True)
        self.assertFalse(base.created_repo)
        self.assertIn("dirty.txt", base.dirty_paths)

        # 脏文件没有被替用户提交，仍然是未跟踪状态
        status = _git(["status", "--porcelain"], self.tmp).stdout
        self.assertIn("?? dirty.txt", status)
        tracked = _git(["ls-files", "--error-unmatch", "dirty.txt"], self.tmp)
        self.assertNotEqual(tracked.returncode, 0)

    # 5. 不改全局配置
    def test_05_global_config_untouched(self):
        before_name = _git(["config", "--global", "user.name"], self.tmp)
        before_all = _git(["config", "--global", "--list"], self.tmp)

        base = ensure_baseline(self.tmp)

        after_name = _git(["config", "--global", "user.name"], self.tmp)
        after_all = _git(["config", "--global", "--list"], self.tmp)

        if before_name.returncode == 0:
            self.assertEqual(after_name.returncode, 0)
            self.assertEqual(after_name.stdout, before_name.stdout)
            self.assertNotEqual(after_name.stdout.strip(), base.identity["name"])
        else:
            self.assertNotEqual(after_name.returncode, 0)
            self.assertEqual(after_name.stdout.strip(), "")

        if before_all.returncode == 0:
            self.assertEqual(after_all.stdout, before_all.stdout)
        else:
            self.assertEqual(after_all.stdout.strip(), "")

        # 身份只写在仓库级配置里
        local_name = _git(["config", "--local", "user.name"], self.tmp)
        self.assertEqual(local_name.returncode, 0)
        self.assertEqual(local_name.stdout.strip(), base.identity["name"])
        local_email = _git(["config", "--local", "user.email"], self.tmp)
        self.assertEqual(local_email.stdout.strip(), base.identity["email"])

    # 6. worktree 创建与移除
    def test_06_worktree_create_and_remove(self):
        project = self.tmp / "proj"
        project.mkdir()
        (project / "baseline.txt").write_text("hello\n", encoding="utf-8")
        base = ensure_baseline(project)

        target = self.tmp / "wt"
        path = create_worktree(project, base.baseline_commit, target, "stage/plan")

        self.assertTrue(os.path.isabs(path))
        self.assertTrue(os.path.isdir(path))
        self.assertTrue((Path(path) / "baseline.txt").exists())

        listing = _git(["worktree", "list"], project).stdout
        real = os.path.realpath(target)
        self.assertTrue(
            any(real in line or str(target) in line for line in listing.splitlines()),
            listing,
        )

        remove_worktree(project, path)

        self.assertFalse(os.path.exists(path))
        listing_after = _git(["worktree", "list"], project).stdout
        self.assertFalse(
            any(real in line or str(target) in line for line in listing_after.splitlines()),
            listing_after,
        )

    # 7. 冻结 tag
    def test_07_freeze_tag(self):
        project = self.tmp / "proj"
        project.mkdir()
        ensure_baseline(project)

        tag = freeze_tag(project, "plan", 1)

        self.assertEqual(tag, "freeze/plan/v1")
        tags = _git(["tag", "--list"], project).stdout.split()
        self.assertIn("freeze/plan/v1", tags)

    # 9. 已是仓库且没有 .gitignore：平台不创建文件，只登记缺失条目
    def test_09_existing_repo_without_gitignore_is_not_touched(self):
        project = self.tmp / "user-repo"
        project.mkdir()
        self._make_user_repo(project)

        base = ensure_baseline(project)

        self.assertFalse(base.created_repo)
        self.assertFalse((project / ".gitignore").exists())
        self.assertFalse(base.gitignore_written)
        self.assertEqual(base.gitignore_appended, [])
        self.assertTrue(base.gitignore_missing)
        self.assertIn(".env", base.gitignore_missing)
        self.assertIn("*.key", base.gitignore_missing)
        # 用户仓库没被弄脏
        self.assertEqual(_git(["status", "--porcelain"], project).stdout.strip(), "")

        # 再跑一次不会因为平台自己造成的脏文件被拒
        again = ensure_baseline(project)
        self.assertFalse(again.created_repo)
        self.assertFalse((project / ".gitignore").exists())
        self.assertTrue(again.gitignore_missing)

    # 10. 已是仓库且 .gitignore 缺条目：文件内容不变，只登记缺失项
    def test_10_existing_repo_gitignore_content_unchanged(self):
        project = self.tmp / "user-repo"
        project.mkdir()
        gi = project / ".gitignore"
        gi.write_text(".env\n", encoding="utf-8")
        self._make_user_repo(project)
        before = gi.read_text(encoding="utf-8")

        base = ensure_baseline(project)

        self.assertFalse(base.created_repo)
        self.assertEqual(gi.read_text(encoding="utf-8"), before)
        self.assertFalse(base.gitignore_written)
        self.assertEqual(base.gitignore_appended, [])
        expected = [e for e in gitops.GITIGNORE_ENTRIES if e != ".env"]
        self.assertEqual(base.gitignore_missing, expected)
        self.assertNotIn(".env", base.gitignore_missing)
        self.assertEqual(_git(["status", "--porcelain"], project).stdout.strip(), "")

    # 8. detect 在非仓库目录
    def test_08_detect_non_repo(self):
        plain = self.tmp / "plain"
        plain.mkdir()

        state = detect(plain)

        self.assertIsInstance(state, RepoState)
        self.assertFalse(state.is_repo)
        self.assertIsNone(state.head)
        self.assertIsNone(state.branch)
        self.assertEqual(state.dirty_paths, [])


    def test_11_nested_project_inside_parent_repo_gets_own_git_and_manifest(self):
        """项目在外层仓库里时，必须建立项目专属 .git，而不是复用外层仓库。"""
        parent = self.tmp / "outer"
        parent.mkdir()
        self._make_user_repo(parent)
        parent_head = _git(["rev-parse", "HEAD"], parent).stdout.strip()

        project = parent / "project-a"
        project.mkdir()
        (project / "README.md").write_text("# 项目 A\n", encoding="utf-8")

        # 普通 detect 仍能看到外层仓库，但 own_root 模式必须识别为“没有自己的仓库”
        self.assertTrue(detect(project).is_repo)
        self.assertFalse(detect(project, own_root=True).is_repo)

        base = ensure_baseline(
            project, project_id="project-a", own_repo_only=True
        )
        self.assertTrue(base.created_repo)
        self.assertTrue((project / ".git").is_dir())
        self.assertNotEqual(base.baseline_commit, parent_head)
        self.assertEqual(base.manifest_path, gitops.PROJECT_MANIFEST_NAME)
        self.assertTrue(str(base.manifest_sha256).startswith("sha256:"))
        self.assertGreaterEqual(base.manifest_files, 2)

        verify = gitops.verify_project_manifest(str(project))
        self.assertTrue(verify["ok"], verify)
        self.assertEqual(verify["git"]["head"], base.baseline_commit)

        # 外层仓库没有被项目基线提交污染
        self.assertEqual(_git(["rev-parse", "HEAD"], parent).stdout.strip(), parent_head)
        self.assertIn("project-a/", _git(["status", "--porcelain"], parent).stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)
