#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读快照验收测试（M4 契约第 4 节）。

运行：python3 tests/test_m4_snapshot.py

只用标准库；所有 git 操作都在临时目录里做，不碰用户仓库。
"""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "platform"))

from runner.snapshot import (  # noqa: E402
    DEFAULT_MAX_BYTES,
    Snapshot,
    diff_snapshots,
    take_snapshot,
)


def git(repo, *args):
    subprocess.run(
        ["git"] + [str(a) for a in args],
        cwd=repo,
        check=True,
        capture_output=True,
        text=True,
    )


def make_repo(tmp):
    """建一个空仓库并配好提交身份。"""
    repo = os.path.join(tmp, "repo")
    os.makedirs(repo)
    git(repo, "init", "-q")
    git(repo, "config", "user.email", "probe@example.invalid")
    git(repo, "config", "user.name", "probe")
    git(repo, "config", "commit.gpgsign", "false")
    return repo


def write(repo, rel, content):
    path = os.path.join(repo, rel)
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent)
    mode = "wb" if isinstance(content, bytes) else "w"
    with open(path, mode) as handle:
        handle.write(content)
    return path


def commit_all(repo, message="init"):
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", message, "--no-gpg-sign")


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        digest.update(handle.read())
    return digest.hexdigest()


class SnapshotBasicsCase(unittest.TestCase):
    """快照本身的范围与摘要。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-snapshot-")
        self.repo = make_repo(self.tmp)
        write(self.repo, "a.txt", "hello\n")
        commit_all(self.repo)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_snapshot_shape(self):
        snap = take_snapshot(self.repo)
        self.assertIsInstance(snap, Snapshot)
        self.assertIsInstance(snap.taken_at, str)
        self.assertEqual(snap.root, os.path.abspath(self.repo))
        self.assertIsInstance(snap.status_porcelain, tuple)
        self.assertIsInstance(snap.files, dict)
        self.assertIsInstance(snap.digest_skipped, tuple)
        self.assertIsInstance(snap.ignored_prefixes, tuple)

    def test_regular_file_has_sha256(self):
        snap = take_snapshot(self.repo)
        entry = snap.files["a.txt"]
        self.assertEqual(set(entry), {"sha256", "bytes", "mtime_ns"})
        self.assertEqual(entry["sha256"], sha256_of(os.path.join(self.repo, "a.txt")))
        self.assertEqual(entry["bytes"], 6)
        self.assertEqual(snap.digest_skipped, ())

    def test_git_dir_is_ignored(self):
        snap = take_snapshot(self.repo)
        self.assertFalse([p for p in snap.files if p.startswith(".git")])
        self.assertIn(".git", snap.ignored_prefixes)

    def test_untracked_file_is_not_ignored(self):
        write(self.repo, "new.txt", "new\n")
        snap = take_snapshot(self.repo)
        self.assertIn("new.txt", snap.files)
        self.assertTrue(any("new.txt" in line for line in snap.status_porcelain))

    def test_gitignored_file_is_not_ignored(self):
        write(self.repo, ".gitignore", "ignored.txt\n")
        commit_all(self.repo, "add gitignore")
        write(self.repo, "ignored.txt", "hidden\n")
        snap = take_snapshot(self.repo)
        self.assertIn("ignored.txt", snap.files)

    def test_ignore_prefixes_are_skipped(self):
        write(self.repo, "runs/out.txt", "x\n")
        write(self.repo, "keep.txt", "y\n")
        snap = take_snapshot(self.repo, ignore_prefixes=("runs",))
        self.assertNotIn("runs/out.txt", snap.files)
        self.assertIn("keep.txt", snap.files)
        self.assertIn("runs", snap.ignored_prefixes)

    def test_status_porcelain_lists_changes(self):
        write(self.repo, "a.txt", "changed\n")
        snap = take_snapshot(self.repo)
        self.assertTrue(any(line.endswith("a.txt") for line in snap.status_porcelain))


class LargeFileCase(unittest.TestCase):
    """大文件只记大小，不静默跳过摘要。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-large-")
        self.repo = make_repo(self.tmp)
        write(self.repo, "big.bin", b"x" * 4096)
        write(self.repo, "small.txt", "s\n")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_large_file_records_size_only(self):
        snap = take_snapshot(self.repo, max_bytes=1024)
        entry = snap.files["big.bin"]
        self.assertIsNone(entry["sha256"])
        self.assertEqual(entry["bytes"], 4096)
        self.assertGreater(entry["mtime_ns"], 0)

    def test_large_file_goes_to_digest_skipped(self):
        snap = take_snapshot(self.repo, max_bytes=1024)
        self.assertIn("big.bin", snap.digest_skipped)
        self.assertNotIn("small.txt", snap.digest_skipped)

    def test_default_max_bytes(self):
        self.assertEqual(DEFAULT_MAX_BYTES, 1048576)

    def test_under_limit_file_still_hashed(self):
        snap = take_snapshot(self.repo, max_bytes=1024)
        self.assertIsNotNone(snap.files["small.txt"]["sha256"])


class SymlinkCase(unittest.TestCase):
    """符号链接按链接目标路径记录，不跟随。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-link-")
        self.repo = make_repo(self.tmp)
        write(self.repo, "target.txt", "target-content\n")
        os.symlink("target.txt", os.path.join(self.repo, "link.txt"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_symlink_digest_is_target_path_not_content(self):
        snap = take_snapshot(self.repo)
        entry = snap.files["link.txt"]
        expected = hashlib.sha256(b"target.txt").hexdigest()
        self.assertEqual(entry["sha256"], expected)
        self.assertNotEqual(entry["sha256"], sha256_of(os.path.join(self.repo, "target.txt")))

    def test_symlink_does_not_follow_target_changes(self):
        before = take_snapshot(self.repo)
        write(self.repo, "target.txt", "changed-content\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        changed = [item["path"] for item in diff["changed"]]
        self.assertNotIn("link.txt", changed)
        self.assertIn("target.txt", changed)

    def test_symlink_target_change_is_a_change(self):
        before = take_snapshot(self.repo)
        os.remove(os.path.join(self.repo, "link.txt"))
        os.symlink("other.txt", os.path.join(self.repo, "link.txt"))
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        self.assertIn("link.txt", [item["path"] for item in diff["changed"]])


class NestedRootCase(unittest.TestCase):
    """快照根是外层仓库子目录时，porcelain 状态也必须是快照根相对路径。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-nested-")
        self.repo = make_repo(self.tmp)
        write(self.repo, "sub/a.txt", "before\n")
        commit_all(self.repo)
        self.sub = os.path.join(self.repo, "sub")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_nested_root_paths_are_relative_to_snapshot(self):
        before = take_snapshot(self.sub)
        write(self.sub, "a.txt", "after\n")
        after = take_snapshot(self.sub)
        diff = diff_snapshots(before, after)
        self.assertIn("a.txt", [item["path"] for item in diff["changed"]])
        self.assertIn("a.txt", [item["path"] for item in diff["status_changed"]])
        self.assertTrue(any("a.txt" in line for line in after.status_porcelain))
        self.assertFalse(any("sub/a.txt" in line for line in after.status_porcelain))


class DiffCase(unittest.TestCase):
    """两次快照之间的差异分类。"""

    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="m4-diff-")
        self.repo = make_repo(self.tmp)
        write(self.repo, "keep.txt", "keep\n")
        write(self.repo, "change.txt", "before\n")
        write(self.repo, "gone.txt", "gone\n")
        commit_all(self.repo)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_no_change(self):
        diff = diff_snapshots(take_snapshot(self.repo), take_snapshot(self.repo))
        self.assertEqual(diff["changed"], [])
        self.assertEqual(diff["added"], [])
        self.assertEqual(diff["removed"], [])
        self.assertEqual(diff["status_changed"], [])

    def test_added_detected(self):
        before = take_snapshot(self.repo)
        write(self.repo, "new.txt", "new\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        added = [item["path"] for item in diff["added"]]
        self.assertIn("new.txt", added)
        item = [i for i in diff["added"] if i["path"] == "new.txt"][0]
        self.assertIsNone(item["before"])
        self.assertIsNotNone(item["after"]["sha256"])

    def test_untracked_added_detected(self):
        before = take_snapshot(self.repo)
        write(self.repo, "untracked.txt", "u\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        self.assertIn("untracked.txt", [item["path"] for item in diff["added"]])

    def test_removed_detected(self):
        before = take_snapshot(self.repo)
        os.remove(os.path.join(self.repo, "gone.txt"))
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        self.assertIn("gone.txt", [item["path"] for item in diff["removed"]])

    def test_changed_detected(self):
        before = take_snapshot(self.repo)
        write(self.repo, "change.txt", "after\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        item = [i for i in diff["changed"] if i["path"] == "change.txt"][0]
        self.assertNotEqual(item["before"]["sha256"], item["after"]["sha256"])

    def test_reverted_change_is_not_a_diff(self):
        before = take_snapshot(self.repo)
        write(self.repo, "change.txt", "temporary\n")
        write(self.repo, "change.txt", "before\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        self.assertEqual([i for i in diff["changed"] if i["path"] == "change.txt"], [])
        self.assertEqual(diff["added"], [])
        self.assertEqual(diff["removed"], [])

    def test_status_changed_detected(self):
        before = take_snapshot(self.repo)
        write(self.repo, "change.txt", "modified\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after)
        paths = [item["path"] for item in diff["status_changed"]]
        self.assertIn("change.txt", paths)

    def test_baseline_dirty_file_excluded(self):
        before = take_snapshot(self.repo)
        write(self.repo, "change.txt", "touched\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after, baseline_dirty=("change.txt",))
        self.assertEqual([i for i in diff["changed"] if i["path"] == "change.txt"], [])

    def test_baseline_dirty_directory_excluded(self):
        write(self.repo, "sub/inner.txt", "one\n")
        commit_all(self.repo, "add sub")
        before = take_snapshot(self.repo)
        write(self.repo, "sub/inner.txt", "two\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after, baseline_dirty=("sub/",))
        self.assertEqual([i for i in diff["changed"] if i["path"] == "sub/inner.txt"], [])

    def test_baseline_dirty_does_not_hide_other_files(self):
        before = take_snapshot(self.repo)
        write(self.repo, "change.txt", "touched\n")
        write(self.repo, "keep.txt", "touched too\n")
        after = take_snapshot(self.repo)
        diff = diff_snapshots(before, after, baseline_dirty=("change.txt",))
        self.assertIn("keep.txt", [item["path"] for item in diff["changed"]])

    def test_diff_rejects_non_snapshot(self):
        with self.assertRaises(Exception):
            diff_snapshots({}, take_snapshot(self.repo))


if __name__ == "__main__":
    unittest.main(verbosity=2)
