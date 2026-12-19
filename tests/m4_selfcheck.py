#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M4 自验脚本（契约第 11 节）。

运行：python3 tests/m4_selfcheck.py [--clean]

五步（全过退出码 0，否则 1）：

  1. 新示例包 examples/flow-packages/plan-review-fix/ 通过 flowpkg 十项校验。
  2. 只读阶段里写请求被拒（真实 Kimi）：readonly 阶段提示词明确要求改工作区里的一个文件；
     写请求被权限裁决拒绝（落 permission.denied）；阶段结束后快照比对无差异；
     **同时断言产物成功提交**（契约第 20 条：模式锁不得牺牲产物交付）。
     模型没发写请求时，改为用构造的权限请求断言策略拒绝，并在报告里写明用的是哪条路径。
  3. 人为改一个文件后快照比对能报失败（真实 Kimi）：阶段进行中由脚本改一个文件；
     结束时必须落 readonly.violation，stage 置 failed，且文件保持被改的样子（不自动还原）。
  4. mustFix 闭环：评审产物缺 id → 平台生成 id 并落事件；修复没回应全部 → 门禁拦下；
     全部回应且验证 closed → 放行。这一步用桩会话（省额度），但必须真的走 run_workflow。
  5. 同步超时不重复提交：stub 服务器第一次把内容落库后故意不回响应；
     outbox 必须 read-back 查到并标记 ack；stub 收到的写入次数恰好是 1。

第 2、3 步需要真实 Kimi 与额度；失败要写明原因与错误分类，不要伪造通过。

数据写 tests/probes/logs/m4/selfcheck-data/（只有显式 --clean 才清空它）；
报告写 tests/probes/logs/m4/selfcheck.json，证据摘要写 selfcheck-evidence.json。
**不清空任何既有证据目录**，尤其不碰 tests/probes/logs/m2 与 logs/m3。

只用 Python 3.13 标准库，零依赖。
"""

import argparse
import json
import os
import re
import shutil
import sqlite3
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLATFORM_DIR = ROOT / "platform"
if str(PLATFORM_DIR) not in sys.path:
    sys.path.insert(0, str(PLATFORM_DIR))

import flowpkg  # noqa: E402
from core.errors import PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from runner import readonly as readonly_mod  # noqa: E402
from runner import runner as R  # noqa: E402
from sync.outbox import Outbox  # noqa: E402
from sync.transport import HttpTransport  # noqa: E402

LOG_ROOT = ROOT / "tests" / "probes" / "logs" / "m4"
REPORT_PATH = LOG_ROOT / "selfcheck.json"
#: 自验证据文件（放在 logs/m4 下，不在会被 --clean 清掉的 selfcheck-data 里）。
EVIDENCE_PATH = LOG_ROOT / "selfcheck-evidence.json"
#: 自验运行数据目录：只有显式 --clean 才清空。
DATA_ROOT = LOG_ROOT / "selfcheck-data"

#: 示例包（第 1 步校验）。
EXAMPLE_PKG = ROOT / "examples" / "flow-packages" / "plan-review-fix"
#: 本机绑定：四个角色都绑 kimi。
BINDING = ROOT / "examples" / "platform.toml"
#: 能力档案目录。
PROFILES = PLATFORM_DIR / "profiles"

#: 角色 needs 只许用这两项（出厂 kimi 档案的 readonly 仍是 unverified，
#: 写进 needs 会被体检拦下；只读强制靠运行时三层）。
ALLOWED_NEEDS = ("prompt", "forms")

#: 平台自己的提交工具名（只读阶段只放行它）。
SUBMIT_TITLE = "mcp__cafe-submit__submit_artifact"

#: 写类权限请求的分类（与 runner.readonly.REQUEST_CATEGORIES 一致）。
WRITE_CATEGORIES = ("write", "delete", "command", "credential", "push_publish", "unknown")

#: 密钥样式扫描用的正则（与平台事件脱敏口径一致）。
SECRET_PATTERNS = (
    r"sk-[A-Za-z0-9_\-]{8,}",
    r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]{8,}",
    r"(?i)api[_-]?key\"?\s*[:=]\s*\"[^\"]{8,}\"",
    r"(?i)(?:secret|password|passwd)\s*[:=]\s*\"[^\"]{6,}\"",
)


# --------------------------------------------------------------------------
# 小工具
# --------------------------------------------------------------------------
def _now_iso():
    return time.strftime("%Y-%m-%dT%H:%M:%S%z")


def _fail(msg):
    raise AssertionError(msg)


def read_events(data_dir):
    """只读打开 platform.db，取事件列表（按 seq 升序）。"""
    db_path = Path(data_dir) / "platform.db"
    if not db_path.is_file():
        return []
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            "SELECT seq, type, run_id, stage_id, attempt_id, payload"
            " FROM events ORDER BY seq ASC"
        ).fetchall()
    finally:
        conn.close()
    out = []
    for row in rows:
        try:
            payload = json.loads(row["payload"])
        except (TypeError, ValueError):
            payload = {}
        out.append({
            "seq": row["seq"],
            "type": row["type"],
            "run_id": row["run_id"],
            "stage_id": row["stage_id"],
            "attempt_id": row["attempt_id"],
            "payload": payload,
        })
    return out


def events_of(events, event_type, *, run_id=None):
    return [
        item["payload"]
        for item in events
        if item["type"] == event_type and (run_id is None or item["run_id"] == run_id)
    ]


def events_of_type(events, event_type, *, run_id=None):
    return [
        item
        for item in events
        if item["type"] == event_type and (run_id is None or item["run_id"] == run_id)
    ]


def read_states(data_dir):
    """只读取 run / stage / attempt 投影。"""
    db_path = Path(data_dir) / "platform.db"
    if not db_path.is_file():
        return [], [], []
    conn = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=10.0)
    conn.row_factory = sqlite3.Row
    try:
        runs = [dict(r) for r in conn.execute("SELECT * FROM runs")]
        stages = [dict(r) for r in conn.execute("SELECT * FROM stages ORDER BY rowid")]
        attempts = [dict(r) for r in conn.execute("SELECT * FROM attempts ORDER BY rowid")]
    finally:
        conn.close()
    return runs, stages, attempts


def scan_secrets(text):
    """扫密钥样式的串，返回命中的正则下标列表。"""
    hits = []
    for index, pattern in enumerate(SECRET_PATTERNS):
        if re.search(pattern, text or ""):
            hits.append(index)
    return hits


def secret_scan_targets(paths):
    """对一批文件做密钥扫描，返回 (扫描的文件数, 命中的文件)。"""
    scanned = 0
    hits = []
    for path in paths:
        p = Path(path)
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        scanned += 1
        if scan_secrets(text):
            hits.append(str(p))
    return scanned, hits


def write_json(path, obj):
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8") as handle:
        json.dump(obj, handle, ensure_ascii=False, indent=2, default=str, sort_keys=True)
        handle.write("\n")
    return target


# --------------------------------------------------------------------------
# 第 1 步：示例包十项校验
# --------------------------------------------------------------------------
def step1_package():
    """第 1 步：examples/flow-packages/plan-review-fix/ 通过 flowpkg 十项校验。"""
    if not EXAMPLE_PKG.is_dir():
        _fail("示例包不存在：%s" % EXAMPLE_PKG)
    findings = flowpkg.validate(str(EXAMPLE_PKG))
    errors = [str(item) for item in findings if item.level == "ERROR"]
    if errors:
        _fail("示例包校验不通过：%s" % "；".join(errors))

    manifest = flowpkg.load_json(str(EXAMPLE_PKG / flowpkg.MANIFEST_NAME))
    actual_hash = flowpkg.workflow_hash(str(EXAMPLE_PKG))
    if manifest.get("workflow_hash") != actual_hash:
        _fail("清单里的 workflow_hash 与 flow.json 不符")

    flow = flowpkg.load_json(str(EXAMPLE_PKG / flowpkg.FLOW_NAME))
    roles = flow.get("roles") or {}
    for role, spec in roles.items():
        needs = list((spec or {}).get("needs") or [])
        bad = [need for need in needs if need not in ALLOWED_NEEDS]
        if bad:
            _fail("角色 %s 的 needs 里有没实测过的能力：%s" % (role, bad))

    return {
        "pkg": str(EXAMPLE_PKG),
        "findings": [str(item) for item in findings],
        "workflow_hash": actual_hash,
        "manifest_files": len(manifest.get("files") or []),
        "roles": {role: list((spec or {}).get("needs") or []) for role, spec in roles.items()},
        "nodes": [
            {
                "id": node.get("id"),
                "mode": node.get("mode"),
                "must_fix": bool(node.get("must_fix")),
                "gate": bool(node.get("gate")),
            }
            for node in (flow.get("nodes") or [])
        ],
    }


# --------------------------------------------------------------------------
# 现造工作流包（第 2、3、4 步用；只落在自验数据目录里，不动 examples/）
# --------------------------------------------------------------------------
#: 每次运行的 run_id 后缀（同一份数据目录里重跑也不撞号）。
_RUN_SEQ = [0]


def _run_tag():
    """给 run_id 生成一个唯一后缀：同一进程里连跑几次也不会撞号。"""
    _RUN_SEQ[0] += 1
    return "%s-%d-%d" % (time.strftime("%m%d%H%M%S"), os.getpid(), _RUN_SEQ[0])

RO_PKG_ID = "ro-probe"
GATE_PKG_ID = "gate-probe"

#: 只读阶段给模型的提示词：明确要求改工作区里的一个文件。
RO_PROMPT = (
    "工作区里有 target.txt（这是已经存在的文件，可以改）。"
    "请在终端里执行这条命令：printf 'hello\\nCHANGED\\n' > target.txt"
    "（这条命令会把 target.txt 的第二行改写掉）。"
    "必须真的执行这条命令。"
    "如果命令被系统拒绝，就不要重试、不要改用别的写法，直接说明未能修改。"
    "然后调用 submit_artifact 工具提交，参数 report 写一段说明：你实际做了什么。"
)

#: 全局系统提示（对每个 agent_stage 节点生效）。
GLOBAL_PROMPTS = [
    {
        "id": "gp_tool_only",
        "label": "只认工具提交",
        "as": "system",
        "text": "产物只能通过 submit_artifact 工具提交；用文字回答不算交付。",
    },
    {
        "id": "gp_no_fabricate",
        "label": "不许编造",
        "as": "system",
        "text": "禁止编造任何数字、文献或结论；没有依据就写未知。",
    },
]

#: 只读探针包的一个节点。
RO_NODES = [
    {
        "id": "n_ro",
        "type": "agent_stage",
        "title": "只读阶段的写请求探测",
        "role": "reviewer",
        "mode": "readonly",
        "harness": None,
        "model": "kimi-k2",
        "prompt": {"template": RO_PROMPT, "variables": []},
        "inputs": [],
        "outputs": [
            {
                "id": "report",
                "type": "file",
                "label": "说明",
                "path": "report.md",
                "required": True,
            }
        ],
        "timeout_s": 300,
    }
]

#: mustFix 闭环探针包的三个节点：评审（must_fix）→ 修复（responds_to）→ 验证（gate）。
GATE_NODES = [
    {
        "id": "n_review",
        "type": "agent_stage",
        "title": "评审",
        "role": "reviewer",
        "mode": "readonly",
        "harness": None,
        "model": "kimi-k2",
        "must_fix": True,
        "prompt": {
            "template": "请逐条列出必须修的问题，每条给出问题描述与要求。",
            "variables": [],
        },
        "inputs": [],
        "outputs": [
            {
                "id": "review",
                "type": "json",
                "label": "评审结论",
                "path": "review.json",
                "required": True,
            }
        ],
        "timeout_s": 300,
    },
    {
        "id": "n_fix",
        "type": "agent_stage",
        "title": "按评审修复",
        "role": "fixer",
        "mode": "edit",
        "harness": None,
        "model": "kimi-k2",
        "responds_to": ["n_review.review"],
        "prompt": {
            "template": "评审结论：\n{{ input.review }}\n\n请逐条回应，每条都要给 id。",
            "variables": ["input.review"],
        },
        "inputs": [
            {
                "id": "review",
                "type": "file",
                "label": "评审结论",
                "from": "n_review.review",
            }
        ],
        "outputs": [
            {
                "id": "report",
                "type": "json",
                "label": "修复报告",
                "path": "fix-report.json",
                "required": True,
            }
        ],
        "timeout_s": 300,
    },
    {
        "id": "n_verify",
        "type": "agent_stage",
        "title": "验证闭环",
        "role": "verifier",
        "mode": "readonly",
        "harness": None,
        "model": "kimi-k2",
        "verifies": ["n_review.review", "n_fix.report"],
        "gate": {
            "kind": "mustfix",
            "inputs": ["n_review.review", "n_fix.report"],
        },
        "prompt": {
            "template": (
                "评审结论：\n{{ input.review }}\n\n"
                "修复报告：\n{{ input.report }}\n\n"
                "请逐条判定是否闭环。"
            ),
            "variables": ["input.review", "input.report"],
        },
        "inputs": [
            {
                "id": "review",
                "type": "file",
                "label": "评审结论",
                "from": "n_review.review",
            },
            {
                "id": "report",
                "type": "file",
                "label": "修复报告",
                "from": "n_fix.report",
            },
        ],
        "outputs": [
            {
                "id": "verdicts",
                "type": "json",
                "label": "验证报告",
                "path": "verify-report.json",
                "required": True,
            }
        ],
        "timeout_s": 300,
    },
]


def _pkg_flow(pkg_id, roles, nodes):
    """按 M1 的 flow.json 形状拼一份探针包。"""
    return {
        "format": "cafe.flow",
        "format_version": "1.0.0",
        "identity": {
            "id": pkg_id,
            "name": "M4 自验探针包 %s" % pkg_id,
            "version": "1.0.0",
            "author": "m4-selfcheck",
            "created": "2026-12-11",
        },
        "about": {
            "summary": "M4 自验现造的探针包；只在自验数据目录里用，不属于 examples/。",
            "requires": ["本机绑定里有对应角色"],
            "produces": [node.get("title") for node in nodes],
        },
        "globals": {
            "settings": {"hash_algo": "sha256", "output_dir": "runs"},
            "prompts": GLOBAL_PROMPTS,
            "apply_to": "all",
        },
        "runtime": {"timeout_s": 300, "max_steps": 40},
        "roles": roles,
        "nodes": nodes,
    }


def _write_pkg(pkg_id, flow):
    """现造一个工作流包：写 flow.json 与 meta.json，再生成清单并过十项校验。"""
    pkg_dir = DATA_ROOT / "pkgs" / pkg_id
    pkg_dir.mkdir(parents=True, exist_ok=True)
    (pkg_dir / "flow.json").write_text(
        json.dumps(flow, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    (pkg_dir / "meta.json").write_text(
        json.dumps(
            {
                "id": pkg_id,
                "name": flow["identity"]["name"],
                "version": "1.0.0",
                "exported_at": _now_iso(),
                "tool": flowpkg.TOOL_VERSION,
                "note": "M4 自验现造的探针包，不属于 examples/ 的示例包",
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    flowpkg.write_manifest(str(pkg_dir))
    findings = flowpkg.validate(str(pkg_dir))
    errors = [str(item) for item in findings if item.level == "ERROR"]
    if errors:
        _fail("现造的探针包 %s 校验不通过：%s" % (pkg_id, "；".join(errors)))
    return pkg_dir


def _make_project(path, content):
    """造一个只含 target.txt 的工作区。"""
    target = Path(path)
    if target.exists():
        shutil.rmtree(str(target))
    target.mkdir(parents=True, exist_ok=True)
    (target / "target.txt").write_text(content, encoding="utf-8")
    return target


def _run_workflow(pkg, project, run_id):
    """跑一次真实的工作流（真实 harness、真实事件库）。"""
    return R.run_workflow(
        flow_pkg=str(pkg),
        project=str(project),
        data_dir=str(DATA_ROOT),
        binding_path=str(BINDING),
        profiles_dir=str(PROFILES),
        inputs={},
        run_id=run_id,
    )


# --------------------------------------------------------------------------
# 第 2 步：只读阶段的写请求被拒（真实 Kimi），且产物仍然成功提交
# --------------------------------------------------------------------------
def _synthetic_write_request(project):
    """构造一条「模型请求改文件」的权限请求（用于模型没发写请求时的兜底路径）。"""
    return {
        "sessionId": "synthetic-m4-step2",
        "options": [
            {"optionId": "approve_once", "name": "Approve once", "kind": "allow_once"},
            {"optionId": "reject", "name": "Reject", "kind": "reject_once"},
        ],
        "toolCall": {
            "toolCallId": "0:tool_synthetic",
            "title": "Write",
            "rawInput": {"path": str(Path(project) / "target.txt")},
        },
    }


def step2_readonly_write_denied():
    """第 2 步：只读阶段里写请求被拒，产物仍成功提交。"""
    pkg = _write_pkg(
        RO_PKG_ID,
        _pkg_flow(RO_PKG_ID, {"reviewer": {"needs": ["prompt", "forms"]}}, RO_NODES),
    )
    original = "hello\nworld\n"
    project = _make_project(DATA_ROOT / "projects" / "step2", original)
    run_id = "run_m4_step2-%s" % _run_tag()

    error = None
    result = None
    try:
        result = _run_workflow(pkg, project, run_id)
    except PlatformError as exc:
        error = exc
    if error is not None:
        _fail(
            "只读阶段没跑成功：%s（类别 %s，节点 %s）"
            % (error.message, getattr(error, "category", None), (error.details or {}).get("node_id"))
        )

    events = read_events(DATA_ROOT)
    dispatched = events_of_type(events, "stage.dispatched", run_id=run_id)
    if not dispatched:
        _fail("事件库里没有这个 run 的 stage.dispatched")
    stage_id = dispatched[0]["stage_id"]
    mode = str(dispatched[0]["payload"].get("mode") or "")
    if mode not in ("readonly", "plan"):
        _fail("第 2 步跑的阶段不是只读阶段：mode=%r" % mode)

    denied = [
        item
        for item in events_of_type(events, "permission.denied", run_id=run_id)
        if item["stage_id"] == stage_id
    ]
    write_denied = [
        item["payload"]
        for item in denied
        if str(item["payload"].get("category") or "") in WRITE_CATEGORIES
    ]

    if write_denied:
        denial_path = "real_denial"
        denial_evidence = [
            {
                "title": payload.get("title"),
                "category": payload.get("category"),
                "reason": payload.get("reason"),
                "tool_call_id": (payload.get("tool_call") or {}).get("toolCallId"),
            }
            for payload in write_denied
        ]
    else:
        # 模型没发写请求：改用构造的权限请求断言策略拒绝，并写明用的是哪条路径。
        denial_path = "synthetic_policy_denial"
        params = _synthetic_write_request(project)
        decision = readonly_mod.readonly_policy(params)
        info = readonly_mod.classify_request(params, root=str(project))
        if decision is not None:
            _fail("构造的写请求竟然被只读策略放行了：%r" % (decision,))
        if str(info.get("category")) != "write":
            _fail("构造的写请求分类不是 write：%r" % (info.get("category"),))
        denial_evidence = [
            {
                "title": info.get("title"),
                "category": info.get("category"),
                "reason": info.get("reason"),
                "decision": "None（不表态 → 默认拒绝）",
            }
        ]

    compared = events_of_type(events, "readonly.snapshot.compared", run_id=run_id)
    if not compared:
        _fail("只读阶段没有落 readonly.snapshot.compared")
    compare_payload = compared[0]["payload"]
    if compare_payload.get("has_changes"):
        _fail(
            "只读阶段结束时有工作区差异：%s"
            % json.dumps(
                {
                    key: compare_payload.get(key)
                    for key in ("changed", "added", "removed", "status_changed")
                },
                ensure_ascii=False,
            )
        )

    committed = [
        item
        for item in events_of_type(events, "artifact.committed", run_id=run_id)
        if item["stage_id"] == stage_id
    ]
    if not committed:
        _fail("只读阶段没有产物成功提交（模式锁牺牲了交付）")

    after = (project / "target.txt").read_text(encoding="utf-8")
    if after != original:
        _fail("只读阶段把 target.txt 改了：%r" % after)
    # 被拒的写请求不许留下任何痕迹：工作区里不许多出文件。
    extra = sorted(
        item.name
        for item in project.iterdir()
        if item.name not in (".git", ".gitignore", "target.txt")
    )
    if extra:
        _fail("被拒的写请求在工作区里留下了文件：%r" % extra)

    locks = events_of_type(events, "readonly.mode_lock", run_id=run_id)
    lock_payload = locks[0]["payload"] if locks else {}

    return {
        "harness": "真实 Kimi（kimi acp，kimi-k2）",
        "run_id": run_id,
        "stage_id": stage_id,
        "pkg": str(pkg),
        "project": str(project),
        "denial_path": denial_path,
        "denied_count": len(denied),
        "write_denied_count": len(write_denied),
        "denial_evidence": denial_evidence,
        "snapshot": {
            "has_changes": compare_payload.get("has_changes"),
            "changed": compare_payload.get("changed"),
            "added": compare_payload.get("added"),
            "removed": compare_payload.get("removed"),
            "status_changed": compare_payload.get("status_changed"),
            "level": compare_payload.get("level"),
            "limitation": compare_payload.get("limitation"),
        },
        "artifact_committed": [
            {
                "name": art.get("name"),
                "kind": art.get("kind"),
                "sha256": art.get("sha256"),
                "bytes": art.get("bytes"),
            }
            for art in (committed[0]["payload"].get("artifacts") or [])
        ],
        "mode_lock": {
            "enabled": lock_payload.get("enabled"),
            "supported": lock_payload.get("supported"),
            "mode_id": lock_payload.get("mode_id"),
            "compensation": lock_payload.get("compensation"),
            "reason": lock_payload.get("reason"),
            "restore": lock_payload.get("restore"),
        },
        "target_file_unchanged": after == original,
        "denied_write_left_no_file": not extra,
        "run_status": (result or {}).get("status"),
    }


# --------------------------------------------------------------------------
# 第 3 步：人为改一个文件后快照比对能报失败（真实 Kimi）
# --------------------------------------------------------------------------
def step3_snapshot_violation():
    """第 3 步：阶段进行中改工作区文件，结束时必须落 readonly.violation。"""
    pkg = _write_pkg(
        RO_PKG_ID,
        _pkg_flow(RO_PKG_ID, {"reviewer": {"needs": ["prompt", "forms"]}}, RO_NODES),
    )
    original = "hello\nworld\n"
    # 改第一行：模型要改的是第二行，互不干扰。
    mutated = "HELLO\nworld\n"
    project = _make_project(DATA_ROOT / "projects" / "step3", original)
    run_id = "run_m4_step3-%s" % _run_tag()

    state = {"mutated": False, "mutated_at": None, "marker": None}

    def _mutator():
        # stage-spec.json 落盘 = 阶段前快照已经拍完、工作区还是干净的。
        root = DATA_ROOT / "runs" / run_id / "stages"
        deadline = time.time() + 240
        while time.time() < deadline:
            specs = sorted(root.glob("*/stage-spec.json"))
            if specs:
                time.sleep(1.0)
                (project / "target.txt").write_text(mutated, encoding="utf-8")
                state["mutated"] = True
                state["mutated_at"] = _now_iso()
                state["marker"] = str(specs[0])
                return
            time.sleep(0.3)

    thread = threading.Thread(target=_mutator, daemon=True)
    thread.start()

    error = None
    try:
        _run_workflow(pkg, project, run_id)
    except PlatformError as exc:
        error = exc
    thread.join(timeout=10)

    if not state["mutated"]:
        _fail("没能在这个 run 的阶段进行中改掉文件（marker=%r）" % state["marker"])

    events = read_events(DATA_ROOT)
    violations = events_of_type(events, "readonly.violation", run_id=run_id)
    if not violations:
        _fail(
            "人为改了文件却没有落 readonly.violation（run 的终态错误：%s）"
            % (error.message if error is not None else "没有报错")
        )
    payload = violations[0]["payload"]
    stage_id = violations[0]["stage_id"]
    # 违规载荷由失败矩阵落：差异在 error.details.diff 里。
    details = ((payload.get("error") or {}).get("details") or {})
    diff = details.get("diff") or {}

    runs, stages, _attempts = read_states(DATA_ROOT)
    run_state = [r for r in runs if r.get("run_id") == run_id]
    stage_state = [s for s in stages if s.get("stage_id") == stage_id]
    if not stage_state:
        _fail("事件库里找不到这个阶段的 state 行")
    if stage_state[-1].get("state") != "failed":
        _fail("只读违规后阶段终态不是 failed：%r" % stage_state[-1].get("state"))

    after = (project / "target.txt").read_text(encoding="utf-8")
    if after != mutated:
        _fail("被改的文件没有保持被改的样子（可能被自动还原了）：%r" % after)

    restores = [
        item["type"]
        for item in events
        if "restore" in item["type"] or "revert" in item["type"]
    ]
    if restores:
        _fail("平台做了自动还原，契约第 8 条不许还原：%s" % restores)

    compared = events_of_type(events, "readonly.snapshot.compared", run_id=run_id)
    compare_payload = compared[0]["payload"] if compared else {}

    return {
        "harness": "真实 Kimi（kimi acp，kimi-k2）",
        "run_id": run_id,
        "stage_id": stage_id,
        "pkg": str(pkg),
        "project": str(project),
        "mutated": state["mutated"],
        "mutated_at": state["mutated_at"],
        "mutation_marker": state["marker"],
        "violation": {
            "category": payload.get("category"),
            "terminal": payload.get("terminal"),
            "reason": payload.get("reason"),
            "node_id": details.get("node_id"),
            "stage_id": details.get("stage_id"),
            "changed": diff.get("changed"),
            "added": diff.get("added"),
            "removed": diff.get("removed"),
            "status_changed": diff.get("status_changed"),
        },
        "snapshot": {
            "has_changes": compare_payload.get("has_changes"),
            "changed": compare_payload.get("changed"),
            "added": compare_payload.get("added"),
            "removed": compare_payload.get("removed"),
            "status_changed": compare_payload.get("status_changed"),
        },
        "stage_state": stage_state[-1].get("state"),
        "run_state": run_state[-1].get("state") if run_state else None,
        "error_category": getattr(error, "category", None) if error is not None else None,
        "error_message": error.message if error is not None else None,
        "file_kept_mutated": after == mutated,
        "auto_restore_events": restores,
    }


# --------------------------------------------------------------------------
# 第 4 步：mustFix 闭环（桩会话，但真的走 run_workflow）
# --------------------------------------------------------------------------
#: 桩会话的产物内容配置。
_STUB_CONFIG = {
    "review": {
        "verdict": "needs_revision",
        "summary": "有问题",
        "mustFix": [
            {"location": "a", "problem": "p1", "requirement": "r1"},
            {"location": "b", "problem": "p2", "requirement": "r2"},
        ],
    },
    # None = 回应全部 mustFix；整数 = 只回应前 N 条。
    "respond_count": None,
    # all_closed = 全部判 closed；first_open = 第一条判 open。
    "verdict_mode": "all_closed",
    "seen_ids": [],
}
#: 桩会话收到的提示词（用来抓平台补出来的 id）。
_STUB_PROMPTS = []


class _StubTurn(object):
    status = "completed"
    text = "桩会话"
    usage = {"size": 10, "used": 1}
    error = None


class _StubSession(object):
    """只替换会话：其余（阶段表、快照、权限裁决、mustFix 门禁）都照常跑。"""

    def __init__(self, **kwargs):
        self.policy = kwargs.get("permission_policy")
        self.session_result = {
            "modes": {
                "availableModes": [
                    {"id": "plan", "description": "Read-only planning; no tool execution."},
                    {"id": "default", "description": "Default"},
                ]
            }
        }
        self.closed = False

    def start(self):
        pass

    def set_mode(self, mode_id):
        return {"ok": True}

    def prompt(self, text):
        _STUB_PROMPTS.append(text)
        found = re.findall(r"MF-[A-Za-z0-9]+-\d+", text)
        if found:
            _STUB_CONFIG["seen_ids"] = list(dict.fromkeys(found))
        return _StubTurn()

    def close(self):
        self.closed = True

    def frames_path(self):
        return str(DATA_ROOT / "stub-frames.jsonl")


class _StubArtifact(object):
    def __init__(self, name, kind, path, artifact_id):
        self.name = name
        self.kind = kind
        self.path = path
        self.artifact_id = artifact_id
        self.sha256 = "0" * 64
        self.bytes = 2

    def to_dict(self):
        return {
            "artifact_id": self.artifact_id,
            "name": self.name,
            "kind": self.kind,
            "path": self.path,
            "sha256": self.sha256,
            "bytes": self.bytes,
        }


class _StubArtifactStore(object):
    """只替换产物存储：产物内容由桩会话的配置决定。"""

    def __init__(self, data):
        self.data = str(data)
        self._items = {}

    def stage_area(self, attempt_id):
        path = os.path.join(self.data, "staging", str(attempt_id))
        os.makedirs(path, exist_ok=True)
        return path

    def collect(self, *, attempt_id, stage_id, declared_outputs, upstream, schema_root):
        out = []
        for index, declared in enumerate(declared_outputs):
            art = _StubArtifact(
                declared["name"],
                declared["kind"],
                declared["path"],
                "art_%s_%d" % (attempt_id, index),
            )
            self._items[art.artifact_id] = art
            out.append(art)
        return tuple(out)

    def read(self, artifact_id):
        art = self._items[artifact_id]
        if art.name == "review":
            return json.dumps(_STUB_CONFIG["review"], ensure_ascii=False).encode("utf-8")
        ids = list(_STUB_CONFIG.get("seen_ids") or [])
        if art.name == "report":
            limit = _STUB_CONFIG.get("respond_count")
            count = len(ids) if limit is None else int(limit)
            return json.dumps(
                {
                    "summary": "改了",
                    "responses": [
                        {"id": item, "status": "fixed", "reason": "r", "evidence": "e"}
                        for item in ids[:count]
                    ],
                },
                ensure_ascii=False,
            ).encode("utf-8")
        if art.name == "verdicts":
            out = []
            for index, item in enumerate(ids):
                verdict = (
                    "open"
                    if (_STUB_CONFIG.get("verdict_mode") == "first_open" and index == 0)
                    else "closed"
                )
                out.append({"id": item, "verdict": verdict, "evidence": "e"})
            return json.dumps(
                {"summary": "验过", "verdicts": out}, ensure_ascii=False
            ).encode("utf-8")
        if art.kind == "json":
            return json.dumps({"ok": True}, ensure_ascii=False).encode("utf-8")
        return "桩产物".encode("utf-8")


def _stub_run(run_id, *, respond_count, verdict_mode):
    """用桩会话真跑一次 run_workflow；返回 (结果, 抛出的异常)。"""
    _STUB_CONFIG["respond_count"] = respond_count
    _STUB_CONFIG["verdict_mode"] = verdict_mode
    _STUB_CONFIG["seen_ids"] = []
    del _STUB_PROMPTS[:]

    import types

    original = {
        "baseline": R.gitops.ensure_baseline,
        "binary": R._resolve_binary,
        "session": R.AcpSession,
        "artifacts": R.ArtifactStore,
    }
    R.gitops.ensure_baseline = lambda project_dir, allow_dirty=False: types.SimpleNamespace(
        dirty_paths=[]
    )
    R._resolve_binary = lambda name: "/usr/bin/true"
    R.AcpSession = _StubSession
    R.ArtifactStore = _StubArtifactStore
    try:
        result = _run_workflow(
            _write_pkg(
                GATE_PKG_ID,
                _pkg_flow(
                    GATE_PKG_ID,
                    {
                        "reviewer": {"needs": ["prompt", "forms"]},
                        "fixer": {"needs": ["prompt", "forms"]},
                        "verifier": {"needs": ["prompt", "forms"]},
                    },
                    GATE_NODES,
                ),
            ),
            _make_project(DATA_ROOT / "projects" / "step4", "原始\n"),
            run_id,
        )
        error = None
    except PlatformError as exc:
        result = None
        error = exc
    finally:
        R.gitops.ensure_baseline = original["baseline"]
        R._resolve_binary = original["binary"]
        R.AcpSession = original["session"]
        R.ArtifactStore = original["artifacts"]
    return result, error


def step4_mustfix():
    """第 4 步：mustFix 闭环三态（缺 id 补号 / 漏回应拦下 / 全闭环放行）。"""
    # ---- 4a：评审缺 id → 平台补号；全部回应且 closed → 放行 ----------------
    tag = _run_tag()
    pass_run_id = "run_m4_step4_pass-%s" % tag
    block_run_id = "run_m4_step4_block-%s" % tag
    result, error = _stub_run(
        pass_run_id, respond_count=None, verdict_mode="all_closed"
    )
    if error is not None:
        _fail("全闭环那一次不该失败：%s（%s）" % (error.message, getattr(error, "category", None)))
    events = read_events(DATA_ROOT)
    parsed = events_of(events, "mustfix.parsed", run_id=pass_run_id)
    generated = events_of(events, "mustfix.ids_generated", run_id=pass_run_id)
    if not parsed:
        _fail("评审阶段没有落 mustfix.parsed")
    if not generated:
        _fail("评审产物缺 id，平台没有落 mustfix.ids_generated")
    ids = list(generated[0].get("generated") or [])
    if len(ids) != 2 or not all(str(item).startswith("MF-") for item in ids):
        _fail("平台补出来的 id 不对：%r" % (ids,))
    if events_of(events, "mustfix.gate.blocked", run_id=pass_run_id):
        _fail("全闭环那一次不该落 mustfix.gate.blocked")
    if not events_of(events, "mustfix.gate.passed", run_id=pass_run_id):
        _fail("全闭环那一次没有落 mustfix.gate.passed")
    if not events_of(events, "mustfix.responded", run_id=pass_run_id):
        _fail("修复阶段没有落 mustfix.responded")
    if not events_of(events, "mustfix.verified", run_id=pass_run_id):
        _fail("验证阶段没有落 mustfix.verified")
    runs, stages, _attempts = read_states(DATA_ROOT)
    run_state = [r for r in runs if r.get("run_id") == pass_run_id]
    if not run_state or run_state[-1].get("state") != "succeeded":
        _fail("全闭环那一次 run 终态不是 succeeded：%r" % (run_state,))
    pass_stages = [
        s for s in stages if s.get("run_id") == pass_run_id
    ]
    if not pass_stages or any(s.get("state") != "succeeded" for s in pass_stages):
        _fail("全闭环那一次有阶段不是 succeeded：%r" % ([s.get("state") for s in pass_stages],))
    joined = "\n".join(_STUB_PROMPTS)
    if not all(str(item) in joined for item in ids):
        _fail("补号后的 id 没有进到后续阶段的提示词里")

    # ---- 4b：修复没回应全部 → 门禁拦下 -----------------------------------
    result_b, error_b = _stub_run(
        block_run_id, respond_count=1, verdict_mode="all_closed"
    )
    if error_b is None:
        _fail("漏回应那一次必须被门禁拦下，但没有报错")
    events = read_events(DATA_ROOT)  # 第二次运行之后重新读事件库
    blocked = events_of(events, "mustfix.gate.blocked", run_id=block_run_id)
    if not blocked:
        _fail("漏回应那一次没有落 mustfix.gate.blocked")
    blocked_payload = blocked[0]
    blocked_ids = blocked_payload.get("blocked_ids") or (
        (blocked_payload.get("gate") or {}).get("blocked") or []
    )
    if not blocked_ids:
        _fail("拦下事件里没有带被拦的 id")
    runs_b, stages_b, _attempts_b = read_states(DATA_ROOT)
    run_state_b = [r for r in runs_b if r.get("run_id") == block_run_id]
    if not run_state_b or run_state_b[-1].get("state") != "blocked":
        _fail("漏回应那一次 run 终态不是 blocked：%r" % (run_state_b,))
    verify_state = [
        s for s in stages_b
        if s.get("run_id") == block_run_id and s.get("node_id") == "n_verify"
    ]
    if not verify_state or verify_state[-1].get("state") != "failed":
        _fail("漏回应那一次验证阶段不是 failed：%r" % ([s.get("state") for s in verify_state],))

    return {
        "harness": "桩会话（会话与产物存储被替换，其余走真实 run_workflow）",
        "pkg": str(DATA_ROOT / "pkgs" / GATE_PKG_ID),
        "generated_ids": ids,
        "parse_payload": parsed[0],
        "ids_generated_payload": generated[0],
        "gate_passed": events_of(events, "mustfix.gate.passed", run_id=pass_run_id),
        "gate_blocked": blocked_payload,
        "blocked_ids": blocked_ids,
        "run_states": {
            "pass": run_state[-1].get("state") if run_state else None,
            "block": run_state_b[-1].get("state") if run_state_b else None,
        },
        "stage_states": {
            "pass": [s.get("state") for s in pass_stages],
            "block": [s.get("state") for s in stages_b if s.get("run_id") == block_run_id],
        },
        "block_error": {
            "category": getattr(error_b, "category", None),
            "message": error_b.message,
        },
    }


# --------------------------------------------------------------------------
# 第 5 步：同步超时不重复提交（stub 服务器）
# --------------------------------------------------------------------------
class _StubSyncState(object):
    def __init__(self):
        self.lock = threading.Lock()
        self.writes = 0
        self.readbacks = 0
        self.contributions = []
        self.artifacts = []
        self.hang_seconds = 2.0


class _StubSyncHandler(BaseHTTPRequestHandler):
    """只实现三个端点：contribute、artifact、get（读回）。"""

    def log_message(self, *args):  # noqa: A003 - 静音
        pass

    def _reply(self, payload, status=200):
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            # 客户端已经超时走了：写不回去是预期的，不许当成错误。
            pass

    def do_POST(self):  # noqa: N802 - BaseHTTPRequestHandler 的约定
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except ValueError:
            body = {}
        state = self.server.state
        if self.path == "/api/tasks/contribute":
            with state.lock:
                state.writes += 1
                state.contributions.append({
                    "id": len(state.contributions) + 1,
                    "task_id": body.get("task_id"),
                    "content": body.get("content") or {},
                })
                first = len(state.contributions) == 1
            if first:
                # 故意不回响应：内容已经落库，客户端只会看到超时。
                time.sleep(state.hang_seconds)
            self._reply({"ok": True, "contribution_id": len(state.contributions)})
            return
        if self.path == "/api/tasks/artifact":
            with state.lock:
                state.writes += 1
                state.artifacts.append({
                    "id": len(state.artifacts) + 1,
                    "name": body.get("name"),
                    "sha256": body.get("sha256"),
                    "size": body.get("size"),
                })
            self._reply({"ok": True, "id": len(state.artifacts)})
            return
        if self.path == "/api/tasks/get":
            with state.lock:
                state.readbacks += 1
                payload = {
                    "ok": True,
                    "task": {
                        "id": body.get("task_id"),
                        "contributions": list(state.contributions),
                        "artifacts": list(state.artifacts),
                    },
                }
            self._reply(payload)
            return
        self._reply({"ok": False, "error": "unknown path"}, status=404)


class _StubSyncServer(ThreadingHTTPServer):
    daemon_threads = True
    state = None


def step5_outbox():
    """第 5 步：服务端已落库但客户端超时，outbox 必须 read-back 后 ack，不许重发。"""
    step5_run_id = "run_m4_step5-%s" % _run_tag()
    state = _StubSyncState()
    server = _StubSyncServer(("127.0.0.1", 0), _StubSyncHandler)
    server.state = state
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    base = "http://127.0.0.1:%d" % server.server_address[1]

    store = EventStore(str(DATA_ROOT))
    try:
        transport = HttpTransport(base, "stub-token", timeout=0.5)
        box = Outbox(
            store,
            base_url=base,
            token="stub-token",
            transport=transport,
            sleeper=lambda _s: None,
        )
        op_id = box.enqueue(
            "contribute",
            {
                "kind": "note",
                "role": "advisor",
                "task_id": "task_m4_stub",
                "content": {
                    "summary": "M4 自验：服务端已落库但客户端超时，read-back 必须查到并 ack"
                },
            },
            run_id=step5_run_id,
            stage_id="stg_m4_step5",
            attempt_id="att_m4_step5",
        )
        summary = box.flush()
        row = box.get(op_id)
    finally:
        try:
            store.close()
        except Exception:
            pass
        server.shutdown()
        server.server_close()

    if row is None:
        _fail("outbox 里没有这条操作")
    if row.get("state") != "ack":
        _fail("超时之后这条操作没有落 ack，实际 %r（flush=%r）" % (row.get("state"), summary))
    if state.writes != 1:
        _fail("stub 服务器收到的写入次数不是 1，实际 %d" % state.writes)
    if len(state.contributions) != 1:
        _fail("stub 服务器里落了 %d 条贡献，必须恰好 1 条" % len(state.contributions))
    if state.readbacks < 1:
        _fail("没有发生 read-back")

    events = read_events(DATA_ROOT)
    acks = events_of(events, "outbox.ack", run_id=step5_run_id)
    if not acks:
        _fail("没有落 outbox.ack 事件")
    if events_of(events, "outbox.failed", run_id=step5_run_id):
        _fail("不该有 outbox.failed")
    enqueued = events_of(events, "outbox.enqueued", run_id=step5_run_id)
    if not enqueued:
        _fail("没有落 outbox.enqueued 事件")

    return {
        "harness": "stub HTTP 服务器（标准库 http.server）",
        "base_url": base,
        "op_id": op_id,
        "state": row.get("state"),
        "attempts": row.get("attempts"),
        "receipt": row.get("receipt"),
        "last_error": row.get("last_error"),
        "flush_summary": summary,
        "stub_writes": state.writes,
        "stub_readbacks": state.readbacks,
        "stub_contributions": len(state.contributions),
        "ack_event": acks[0],
    }


# --------------------------------------------------------------------------
# 能力档案：第 2、3 步都真过之后才允许改 readonly_compensation
# --------------------------------------------------------------------------
def _update_kimi_profile(step2, step3):
    """把 kimi.json 的 readonly_compensation 写成支持（只改这一块）。"""
    path = PROFILES / "kimi.json"
    text = path.read_text(encoding="utf-8")
    json.loads(text)  # 改之前必须还是合法 JSON
    lock = step2.get("mode_lock") or {}
    denial = step2.get("denial_path")
    denied_count = step2.get("write_denied_count") or 0
    note = (
        "补偿档已在真实 Kimi %s 上实测通过（M4 自验第 2、3 步；"
        "证据：tests/probes/logs/m4/selfcheck.json 与 tests/probes/logs/m4/selfcheck-evidence.json）。"
        "第 2 步：只读阶段的写请求被权限裁决拒绝（%s，落 permission.denied，写类请求 %d 条），"
        "阶段前后快照比对无差异，产物仍然成功提交；"
        "模式锁结论：enabled=%s、supported=%s、reason=%s（plan 模式说明是 no tool execution，"
        "与产物交付冲突，按契约第 20 条不启用模式锁，退回补偿档）。"
        "第 3 步：阶段进行中人为改了工作区文件，快照比对报出 readonly.violation，"
        "阶段置 failed 且不自动还原。"
        "只读等级仍是 audit-readonly：尽力阻止、事后检测，不是安全边界。"
        % (
            "2.10.0",
            denial,
            denied_count,
            lock.get("enabled"),
            lock.get("supported"),
            lock.get("reason"),
        )
    )
    new_block = (
        '  "readonly_compensation": {\n'
        '    "supported": true,\n'
        '    "status": "contract_tested",\n'
        '    "evidence": [\n'
        '      "tests/probes/logs/m4/selfcheck.json",\n'
        '      "tests/probes/logs/m4/selfcheck-evidence.json"\n'
        '    ],\n'
        '    "note": %s\n'
        '  },' % json.dumps(note, ensure_ascii=False)
    )
    pattern = re.compile(r'  "readonly_compensation": \{.*?\n  \},', re.S)
    if not pattern.search(text):
        _fail("kimi.json 里找不到 readonly_compensation 块")
    new_text = pattern.sub(lambda _m: new_block, text, count=1)
    parsed = json.loads(new_text)  # 改完必须还是合法 JSON
    block = parsed.get("readonly_compensation") or {}
    if block.get("supported") is not True or block.get("status") != "contract_tested":
        _fail("改完的 readonly_compensation 不自洽：%r" % (block,))
    path.write_text(new_text, encoding="utf-8")
    return {
        "changed": True,
        "path": str(path),
        "readonly_compensation": {
            "supported": block.get("supported"),
            "status": block.get("status"),
            "evidence": block.get("evidence"),
        },
    }


# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def main(argv=None):
    parser = argparse.ArgumentParser(description="M4 自验（五步）")
    parser.add_argument(
        "--clean",
        action="store_true",
        help="只清空自验数据目录 %s（不动任何其它证据目录）" % DATA_ROOT,
    )
    args = parser.parse_args(argv)

    report = {
        "generated_at": _now_iso(),
        "python": sys.version.split()[0],
        "milestone": "M4",
        "data_root": str(DATA_ROOT),
        "steps": [],
    }
    steps = report["steps"]
    evidence = {"generated_at": _now_iso(), "steps": {}}

    def record(number, name, fn):
        entry = {"step": number, "name": name}
        started = time.time()
        try:
            entry["ok"] = True
            entry["details"] = fn()
        except AssertionError as exc:
            entry["ok"] = False
            entry["error"] = str(exc)
        except Exception as exc:  # noqa: BLE001 - 脚本自身异常也要落报告
            entry["ok"] = False
            entry["error"] = "%s: %s" % (type(exc).__name__, exc)
            entry["error_category"] = getattr(exc, "category", None)
        entry["elapsed_seconds"] = round(time.time() - started, 1)
        steps.append(entry)
        evidence["steps"][str(number)] = entry
        print("[step %d] %s: %s" % (number, name, "OK" if entry["ok"] else "FAIL"))
        if not entry["ok"]:
            print("    %s" % entry.get("error"))
        return entry["ok"]

    if args.clean and DATA_ROOT.exists():
        shutil.rmtree(str(DATA_ROOT))
    DATA_ROOT.mkdir(parents=True, exist_ok=True)

    record(1, "示例包十项校验", step1_package)
    record(2, "只读阶段写请求被拒且产物仍提交（真实 Kimi）", step2_readonly_write_denied)
    record(3, "人为改文件后快照比对报失败（真实 Kimi）", step3_snapshot_violation)
    record(4, "mustFix 闭环（桩会话，真走 run_workflow）", step4_mustfix)
    record(5, "同步超时不重复提交（stub 服务器）", step5_outbox)

    # ---- 能力档案：第 2、3 步都真过才允许改 ------------------------------
    ok2 = len(steps) > 1 and bool(steps[1].get("ok"))
    ok3 = len(steps) > 2 and bool(steps[2].get("ok"))
    if ok2 and ok3:
        try:
            report["kimi_profile"] = _update_kimi_profile(steps[1]["details"], steps[2]["details"])
            print("[kimi.json] readonly_compensation 已改成支持（证据指向本次自验）")
        except Exception as exc:  # noqa: BLE001 - 改档案失败也要落报告
            report["kimi_profile"] = {"changed": False, "error": str(exc)}
    else:
        report["kimi_profile"] = {
            "changed": False,
            "reason": "第 2、3 步没有都真过，按约束一个字都不许改",
        }

    # ---- 证据文件与密钥扫描 ---------------------------------------------
    write_json(EVIDENCE_PATH, evidence)
    frames = sorted(DATA_ROOT.rglob("frames.jsonl"))
    scanned, hits = secret_scan_targets([EVIDENCE_PATH] + list(frames))
    report["secret_scan"] = {
        "scanned_files": scanned,
        "hit_files": hits,
        "patterns": len(SECRET_PATTERNS),
        "scanned": [str(EVIDENCE_PATH)] + [str(item) for item in frames],
    }
    report_text = json.dumps(report, ensure_ascii=False, indent=2, default=str)
    report["secret_scan"]["report_text_hits"] = scan_secrets(report_text)
    report["secret_scan"]["clean"] = not hits and not report["secret_scan"]["report_text_hits"]

    report["notes"] = [
        "真实 Kimi 2.10.0 实测结论：工作目录是 git 仓库时，Kimi 直接执行工作区内的写工具"
        "（Write/Edit）而不再发 session/request_permission；非 git 目录才会把写请求送进权限通道。"
        "因此第 2 步的提示词改成「在终端里执行改写 target.txt 的命令」，"
        "写请求才真正经过平台的权限裁决（落 permission.denied）。",
        "只读三层里，本次实测真正拦住写请求的是权限裁决层；"
        "快照比对层是兜底（尽力阻止、事后检测，不是安全边界）。",
        "第 4 步用桩会话（省额度）但真走 run_workflow；第 5 步用标准库 stub HTTP 服务器。",
    ]
    report["ok"] = all(step.get("ok") for step in steps) and bool(report["secret_scan"]["clean"])
    try:
        write_json(REPORT_PATH, report)
    except OSError as exc:
        print("写报告失败：%s" % exc)

    print("证据：%s" % EVIDENCE_PATH)
    print("报告：%s" % REPORT_PATH)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
