#!/usr/bin/env python3
"""flowpkg —— 工作流导出包：格式、sha256 清单与十项校验器（只用标准库，零依赖）。

用法：
    python3 platform/flowpkg.py manifest <包目录>   # 生成或更新 MANIFEST.sha256.json
    python3 platform/flowpkg.py validate <包目录>   # 十项校验；退出码 0 通过 / 1 有错
    python3 platform/flowpkg.py hash <包目录>       # 打印 workflow_hash

退出码：0 通过；1 校验不通过；2 用法或读写错误。
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

TOOL_VERSION = "flowpkg/1.0.0"
MANIFEST_NAME = "MANIFEST.sha256.json"
FLOW_NAME = "flow.json"
META_NAME = "meta.json"
VAR_RE = re.compile(r"\{\{\s*([A-Za-z0-9_.\-]+)\s*\}\}")
SKIP_DIRS = {".git"}


class Finding:
    """一条校验结论。code 是十项编号（01 到 10）或 S（结构）。"""

    __slots__ = ("code", "level", "message")

    def __init__(self, code, level, message):
        self.code = code
        self.level = level
        self.message = message

    def __str__(self):
        return "%s %s %s" % (self.level, self.code, self.message)


def load_json(path):
    with open(path, "rb") as fh:
        return json.loads(fh.read().decode("utf-8"))


def canonical_bytes(obj):
    """规范化：键排序、紧凑分隔、不转义中文。同一份内容永远得到同一串字节。"""
    return json.dumps(obj, ensure_ascii=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _iter_tree(pkg):
    """遍历包内普通文件与符号链接（不跟随符号链接）。"""
    files_out = []
    links_out = []
    for root, dirs, files in os.walk(pkg, followlinks=False):
        kept_dirs = []
        for d in sorted(dirs):
            if d in SKIP_DIRS:
                continue
            full_dir = os.path.join(root, d)
            rel_dir = os.path.relpath(full_dir, pkg).replace(os.sep, "/")
            if os.path.islink(full_dir):
                links_out.append(rel_dir)
                continue
            kept_dirs.append(d)
        dirs[:] = kept_dirs
        for name in sorted(files):
            full = os.path.join(root, name)
            rel = os.path.relpath(full, pkg).replace(os.sep, "/")
            if os.path.islink(full):
                links_out.append(rel)
                continue
            if rel == MANIFEST_NAME:
                continue
            files_out.append(rel)
    return sorted(files_out), sorted(links_out)


def _safe_rel_path(rel):
    """包内相对路径：非空、非绝对、非 ~、不含 . / .. / 空段或盘符。"""
    if not isinstance(rel, str) or not rel.strip():
        return False
    norm = rel.replace("\\", "/")
    if norm.startswith("/") or norm.startswith("~") or os.path.isabs(rel):
        return False
    if re.match(r"^[A-Za-z]:/", norm):
        return False
    return not any(part in ("", ".", "..") for part in norm.split("/"))


def _safe_pkg_file(pkg, rel):
    """把包内相对路径解析成安全绝对路径；越界或符号链接返回 None。"""
    if not _safe_rel_path(rel):
        return None
    base = os.path.realpath(pkg)
    candidate = os.path.join(base, rel.replace("\\", "/"))
    # 逐段拒绝符号链接（避免包内 schema/prompt 指向主机文件）
    current = base
    for part in rel.replace("\\", "/").split("/"):
        current = os.path.join(current, part)
        if os.path.islink(current):
            return None
    real = os.path.realpath(candidate)
    if real != base and not real.startswith(base + os.sep):
        return None
    return candidate


def iter_files(pkg):
    """包内所有应登记的文件（相对路径，POSIX 分隔），跳过 .git、清单与符号链接。"""
    files_out, _links = _iter_tree(pkg)
    return files_out


def workflow_hash(pkg):
    return "sha256:" + sha256_bytes(canonical_bytes(load_json(os.path.join(pkg, FLOW_NAME))))


def build_manifest(pkg):
    files = []
    for rel in iter_files(pkg):
        full = os.path.join(pkg, rel)
        files.append({
            "path": rel,
            "size": os.path.getsize(full),
            "sha256": sha256_file(full),
        })
    return {
        "manifest_version": "1.0.0",
        "hash_algo": "sha256",
        "generated_at": datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds"),
        "tool_version": TOOL_VERSION,
        "workflow_hash": workflow_hash(pkg),
        "files": files,
    }


def write_manifest(pkg):
    data = build_manifest(pkg)
    path = os.path.join(pkg, MANIFEST_NAME)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2, sort_keys=True)
        fh.write("\n")
    return data

def _ports(node, key):
    value = node.get(key)
    return value if isinstance(value, list) else []


def _ref(text):
    """把 "节点.端口" 拆开；不是这个形状就返回 (None, None)。"""
    if not isinstance(text, str) or "." not in text:
        return None, None
    node_id, port_id = text.split(".", 1)
    if not node_id or not port_id:
        return None, None
    return node_id, port_id


def validate(pkg):
    findings = []

    def add(code, message, level="ERROR"):
        findings.append(Finding(code, level, message))

    try:
        flow = load_json(os.path.join(pkg, FLOW_NAME))
    except Exception as exc:
        add("S", "flow.json 读不出来：%s" % exc)
        return findings
    if not isinstance(flow, dict):
        add("S", "flow.json 顶层必须是对象")
        return findings
    for key in ("format", "format_version", "identity", "nodes"):
        if key not in flow:
            add("S", "flow.json 缺少顶层字段 %s" % key)
    identity = flow.get("identity") if isinstance(flow.get("identity"), dict) else {}
    nodes = flow.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        add("S", "flow.json 的 nodes 必须是非空数组")
        nodes = []
    roles = flow.get("roles") if isinstance(flow.get("roles"), dict) else {}

    meta = None
    meta_path = os.path.join(pkg, META_NAME)
    if os.path.exists(meta_path):
        try:
            meta = load_json(meta_path)
        except Exception as exc:
            add("S", "meta.json 读不出来：%s" % exc)
    else:
        add("S", "缺少 meta.json")

    # 包内不允许符号链接：防止 schema / prompt / 清单读取或复制主机文件。
    _files_all, symlinks = _iter_tree(pkg)
    for link in symlinks:
        add("S", "工作流包内不允许符号链接：%s" % link)

    manifest = None
    manifest_path = os.path.join(pkg, MANIFEST_NAME)
    if os.path.exists(manifest_path):
        try:
            manifest = load_json(manifest_path)
            if not isinstance(manifest, dict):
                add("09", "MANIFEST.sha256.json 顶层必须是对象")
                manifest = None
        except Exception as exc:
            add("09", "MANIFEST.sha256.json 读不出来：%s" % exc)
    else:
        add("09", "缺少 MANIFEST.sha256.json")

    # 01 阶段 id 唯一，且与目录名、meta.id 一致
    seen = {}
    for index, node in enumerate(nodes):
        if not isinstance(node, dict):
            add("S", "nodes[%d] 不是对象" % index)
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id:
            add("S", "nodes[%d] 缺少字符串 id" % index)
            continue
        if node_id in seen:
            add("01", "阶段 id 重复：%s（第 %d 与第 %d 个节点）" % (node_id, seen[node_id] + 1, index + 1))
        else:
            seen[node_id] = index
    node_map = {}
    for node in nodes:
        if isinstance(node, dict) and isinstance(node.get("id"), str):
            node_map.setdefault(node["id"], node)

    # 同一节点内端口 id 不可重复（否则 from 引用与产物名会产生歧义）。
    for node in nodes:
        if not isinstance(node, dict):
            continue
        nid = node.get("id")
        for key, label in (("inputs", "输入"), ("outputs", "输出")):
            seen_ports = set()
            for port in _ports(node, key):
                if not isinstance(port, dict):
                    continue
                pid = port.get("id")
                if isinstance(pid, str) and pid:
                    if pid in seen_ports:
                        add("S", "%s 的%s端口 id 重复：%s" % (nid, label, pid))
                    seen_ports.add(pid)

    dir_name = os.path.basename(os.path.abspath(pkg))
    ident_id = identity.get("id")
    if ident_id != dir_name:
        add("01", "identity.id（%s）与目录名（%s）不一致" % (ident_id, dir_name))
    if isinstance(meta, dict) and meta.get("id") != ident_id:
        add("01", "meta.id（%s）与 identity.id（%s）不一致" % (meta.get("id"), ident_id))

    def output_ids(node_id):
        node = node_map.get(node_id)
        if not node:
            return []
        return [p.get("id") for p in _ports(node, "outputs") if isinstance(p, dict)]

    # 02 输入引用的阶段与端口都存在
    edges = {}
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id:
            continue
        for port in _ports(node, "inputs"):
            if not isinstance(port, dict):
                continue
            ref = port.get("from")
            if ref in (None, ""):
                continue
            src_node, src_port = _ref(ref)
            if src_node is None:
                add("02", "%s 的输入 %s 的 from 不是“节点.端口”形状：%r" % (node_id, port.get("id"), ref))
                continue
            if src_node not in node_map:
                add("02", "%s 的输入 %s 引用了不存在的阶段：%s" % (node_id, port.get("id"), src_node))
                continue
            if src_port not in output_ids(src_node):
                add("02", "%s 的输入 %s 引用了 %s 上不存在的输出端口：%s" % (node_id, port.get("id"), src_node, src_port))
                continue
            edges.setdefault(src_node, []).append(node_id)

    # 除 inputs 外，gate.inputs / responds_to / verifies 也是“必须先有上游产物”的
    # 依赖边说；把它们纳入拓扑与成环检查，避免验证/修复阶段被排到评审之前。
    for node in nodes:
        if not isinstance(node, dict):
            continue
        consumer = node.get("id")
        if not isinstance(consumer, str) or not consumer or consumer not in node_map:
            continue
        dep_refs = []
        gate = node.get("gate")
        if isinstance(gate, dict) and isinstance(gate.get("inputs"), list):
            dep_refs.extend(r for r in gate["inputs"] if isinstance(r, str))
        for key in ("responds_to", "verifies"):
            value = node.get(key)
            if isinstance(value, list):
                dep_refs.extend(r for r in value if isinstance(r, str))
        for ref in dep_refs:
            src_node, src_port = _ref(ref)
            if src_node in node_map and src_port in output_ids(src_node):
                edges.setdefault(src_node, []).append(consumer)

    # 03 依赖关系无环
    color = {}
    path = []

    def dfs(node_id):
        color[node_id] = 1
        path.append(node_id)
        for nxt in edges.get(node_id, []):
            state = color.get(nxt, 0)
            if state == 0:
                if dfs(nxt):
                    return True
            elif state == 1:
                start = path.index(nxt)
                add("03", "依赖成环：%s" % " -> ".join(path[start:] + [nxt]))
                return True
        path.pop()
        color[node_id] = 2
        return False

    for node_id in list(node_map):
        if color.get(node_id, 0) == 0:
            dfs(node_id)

    # 04 节点类型、角色与能力要求
    valid_types = {"agent_stage", "discussion_pool", "human", "note", "json_validator"}
    condition_ops = {
        "eq", "ne", "gt", "gte", "lt", "lte", "in", "not_in",
        "contains", "exists", "truthy", "falsy", "empty", "not_empty",
    }
    unary_ops = {"exists", "truthy", "falsy", "empty", "not_empty"}

    def validate_note_condition(cond, note_id, target):
        if cond is None:
            return
        if isinstance(cond, str):
            if cond not in ("always", "never"):
                add("04", "%s 的条件字符串只允许 always / never：%r" % (note_id, cond))
            return
        if not isinstance(cond, dict):
            add("04", "%s 的 condition 必须是对象、always 或 never" % note_id)
            return
        op = cond.get("op")
        if op not in condition_ops:
            add("04", "%s 的 condition.op 不支持：%r" % (note_id, op))
            return
        if op not in unary_ops and "value" not in cond:
            add("04", "%s 的 condition.op=%s 必须提供 value" % (note_id, op))
        if "from" in cond:
            src_node, src_port = _ref(cond.get("from"))
            if src_node is None or src_node not in node_map or src_port not in output_ids(src_node):
                add("04", "%s 的 condition.from 引用了不存在的产物：%r" % (note_id, cond.get("from")))
        if "input" in cond:
            inp = cond.get("input")
            target_inputs = [p.get("id") for p in _ports(target, "inputs") if isinstance(p, dict)] if isinstance(target, dict) else []
            if not isinstance(inp, str) or inp not in target_inputs:
                add("04", "%s 的 condition.input 不是目标节点的输入端口：%r" % (note_id, inp))
        if "from" not in cond and "input" not in cond and op not in unary_ops:
            add("04", "%s 的 condition 必须指定 from 或 input" % note_id)

    def note_mode_of(node):
        mode = node.get("note_mode")
        if isinstance(mode, str) and mode.strip():
            return mode.strip()
        if node.get("target"):
            return "inject_prompt"
        if node.get("attached_to"):
            return "attach"
        return "floating"

    # 先把 note 的注入目标 / 模式建个索引，后面检查双向一致。
    note_by_id = {
        n.get("id"): n for n in nodes
        if isinstance(n, dict) and n.get("type") == "note" and isinstance(n.get("id"), str)
    }
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        kind = node.get("type", "agent_stage")
        if not isinstance(kind, str):
            add("04", "%s 的节点类型必须是字符串：%r" % (node_id, kind))
            continue
        if kind not in valid_types:
            add("04", "%s 的节点类型不认识：%r（允许：%s）" % (
                node_id, kind, " / ".join(sorted(valid_types))))
            continue
        if kind == "human":
            continue
        if kind == "note":
            nmode = note_mode_of(node)
            content = node.get("content")
            if content is None:
                content = node.get("text")
            if content is not None and not isinstance(content, str):
                add("04", "%s 的注释 content 必须是字符串" % node_id)
            if nmode == "floating":
                continue
            if nmode == "attach":
                attached = node.get("attached_to")
                if attached is not None and attached not in node_map:
                    add("04", "%s 的 attached_to 指向不存在的节点：%r" % (node_id, attached))
                continue
            if nmode != "inject_prompt":
                add("04", "%s 的 note_mode 不认识：%r（允许 floating / attach / inject_prompt）" % (node_id, nmode))
                continue
            if not isinstance(content, str) or not content.strip():
                add("04", "%s 是条件注入注释，content 不能为空" % node_id)
            target_id = node.get("target")
            target = node_map.get(target_id) if isinstance(target_id, str) else None
            if target is None:
                add("04", "%s 是注入注释，target 指向不存在的节点：%r" % (node_id, target_id))
            elif target.get("type", "agent_stage") != "agent_stage":
                add("04", "%s 的注入注释只能指向 agent_stage，实际是 %r" % (node_id, target.get("type")))
            pos = node.get("inject_position", "append")
            if pos not in ("prepend", "append"):
                add("04", "%s 的 inject_position 只能是 prepend / append：%r" % (node_id, pos))
            validate_note_condition(node.get("condition"), node_id, target)
            if target is not None:
                declared_notes = target.get("injected_notes")
                if not isinstance(declared_notes, list) or node_id not in declared_notes:
                    add("04", "%s 注入目标 %s 的 injected_notes 未声明该注释（注入两端一致）" % (node_id, target_id))
            continue
        if kind == "discussion_pool":
            participants = node.get("participants")
            if not isinstance(participants, list) or not participants:
                add("04", "%s 是讨论池，必须给出非空 participants" % node_id)
            else:
                for role in participants:
                    if not isinstance(role, str):
                        add("04", "%s 的参与者角色必须是字符串：%r" % (node_id, role))
                    elif role not in roles:
                        add("04", "%s 的参与者角色未在 roles 里定义：%s" % (node_id, role))
                chair = node.get("chair")
                if chair is not None and chair not in participants:
                    add("04", "%s 的 chair（%s）不在 participants 里" % (node_id, chair))
            if "rounds" in node:
                rounds = node.get("rounds")
                if not isinstance(rounds, int) or isinstance(rounds, bool) or not (1 <= rounds <= 20):
                    add("04", "%s 的 rounds 必须是 1..20 的整数：%r" % (node_id, rounds))
            if "first_round" in node and node.get("first_round") not in (
                    "parallel_independent", "round_robin", "sequential"):
                add("04", "%s 的 first_round 不认识：%r" % (node_id, node.get("first_round")))
            if "sync" in node and node.get("sync") not in (
                    "round_robin", "parallel", "sequential", "all"):
                add("04", "%s 的 sync 不认识：%r" % (node_id, node.get("sync")))
            for key in ("stale_after_seq", "stale_after_s"):
                if key in node:
                    val = node.get(key)
                    if not isinstance(val, (int, float)) or isinstance(val, bool) or val < 0:
                        add("04", "%s 的 %s 必须是非负数：%r" % (node_id, key, val))
            if "stop" in node:
                stop = node.get("stop")
                if not isinstance(stop, dict):
                    add("04", "%s 的 stop 必须是对象" % node_id)
                else:
                    mr = stop.get("max_rounds")
                    if mr is not None and (not isinstance(mr, int) or isinstance(mr, bool) or not (1 <= mr <= 20)):
                        add("04", "%s 的 stop.max_rounds 必须是 1..20 的整数" % node_id)
                    if stop.get("converge") is not None and not isinstance(stop.get("converge"), str):
                        add("04", "%s 的 stop.converge 必须是字符串" % node_id)
            continue
        if kind == "json_validator":
            # 确定性 JSON 输出校验器：无 role，必须有输入/输出和 schema。
            if not _ports(node, "inputs"):
                add("04", "%s 是 JSON 输出校验器，必须至少有一个输入端口" % node_id)
            outs = _ports(node, "outputs")
            if not outs:
                add("04", "%s 是 JSON 输出校验器，必须至少有一个输出端口" % node_id)
            out_ids = [p.get("id") for p in outs if isinstance(p, dict)]
            if not node.get("schema") and not isinstance(node.get("schema_inline"), dict):
                add("04", "%s 是 JSON 输出校验器，必须提供 schema 路径或 schema_inline" % node_id)
            if node.get("strict") is False:
                add("04", "%s 是 JSON 输出校验器，必须 fail-closed（strict 不能为 false）" % node_id)
            for key in ("data_output", "report_output"):
                if node.get(key) is not None and node.get(key) not in out_ids:
                    add("04", "%s 的 %s 不是已声明的输出端口：%r" % (node_id, key, node.get(key)))
            if "schema" in node and node.get("schema") is not None:
                sch = node.get("schema")
                if not isinstance(sch, str) or not sch.strip():
                    add("04", "%s 的 schema 必须是非空相对路径" % node_id)
                else:
                    on_disk = _safe_pkg_file(pkg, sch)
                    if on_disk is None:
                        add("06", "%s 的 JSON 校验器 schema 路径越界或不安全：%s" % (node_id, sch))
                        continue
                    if not os.path.isfile(on_disk):
                        add("06", "%s 的 JSON 校验器 schema 文件不存在：%s" % (node_id, sch))
                    else:
                        try:
                            loaded = load_json(on_disk)
                            if not isinstance(loaded, dict):
                                add("06", "%s 的 JSON 校验器 schema 顶层必须是对象" % node_id)
                        except Exception as exc:
                            add("06", "%s 的 JSON 校验器 schema 解析失败：%s" % (node_id, exc))
            if isinstance(node.get("schema_inline"), dict):
                pass
            continue

        # agent_stage
        role = node.get("role")
        if not isinstance(role, str) or role not in roles:
            add("04", "%s 的角色未在 roles 里定义：%r" % (node_id, role))
            continue
        # 字段类型防御：这些值会进入运行时字符串/数值处理，不能等到执行时才炸。
        mode = node.get("mode")
        if mode is not None and not isinstance(mode, str):
            add("04", "%s 的 mode 必须是字符串：%r" % (node_id, mode))
        worktree = node.get("worktree")
        if worktree is not None and not isinstance(worktree, bool):
            add("04", "%s 的 worktree 必须是布尔值：%r" % (node_id, worktree))
        timeout_s = node.get("timeout_s")
        if timeout_s is not None and (
            not isinstance(timeout_s, (int, float)) or isinstance(timeout_s, bool)
            or timeout_s <= 0
        ):
            add("04", "%s 的 timeout_s 必须是正数：%r" % (node_id, timeout_s))
        budget = node.get("budget_tokens")
        if budget is not None and (
            not isinstance(budget, int) or isinstance(budget, bool) or budget < 0
        ):
            add("04", "%s 的 budget_tokens 必须是非负整数：%r" % (node_id, budget))
        prompt_raw = node.get("prompt")
        if prompt_raw is not None and not isinstance(prompt_raw, dict):
            add("07", "%s 的 prompt 必须是对象" % node_id)

        role_def = roles.get(role)
        declared = role_def.get("needs", []) if isinstance(role_def, dict) else []
        if not isinstance(declared, list):
            add("04", "角色 %s 的 needs 必须是数组" % role)
            declared = []
        node_needs = node.get("needs")
        if node_needs is not None and not isinstance(node_needs, list):
            add("04", "%s 的 needs 必须是数组" % node_id)
            node_needs = []
        for need in node_needs or []:
            if not isinstance(need, str):
                add("04", "%s 的 needs 项必须是字符串：%r" % (node_id, need))
            elif need not in declared:
                add("04", "%s 要求的 needs 不在角色 %s 的 needs 里：%s" % (node_id, role, need))
        # agent 节点声明的 injected_notes 必须真实对得上 note 节点，且 target 指向自己。
        injected = node.get("injected_notes")
        if injected is not None and not isinstance(injected, list):
            add("04", "%s 的 injected_notes 必须是数组" % node_id)
            injected = []
        for note_id in injected or []:
            if not isinstance(note_id, str):
                add("04", "%s 的 injected_notes 项必须是字符串：%r" % (node_id, note_id))
                continue
            note_node = note_by_id.get(note_id)
            if note_node is None:
                add("04", "%s 的 injected_notes 引用了不存在的 note：%r" % (node_id, note_id))
            elif note_node.get("target") != node_id or note_mode_of(note_node) != "inject_prompt":
                add("04", "%s 的 injected_notes 与 note %s 的 target / note_mode 不一致" % (node_id, note_id))

    # 04b 端口声明：类型白名单、输出路径安全且同节点唯一
    valid_port_types = {"file", "text", "json"}
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        for key, label in (("inputs", "输入"), ("outputs", "输出")):
            seen_ids = set()
            seen_paths = set()
            for index, port in enumerate(_ports(node, key)):
                if not isinstance(port, dict):
                    add("04", "%s 的第 %d 个%s端口不是对象" % (node_id, index + 1, label))
                    continue
                pid = port.get("id")
                if not isinstance(pid, str) or not pid.strip():
                    add("04", "%s 的%s端口缺少字符串 id" % (node_id, label))
                elif pid in seen_ids:
                    add("04", "%s 的%s端口 id 重复：%s" % (node_id, label, pid))
                else:
                    seen_ids.add(pid)
                ptype = port.get("type")
                if ptype is not None and ptype not in valid_port_types:
                    add("04", "%s 的%s端口 %s 类型不认识：%r（允许：%s）" % (
                        node_id, label, pid, ptype, " / ".join(sorted(valid_port_types))))
                if key == "outputs":
                    path = port.get("path")
                    if not isinstance(path, str) or not path.strip():
                        add("04", "%s 的输出端口 %s 缺落盘 path" % (node_id, pid))
                    elif not _safe_rel_path(path):
                        add("04", "%s 的输出端口 %s 路径不安全：%r" % (node_id, pid, path))
                    elif path in seen_paths:
                        add("04", "%s 的输出端口路径重复：%s" % (node_id, path))
                    else:
                        seen_paths.add(path)

    # 05 门禁引用的产物存在
    for node in nodes:
        if not isinstance(node, dict):
            continue
        gate = node.get("gate")
        if gate is None:
            continue
        node_id = node.get("id")
        if not isinstance(gate, dict):
            add("05", "%s 的 gate 必须是对象" % node_id)
            continue
        if not gate.get("kind"):
            add("05", "%s 的 gate 缺少 kind" % node_id)
        refs = gate.get("inputs")
        if not isinstance(refs, list) or not refs:
            add("05", "%s 的 gate 必须给出非空 inputs" % node_id)
            continue
        for ref in refs:
            src_node, src_port = _ref(ref)
            if src_node is None or src_node not in node_map:
                add("05", "%s 的 gate 引用了不存在的阶段：%r" % (node_id, ref))
            elif src_port not in output_ids(src_node):
                add("05", "%s 的 gate 引用了 %s 上不存在的输出端口：%s" % (node_id, src_node, src_port))

    # 06 输出声明的 schema 文件存在且可解析
    for node in nodes:
        if not isinstance(node, dict):
            continue
        for port in _ports(node, "outputs"):
            if not isinstance(port, dict):
                continue
            schema = port.get("schema")
            if not schema:
                continue
            on_disk = _safe_pkg_file(pkg, schema) if isinstance(schema, str) else None
            if on_disk is None:
                add("06", "%s 的输出 %s 声明的 schema 路径越界或不安全：%r" % (node.get("id"), port.get("id"), schema))
                continue
            if not os.path.isfile(on_disk):
                add("06", "%s 的输出 %s 声明的 schema 文件不存在：%s" % (node.get("id"), port.get("id"), schema))
                continue
            try:
                load_json(on_disk)
            except Exception as exc:
                add("06", "%s 的输出 %s 的 schema 解析失败：%s（%s）" % (node.get("id"), port.get("id"), schema, exc))

    # 07 提示词变量一致
    for node in nodes:
        if not isinstance(node, dict):
            continue
        node_id = node.get("id")
        prompt = node.get("prompt")
        if prompt is None:
            continue
        if not isinstance(prompt, dict):
            add("07", "%s 的 prompt 必须是对象" % node_id)
            continue
        if "template" in prompt and prompt.get("template") is not None and not isinstance(prompt.get("template"), str):
            add("07", "%s 的 prompt.template 必须是字符串" % node_id)
        if "template_file" in prompt and prompt.get("template_file") is not None and not isinstance(prompt.get("template_file"), str):
            add("07", "%s 的 prompt.template_file 必须是字符串" % node_id)
        if "system_file" in prompt and prompt.get("system_file") is not None and not isinstance(prompt.get("system_file"), str):
            add("07", "%s 的 prompt.system_file 必须是字符串" % node_id)
        template = prompt.get("template")
        if isinstance(prompt.get("template_file"), str):
            tpath = _safe_pkg_file(pkg, prompt["template_file"])
            if tpath is None:
                add("07", "%s 的 template_file 路径越界或不安全：%s" % (node_id, prompt["template_file"]))
                template = None
            elif not os.path.isfile(tpath):
                add("07", "%s 的 template_file 不存在：%s" % (node_id, prompt["template_file"]))
                template = None
            else:
                with open(tpath, encoding="utf-8") as fh:
                    template = fh.read()
        if isinstance(prompt.get("system_file"), str):
            spath = _safe_pkg_file(pkg, prompt["system_file"])
            if spath is None:
                add("07", "%s 的 system_file 路径越界或不安全：%s" % (node_id, prompt["system_file"]))
            elif not os.path.isfile(spath):
                add("07", "%s 的 system_file 不存在：%s" % (node_id, prompt["system_file"]))
        if not isinstance(template, str):
            continue
        used = set(VAR_RE.findall(template))
        declared_raw = prompt.get("variables")
        if declared_raw is not None and not isinstance(declared_raw, list):
            add("07", "%s 的 prompt.variables 必须是数组" % node_id)
        declared = {
            item for item in declared_raw
            if isinstance(item, str)
        } if isinstance(declared_raw, list) else set()
        for name in sorted(used - declared):
            add("07", "%s 的模板用了未声明的变量：%s" % (node_id, name))
        for name in sorted(declared - used):
            add("07", "%s 声明了模板里没出现的变量：%s" % (node_id, name))

    # 08 mustFix 声明闭合（包层面只能校验声明；逐条 id 对账是运行时门禁）
    def reachable(start):
        if not isinstance(start, str):
            return set()
        found = set()
        todo = [start]
        while todo:
            cur = todo.pop()
            for nxt in edges.get(cur, []):
                if isinstance(nxt, str) and nxt not in found:
                    found.add(nxt)
                    todo.append(nxt)
        return found

    def refs_of(node, key):
        value = node.get(key)
        return [r for r in value if isinstance(r, str)] if isinstance(value, list) else []

    for node in nodes:
        if not isinstance(node, dict):
            continue
        for key in ("responds_to", "verifies"):
            for ref in refs_of(node, key):
                src_node, src_port = _ref(ref)
                if src_node is None or src_node not in node_map or src_port not in output_ids(src_node):
                    add("08", "%s 的 %s 引用了不存在的产物：%r" % (node.get("id"), key, ref))

    any_verifies = any(refs_of(n, "verifies") for n in nodes if isinstance(n, dict))
    for node in nodes:
        if not isinstance(node, dict) or not node.get("must_fix"):
            continue
        node_id = node.get("id")
        if not isinstance(node_id, str) or not node_id:
            continue
        outs = [p.get("id") for p in _ports(node, "outputs") if isinstance(p, dict)]
        down = reachable(node_id)
        responders = []
        for other in nodes:
            if not isinstance(other, dict):
                continue
            other_id = other.get("id")
            if not isinstance(other_id, str):
                continue
            for ref in refs_of(other, "responds_to"):
                src_node, src_port = _ref(ref)
                if src_node == node_id and src_port in outs:
                    responders.append(other_id)
                    if other_id not in down:
                        add("08", "%s 声明回应 %s，但它不在 %s 的下游" % (other_id, node_id, node_id))
        if not responders:
            add("08", "%s 声明 must_fix，但没有任何阶段用 responds_to 回应它" % node_id)
        if any_verifies:
            covered = False
            for other in nodes:
                if not isinstance(other, dict):
                    continue
                for ref in refs_of(other, "verifies"):
                    src_node, src_port = _ref(ref)
                    if src_node == node_id and src_port in outs:
                        covered = True
            if not covered:
                add("08", "%s 声明 must_fix，但没有任何阶段用 verifies 覆盖它" % node_id)

    # 09 清单与实际文件一致
    if isinstance(manifest, dict):
        entries = manifest.get("files")
        listed = {}
        if isinstance(entries, list):
            for item in entries:
                if isinstance(item, dict) and isinstance(item.get("path"), str):
                    listed[item["path"]] = item
        else:
            add("09", "MANIFEST.sha256.json 的 files 必须是数组")
        for rel, item in sorted(listed.items()):
            full = _safe_pkg_file(pkg, rel)
            if full is None:
                add("09", "清单登记了越界或不安全的路径：%s" % rel)
                continue
            if not os.path.isfile(full):
                add("09", "清单登记了不存在的文件：%s" % rel)
                continue
            size = os.path.getsize(full)
            if item.get("size") != size:
                add("09", "%s 的大小与清单不符：实际 %d，清单 %r" % (rel, size, item.get("size")))
            digest = sha256_file(full)
            if item.get("sha256") != digest:
                add("09", "%s 的 sha256 与清单不符：实际 %s，清单 %r" % (rel, digest[:12], str(item.get("sha256"))[:12]))
        for rel in iter_files(pkg):
            if rel not in listed:
                add("09", "文件未登记进清单：%s" % rel)

        # 10 workflow_hash 与 flow.json 一致
        declared_hash = manifest.get("workflow_hash")
        actual_hash = "sha256:" + sha256_bytes(canonical_bytes(flow))
        if declared_hash != actual_hash:
            add("10", "workflow_hash 与 flow.json 不符：实际 %s，清单 %r" % (actual_hash[:19], str(declared_hash)[:19]))

    return findings


def main(argv):
    if len(argv) != 3 or argv[1] not in ("manifest", "validate", "hash"):
        sys.stderr.write(__doc__)
        return 2
    command, pkg = argv[1], argv[2]
    if not os.path.isdir(pkg):
        sys.stderr.write("不是目录：%s\n" % pkg)
        return 2
    try:
        if command == "manifest":
            data = write_manifest(pkg)
            print("已写 %s：%d 个文件，workflow_hash=%s" % (MANIFEST_NAME, len(data["files"]), data["workflow_hash"]))
            return 0
        if command == "hash":
            print(workflow_hash(pkg))
            return 0
        findings = validate(pkg)
        errors = [f for f in findings if f.level == "ERROR"]
        for finding in findings:
            print(finding)
        if errors:
            print("不通过：%d 条错误" % len(errors))
            return 1
        print("通过：十项校验全过")
        return 0
    except Exception as exc:
        sys.stderr.write("出错：%s\n" % exc)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))

