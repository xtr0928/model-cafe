#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M8-T1 独立抽查（主会话自写，不看子代理的测试与报告）。

导出器的事实：
  T 导出结构与清单：能离线校验、哈希对得上、原包不动
  U 脱敏与路径卫生：不许带密钥样式、不许带主机绝对路径
  V 拒绝边界：坏包不导出、非空目录不覆盖、失败不留残骸
  W CLI：export 可用，import 只是骨架但可解析
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
PLATFORM_DIR = Path(os.environ.get("M8_SPOT_PLATFORM") or (ROOT / "platform"))
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

problems, count = [], 0


def check(name, cond, detail=""):
    global count
    count += 1
    if cond:
        print("  通过  %s" % name)
    else:
        print("  不过  %s  %s" % (name, detail))
        problems.append("%s %s" % (name, detail))


SRC = ROOT / "examples" / "flow-packages" / "plan-review-fix"


def tree_hashes(root):
    out = {}
    root = Path(root)
    for path in sorted(root.rglob("*")):
        if path.is_file():
            out[str(path.relative_to(root)).replace(os.sep, "/")] = \
                hashlib.sha256(path.read_bytes()).hexdigest()
    return out


def part_t():
    print("== T 导出结构与清单 ==")
    import flowpkg
    from share.export import export_package

    tmp = Path(tempfile.mkdtemp(prefix="m8spot-t-"))
    try:
        src_before = tree_hashes(SRC)
        out = tmp / "exported"
        result = export_package(SRC, out, git=False)
        check("T01 导出目录建出来了", out.is_dir())
        check("T02 返回结构里带 workflow_id／out／files",
              isinstance(result, dict) and result.get("workflow_id")
              and result.get("out") and isinstance(result.get("files"), int), result)

        findings = flowpkg.validate(str(out))
        errors = [str(f) for f in findings if getattr(f, "level", "") == "ERROR"]
        check("T03 导出物自己过十项校验", not errors, errors)

        # 清单与真实哈希一致
        manifest = flowpkg.load_json(str(out / flowpkg.MANIFEST_NAME))
        check("T04 清单里有 workflow_hash",
              isinstance(manifest.get("workflow_hash"), str)
              and manifest["workflow_hash"].startswith("sha256:"))

        flow = flowpkg.load_json(str(out / flowpkg.FLOW_NAME))
        check("T05 identity.id 等于目录名（否则自己校验不过）",
              flow["identity"]["id"] == out.name, flow["identity"]["id"])
        meta = json.loads((out / "meta.json").read_text(encoding="utf-8"))
        check("T06 meta 记下原 workflow id",
              meta.get("source_workflow_id") is not None, meta.get("source_workflow_id"))
        check("T07 meta 的 id 与 identity.id 一致",
              meta.get("id") == flow["identity"]["id"], meta.get("id"))

        # 原包一个字节都不许动
        src_after = tree_hashes(SRC)
        check("T08 原包文件集合不变", set(src_before) == set(src_after),
              set(src_before) ^ set(src_after))
        changed = [k for k in src_before if src_before[k] != src_after.get(k)]
        check("T09 原包内容一个字节都没变", not changed, changed)

        # 节点里不许留 harness（分享包要能跨机器）
        harnesses = [n.get("harness") for n in flow.get("nodes") or []
                     if n.get("harness") not in (None, "")]
        check("T10 节点 harness 已清空", not harnesses, harnesses)

        # 输出路径必须是包内相对路径
        bad = []
        for node in flow.get("nodes") or []:
            for port in (node.get("outputs") or []) + (node.get("inputs") or []):
                p = port.get("path")
                if isinstance(p, str) and (p.startswith("/") or ".." in p):
                    bad.append(p)
        check("T11 产物路径都是包内相对路径", not bad, bad)

        check("T12 没有偷偷建 git 仓（git=False）",
              not (out / ".git").exists())
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_u():
    print("== U 脱敏与路径卫生 ==")
    from share.export import export_package

    tmp = Path(tempfile.mkdtemp(prefix="m8spot-u-"))
    try:
        out = tmp / "clean"
        export_package(SRC, out, git=False)
        blob = ""
        for path in Path(out).rglob("*"):
            if path.is_file():
                blob += path.read_text(encoding="utf-8", errors="replace")
        check("U01 导出物里没有 sk- 样式串", "sk-" not in blob)
        check("U02 导出物里没有 Bearer", "Bearer " not in blob)
        check("U03 导出物里没有主机绝对路径 /Users",
              "/Users" not in blob, blob[:200])
        check("U04 导出物里没有 /home 与 /tmp 前缀",
              "/home/" not in blob and "/tmp/" not in blob)

        # 塞一个假密钥进源包副本，导出必须拒绝
        dirty = tmp / "dirtypkg"
        shutil.copytree(SRC, dirty)
        prompt = sorted((dirty / "prompts").glob("*.md"))[0]
        prompt.write_text(prompt.read_text(encoding="utf-8")
                          + "\napi_key = \"sk-liveFAKE0123456789abcdef\"\n",
                          encoding="utf-8")
        out2 = tmp / "dirty-out"
        try:
            export_package(dirty, out2, git=False)
            refused = None
        except Exception as exc:  # noqa: BLE001
            refused = exc
        check("U05 源包里有密钥样式串时拒绝导出", refused is not None,
              type(refused).__name__ if refused else "没拒绝")
        check("U06 拒绝后不留残骸", not out2.exists() or not any(out2.iterdir()),
              list(out2.iterdir()) if out2.exists() else None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_v():
    print("== V 拒绝边界 ==")
    from share.export import export_package

    tmp = Path(tempfile.mkdtemp(prefix="m8spot-v-"))
    try:
        broken = tmp / "broken"
        shutil.copytree(SRC, broken)
        (broken / "flow.json").write_text("{ not json", encoding="utf-8")
        out = tmp / "broken-out"
        try:
            export_package(broken, out, git=False)
            refused = None
        except Exception as exc:  # noqa: BLE001
            refused = exc
        check("V01 坏包（flow.json 不是 JSON）拒绝导出", refused is not None)
        check("V02 坏包不留输出目录", not out.exists())

        out2 = tmp / "nonempty"
        out2.mkdir()
        (out2 / "keep.txt").write_text("x", encoding="utf-8")
        try:
            export_package(SRC, out2, git=False)
            replaced = None
        except Exception as exc:  # noqa: BLE001
            replaced = exc
        check("V03 非空目录拒绝覆盖", replaced is not None)
        check("V04 拒绝后原目录内容还在",
              (out2 / "keep.txt").is_file() and
              (out2 / "keep.txt").read_text(encoding="utf-8") == "x")

        # 能读成 JSON、但校验不过的包（清单哈希被改）：导出前必须拦下。
        tampered = tmp / "tampered"
        shutil.copytree(SRC, tampered)
        import flowpkg as _fp
        man = json.loads((tampered / _fp.MANIFEST_NAME).read_text(encoding="utf-8"))
        man["workflow_hash"] = "sha256:" + "0" * 64
        (tampered / _fp.MANIFEST_NAME).write_text(
            json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
        out3 = tmp / "tampered-out"
        try:
            export_package(tampered, out3, git=False)
            tampered_refused = None
        except Exception as exc:  # noqa: BLE001
            tampered_refused = exc
        check("V07 清单哈希被篡改（JSON 合法但校验不过）必须拒绝导出",
              tampered_refused is not None)
        check("V08 被拒后不留输出目录",
              not out3.exists() or not any(out3.iterdir()))

        same = tmp / "same"
        try:
            export_package(SRC, SRC, git=False)
            self_export = None
        except Exception as exc:  # noqa: BLE001
            self_export = exc
        check("V05 不许导出到源包自己", self_export is not None)
        check("V06 源包在自导出尝试后仍完整",
              tree_hashes(SRC).get("flow.json") is not None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def part_w():
    print("== W CLI ==")
    tmp = Path(tempfile.mkdtemp(prefix="m8spot-w-"))
    try:
        out = tmp / "cli-out"
        env = dict(os.environ)
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        proc = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "export",
             str(SRC), str(out)],
            capture_output=True, text=True, env=env, timeout=180,
        )
        check("W01 CLI export 退出码 0", proc.returncode == 0, proc.stderr[-400:])
        check("W02 CLI export 真的建出目录", out.is_dir())

        helped = subprocess.run(
            [sys.executable, str(PLATFORM_DIR / "cli.py"), "import", "--help"],
            capture_output=True, text=True, env=env, timeout=120,
        )
        check("W03 import 子命令可解析", helped.returncode == 0, helped.stderr[-300:])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def guarded(name, fn):
    """一段出错也算「不过」：抽查不许因为异常逃逸而崩掉。"""
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 - 异常就是失败，不是崩溃
        check("%s 段没有抛异常" % name, False, "%s: %s" % (type(exc).__name__, exc))


def main():
    guarded("T", part_t)
    guarded("U", part_u)
    guarded("V", part_v)
    guarded("W", part_w)
    print("")
    print("独立抽查 %d 项" % count)
    if problems:
        print("不过 %d 项：" % len(problems))
        for item in problems:
            print("  - %s" % item)
        return 1
    print("独立抽查全过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
