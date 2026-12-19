#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 四项遗留抽查的变异测试：确认抽查真的咬得住。

做法：把 platform/ 与两个测试辅助文件拷到临时目录，只改**副本**里的实现，
用环境变量把抽查指到副本，跑独立进程；原始工作区一个字节都不动。

判定「抓住」：抽查退出码非 0，且 stdout 里有以「不过」开头的行。
每种变异独立进程；变异必须真的改变行为（替换不生效就报错，不算抓住）。

运行：python3 tests/probes/m4_leftovers_mutation.py
退出码：0 全部抓住；1 有漏网或变异无效。
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SPOT = ROOT / "tests" / "probes" / "m4_leftovers_spotcheck.py"

#: (名字, 相对 platform 的文件, 原文, 改成)
MUTATIONS = [
    (
        "M01 去掉 on_drain 钩子（拒绝退回阶段结束才落盘）",
        "host/acp.py",
        """        finally:
            on_drain = getattr(self, "on_drain", None)
            if on_drain is not None:
                on_drain()
""",
        """        finally:
            pass
""",
    ),
    (
        "M02 工头不给会话装 on_drain",
        "runner/runner.py",
        """    session.on_drain = lambda: _flush_denied(
        store,
        collector,
        run_id=run_id,
        stage_id=stage_id,
        attempt_id=attempt_id,
    )
""",
        """    session.on_drain = None
""",
    ),
    (
        "M03 收集器 drain 不清空（同一次拒绝重复写）",
        "runner/runner.py",
        """        with self._lock:
            items = list(self._items)
            self._items = []
        return items
""",
        """        with self._lock:
            items = list(self._items)
        return items
""",
    ),
    (
        "M04 允许覆盖已有的真实哈希",
        "runner/state.py",
        """            if row["workflow_hash"] != "sha256:unknown":
""",
        """            if False:
""",
    ),
    (
        "M05 完整解析后不回填哈希",
        "runner/runner.py",
        """        if hash_placeholder:
            hash_backfilled = state.backfill_run_workflow(
                run_id=run_id,
                workflow_id=flow.id,
                workflow_hash=flow.workflow_hash,
            )
""",
        """        if False:
            hash_backfilled = state.backfill_run_workflow(
                run_id=run_id,
                workflow_id=flow.id,
                workflow_hash=flow.workflow_hash,
            )
""",
    ),
    (
        "M06 体检不上报只读档位",
        "runner/preflight.py",
        """        readonly_tiers=tuple(readonly_tiers),
""",
        """        readonly_tiers=(),
""",
    ),
    (
        "M07 会话仍在主项目目录里跑（worktree 只建不用）",
        "runner/runner.py",
        """                project_dir=worktree_info["execution_dir"],
""",
        """                project_dir=project_dir,
""",
    ),
    (
        "M08 失败后不清理 worktree",
        "runner/runner.py",
        """def _worktree_abort(info, exc):
    \"\"\"失败 Attempt：先隔离再清理，并把结局附到原失败详情里。\"\"\"
    if info and info.get("active"):
""",
        """def _worktree_abort(info, exc):
    \"\"\"失败 Attempt：先隔离再清理，并把结局附到原失败详情里。\"\"\"
    if False and info and info.get("active"):
""",
    ),
    (
        "M09 非 edit 阶段也允许开 worktree",
        "runner/runner.py",
        """    if mode != "edit":
""",
        """    if False:
""",
    ),
    (
        "M10 成功阶段也把 worktree 删掉",
        "runner/runner.py",
        """    elif info.get("active"):
        info["status"] = "preserved"
""",
        """    elif info.get("active"):
        _worktree_cleanup(info)
        info["status"] = "cleaned"
""",
    ),
    (
        "M13 轮次失败一律按 internal（吞掉额度等原始类别）",
        "runner/runner.py",
        """        turn_error = turn.error if isinstance(turn.error, dict) else {}
        raw_category = str(turn_error.get("category") or "").strip()
        if raw_category:
            try:
                category = ErrorCategory(raw_category)
            except ValueError:
                pass
""",
        """        turn_error = turn.error if isinstance(turn.error, dict) else {}
        raw_category = str(turn_error.get("category") or "").strip()
""",
    ),
    (
        "M11 档位来源改成运行锁（冒充实测）",
        "runner/preflight.py",
        """                "source": "capability_profile",
                "reasons": list(tier_reasons),
""",
        """                "source": "runtime_mode_lock",
                "reasons": list(tier_reasons),
""",
    ),
    (
        "M12 只读等级改成沙箱级（夸大保证）",
        "runner/preflight.py",
        """                "modes": sorted(readonly_modes[role]),
                "tier": tier or "unavailable",
                "level": "audit-readonly",
""",
        """                "modes": sorted(readonly_modes[role]),
                "tier": tier or "unavailable",
                "level": "sandbox-readonly",
""",
    ),
]


def prepare(tmp):
    dest = Path(tmp)
    shutil.copytree(ROOT / "platform", dest / "platform",
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    (dest / "tests").mkdir()
    for name in ("test_acp.py", "test_m4_wiring.py"):
        shutil.copyfile(ROOT / "tests" / name, dest / "tests" / name)
    return dest


def apply_mutation(dest, rel, old, new):
    path = dest / "platform" / rel
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError("变异无效：%s 里原文出现 %d 次" % (rel, text.count(old)))
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def main():
    if not SPOT.is_file():
        print("抽查脚本不存在：%s" % SPOT)
        return 2

    missed = []
    invalid = []
    for name, rel, old, new in MUTATIONS:
        tmp = tempfile.mkdtemp(prefix="m4lm-")
        try:
            dest = prepare(tmp)
            try:
                apply_mutation(dest, rel, old, new)
            except Exception as exc:  # noqa: BLE001
                invalid.append("%s（%s）" % (name, exc))
                print("变异无效  %s  %s" % (name, exc))
                continue
            env = dict(os.environ)
            env["M4_SPOT_PLATFORM"] = str(dest / "platform")
            env["M4_SPOT_TESTS"] = str(dest / "tests")
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            proc = subprocess.run(
                [sys.executable, str(SPOT)],
                capture_output=True, text=True, env=env, timeout=300,
            )
            misses = [
                line for line in proc.stdout.splitlines()
                if line.strip().startswith("不过")
            ]
            if proc.returncode != 0 and misses:
                print("抓住  %s  (退出码 %d, 不过 %d 行)"
                      % (name, proc.returncode, len(misses)))
                print("        %s" % misses[0].strip()[:140])
            else:
                print("漏网  %s  (退出码 %d)" % (name, proc.returncode))
                print((proc.stdout or proc.stderr)[-1200:])
                missed.append(name)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    print("")
    print("变异测试 %d/%d 抓住" % (len(MUTATIONS) - len(missed) - len(invalid), len(MUTATIONS)))
    if invalid:
        print("变异无效 %d 项：%s" % (len(invalid), "；".join(invalid)))
    if missed:
        print("漏网 %d 项：%s" % (len(missed), "；".join(missed)))
        return 1
    return 0 if not invalid else 1


if __name__ == "__main__":
    sys.exit(main())
