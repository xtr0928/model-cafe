#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""维护工具验收：磁盘用量、完整性巡检、安全 GC、备份/恢复、项目重新基线化。"""

import json
import os
import shutil
import sys
import tempfile
import time
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import maintenance  # noqa: E402
from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from workbench.app import WorkbenchApp  # noqa: E402


class MaintenanceTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="cafe-maint-"))
        self.addCleanup(lambda: shutil.rmtree(self.tmp, ignore_errors=True))
        self.ws = self.tmp / "ws"
        self.app = WorkbenchApp(workspace=self.ws)

    def test_usage_verify_and_backup_restore(self):
        # 用量与完整性巡检
        usage = maintenance.disk_usage(self.ws)
        self.assertTrue(usage["exists"])
        self.assertGreaterEqual(usage["areas"]["projects"]["files"], 2)
        verified = maintenance.verify_workspace(self.ws)
        self.assertTrue(verified["ok"], verified)
        self.assertTrue(verified["events"]["chain_ok"])
        self.assertTrue(verified["projects"][0]["anchor_ok"])

        # 备份（含 SQLite 一致性快照）→ 恢复到新工作区
        archive = self.tmp / "backup.zip"
        result = maintenance.backup_workspace(self.ws, archive)
        self.assertTrue(result["ok"])
        self.assertGreaterEqual(result["file_count"], 3)
        with zipfile.ZipFile(archive) as zf:
            self.assertIn("BACKUP.json", zf.namelist())
            manifest = json.loads(zf.read("BACKUP.json").decode("utf-8"))
            self.assertEqual(manifest["kind"], "cafe.backup")
            self.assertTrue(manifest["manifest_sha256"].startswith("sha256:"))

        restored_ws = self.tmp / "restored"
        restored = maintenance.restore_backup(archive, restored_ws)
        self.assertTrue(restored["ok"])
        self.assertTrue((restored_ws / "data" / "platform.db").is_file())
        self.assertTrue((restored_ws / "projects" / "default" / "PROJECT.sha256.json").is_file())
        self.assertTrue((restored_ws / "projects" / "default" / ".git").is_dir())
        self.assertTrue(maintenance.verify_workspace(restored_ws)["ok"])

        # 目标非空且无 --force 必须拒绝
        with self.assertRaises(ValueError):
            maintenance.restore_backup(archive, restored_ws)

    def test_gc_dry_run_and_apply_only_touches_expired_imports(self):
        imports = self.ws / "imports"
        old = imports / "old-import"
        new = imports / "new-import"
        old.mkdir(parents=True, exist_ok=True)
        new.mkdir(parents=True, exist_ok=True)
        (old / "data.txt").write_text("old", encoding="utf-8")
        (new / "data.txt").write_text("new", encoding="utf-8")
        old_time = time.time() - 10 * 86400
        os.utime(old, (old_time, old_time))
        os.utime(old / "data.txt", (old_time, old_time))

        dry = maintenance.gc_workspace(self.ws, keep_import_days=3, apply=False)
        self.assertTrue(dry["dry_run"])
        paths = [item["path"] for item in dry["targets"]]
        self.assertIn(str(old.resolve()), paths)
        self.assertNotIn(str(new.resolve()), paths)
        self.assertTrue(old.exists())

        applied = maintenance.gc_workspace(self.ws, keep_import_days=3, apply=True)
        self.assertFalse(applied["dry_run"])
        self.assertFalse(old.exists())
        self.assertTrue(new.exists())

    def test_event_chain_anchor_export_and_verify(self):
        store = EventStore(self.ws / "data")
        try:
            for i in range(3):
                store.append("run.started", run_id="run-anchor", payload={"i": i})
        finally:
            store.close()
        anchor_path = self.tmp / "events-anchor.json"
        exported = maintenance.write_chain_anchor(self.ws, anchor_path)
        self.assertTrue(exported["ok"])
        self.assertTrue(anchor_path.is_file())

        report = maintenance.verify_workspace(self.ws, anchor_path=anchor_path)
        self.assertTrue(report["ok"], report)
        self.assertTrue(report["events"]["chain_ok"])
        self.assertTrue(report["events"]["anchor_checked"])
        self.assertTrue(report["events"]["anchor_ok"])

        anchor = json.loads(anchor_path.read_text(encoding="utf-8"))
        anchor["chain_head"] = "sha256:" + "f" * 64
        anchor_path.write_text(json.dumps(anchor), encoding="utf-8")
        bad = maintenance.verify_workspace(self.ws, anchor_path=anchor_path)
        self.assertFalse(bad["ok"], bad)
        self.assertFalse(bad["events"]["anchor_ok"], bad)

    def test_rebaseline_scans_secrets_and_updates_anchor(self):
        created = self.app.create_project({"name": "rebase-demo"})
        project_id = created["project"]["id"]
        project_dir = self.ws / "projects" / project_id
        anchor_path = self.ws / "data" / "project_anchors" / ("%s.json" % project_id)
        self.assertTrue(anchor_path.is_file())
        old_head = created["project"]["baseline_commit"]

        # 正常修改 → verify 失败；重新基线化后恢复
        (project_dir / "notes.md").write_text("新增说明\n", encoding="utf-8")
        self.assertFalse(self.app.verify_project(project_id)["ok"])
        rebased = maintenance.rebaseline_project(self.ws, project_id, confirm=True)
        self.assertTrue(rebased["ok"], rebased)
        self.assertNotEqual(rebased["baseline_commit"], old_head)
        verified = self.app.verify_project(project_id)
        self.assertTrue(verified["ok"], verified)
        self.assertTrue(verified["anchor_ok"], verified)

        # 疑似密钥文件阻止重新基线化（错误不回显密钥值）
        fake_secret = "sk-" + "Z" * 32
        (project_dir / "leak.txt").write_text(
            "API_KEY=" + fake_secret + "\n", encoding="utf-8"
        )
        with self.assertRaises(PlatformError) as ctx:
            maintenance.rebaseline_project(self.ws, project_id, confirm=True)
        self.assertIn("密钥", ctx.exception.message)
        self.assertNotIn(fake_secret, json.dumps(ctx.exception.to_dict(), ensure_ascii=False))

        # 未确认不得重新基线化
        (project_dir / "leak.txt").unlink()
        with self.assertRaises(ValueError):
            maintenance.rebaseline_project(self.ws, project_id, confirm=False)


if __name__ == "__main__":
    unittest.main(verbosity=2)
