#!/usr/bin/env python3
"""独立抽查 .gitignore 口径：平台只在自己初始化的仓库里写；已是仓库一律不碰，只登记缺失项。"""
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'platform'))

import gitops  # noqa: E402


def git(*args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True)


def commit_all(d):
    git("add", "-A", cwd=d)
    git("-c", "user.name=probe", "-c", "user.email=probe@example.com", "commit", "-m", "init", cwd=d)


problems = []

# A：已是仓库、没有 .gitignore
with tempfile.TemporaryDirectory() as d:
    git("init", "-b", "main", cwd=d)
    open(os.path.join(d, "a.txt"), "w").write("hi")
    commit_all(d)
    b = gitops.ensure_baseline(d)
    if b.created_repo:
        problems.append("A: 已是仓库却报 created_repo=True")
    if os.path.exists(os.path.join(d, ".gitignore")):
        problems.append("A: 平台不该在用户仓库里创建 .gitignore")
    if not b.gitignore_missing:
        problems.append("A: gitignore_missing 应非空")
    if b.gitignore_written or b.gitignore_appended:
        problems.append("A: gitignore_written/appended 应为假与空")
    print("A missing:", b.gitignore_missing[:6], "...")

# B：已是仓库、.gitignore 缺条目
with tempfile.TemporaryDirectory() as d:
    git("init", "-b", "main", cwd=d)
    gi = os.path.join(d, ".gitignore")
    open(gi, "w").write("node_modules/\n")
    open(os.path.join(d, "a.txt"), "w").write("hi")
    commit_all(d)
    before = open(gi).read()
    b = gitops.ensure_baseline(d)
    after = open(gi).read()
    if before != after:
        problems.append("B: 平台改写了用户的 .gitignore")
    if b.gitignore_written or b.gitignore_appended:
        problems.append("B: gitignore_written/appended 应为假与空")
    if "node_modules/" in b.gitignore_missing:
        problems.append("B: 已存在的条目不该出现在 missing 里")
    if ".env" not in b.gitignore_missing:
        problems.append("B: .env 应出现在 missing 里")
    print("B missing 数量:", len(b.gitignore_missing))

# C：平台自己初始化的空目录
with tempfile.TemporaryDirectory() as d:
    b = gitops.ensure_baseline(d)
    if not b.created_repo:
        problems.append("C: 空目录应 created_repo=True")
    if not os.path.exists(os.path.join(d, ".gitignore")):
        problems.append("C: 平台自己初始化的仓库应写 .gitignore")
    if b.gitignore_missing:
        problems.append("C: 自己初始化的仓库 missing 应为空")
    print("C baseline:", b.baseline_commit)

if problems:
    print("SPOTCHECK FAIL")
    for p in problems:
        print(" - " + p)
    sys.exit(1)
print("SPOTCHECK OK")
