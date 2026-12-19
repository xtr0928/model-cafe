#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""工作流解析：只认 M1 的 flow.json（format 为 cafe.flow）。

规矩（M3 契约第 3 节）：

- 十项校验与 workflow_hash 都直接用 platform/flowpkg.py，不自己重算哈希，
  也不造第二套工作流格式。
- 校验不通过就抛 PlatformError（PRECONDITION_FAILED），details 里带校验结论。
- nodes 按 inputs 的 from_ref 做拓扑排序；依赖成环由校验器第 03 项拦下。
- globals.prompts 里 apply_to 为 all 时对每个 agent_stage 节点生效。

只用标准库，零依赖。
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field

import flowpkg
from core.errors import ErrorCategory, PlatformError

# 只认这一个格式与主版本。
FLOW_FORMAT = "cafe.flow"
FLOW_FORMAT_MAJOR = "1"

# M3 执行 agent_stage；Workbench 追加确定性 json_validator 与被动 note 注入。
AGENT_STAGE = "agent_stage"
JSON_VALIDATOR = "json_validator"
NOTE = "note"
SUPPORTED_NODE_TYPES = (AGENT_STAGE, JSON_VALIDATOR, NOTE)


@dataclass(frozen=True)
class Port:
    """端口。输入端口的 from_ref 指来源（形如 n_plan.plan），None 表示外部输入。"""

    id: str
    type: str
    label: str
    path: str | None
    schema: str | None
    required: bool
    from_ref: str | None


@dataclass(frozen=True)
class Node:
    """工作流里的一个节点。"""

    id: str
    type: str
    title: str
    role: str | None
    mode: str | None
    worktree: bool
    prompt_template: str
    prompt_variables: tuple
    system_file: str | None
    inputs: tuple
    outputs: tuple
    timeout_s: int | None
    budget_tokens: int | None
    must_fix: bool
    gate: dict | None
    # 原始节点 JSON：给 note 注入、json_validator、discussion_pool 等扩展字段用。
    raw: dict = field(default_factory=dict)


@dataclass(frozen=True)
class Flow:
    """一份工作流定义。nodes 已按拓扑序排好。"""

    id: str
    name: str
    version: str
    workflow_hash: str
    roles: dict
    nodes: tuple
    runtime: dict
    globals_prompts: tuple


def _port(raw: dict, *, is_input: bool) -> Port:
    """把 flow.json 里的端口字典变成 Port。"""
    if not isinstance(raw, dict):
        raw = {}
    return Port(
        id=raw.get("id"),
        type=raw.get("type"),
        label=raw.get("label"),
        path=raw.get("path"),
        schema=raw.get("schema"),
        required=bool(raw.get("required", False)),
        from_ref=(raw.get("from") if is_input else None),
    )


def _node(raw: dict) -> Node:
    """把 flow.json 里的节点字典变成 Node。"""
    if not isinstance(raw, dict):
        raw = {}
    prompt = raw.get("prompt")
    prompt = prompt if isinstance(prompt, dict) else {}
    inputs = raw.get("inputs")
    outputs = raw.get("outputs")
    inputs = inputs if isinstance(inputs, list) else []
    outputs = outputs if isinstance(outputs, list) else []
    variables = prompt.get("variables")
    return Node(
        id=raw.get("id"),
        type=raw.get("type") or AGENT_STAGE,
        title=raw.get("title") or "",
        role=raw.get("role"),
        mode=raw.get("mode"),
        worktree=bool(raw.get("worktree", False)),
        prompt_template=prompt.get("template") or "",
        prompt_variables=tuple(variables) if isinstance(variables, list) else (),
        system_file=prompt.get("system_file"),
        inputs=tuple(_port(p, is_input=True) for p in inputs),
        outputs=tuple(_port(p, is_input=False) for p in outputs),
        timeout_s=raw.get("timeout_s"),
        budget_tokens=raw.get("budget_tokens"),
        must_fix=bool(raw.get("must_fix", False)),
        gate=raw.get("gate") if isinstance(raw.get("gate"), dict) else None,
        raw=dict(raw),
    )


def _upstream_ids(node: Node, known: set) -> set:
    """节点依赖的上游节点 id（来自 inputs 的 from_ref）。"""
    up = set()
    for port in node.inputs:
        if not port.from_ref:
            continue
        source = str(port.from_ref).split(".", 1)[0]
        if source in known and source != node.id:
            up.add(source)
    return up


def _topo_sort(nodes: list) -> tuple:
    """按 inputs 的 from_ref 做拓扑排序。

    深度优先：先走上游，再排自己，所以一条依赖链会连着排。
    同一层里按 flow.json 里的原始先后排，保证顺序稳定可预期。
    依赖成环由校验器第 03 项拦下；这里再兜一层，兜不住就报错。
    """
    by_id = {node.id: node for node in nodes}
    index = {node.id: pos for pos, node in enumerate(nodes)}
    known = set(by_id)

    order = []
    # 0：没访问过；1：在栈上；2：已完成。
    state = {}

    def visit(node_id, stack):
        mark = state.get(node_id, 0)
        if mark == 2:
            return
        if mark == 1:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "工作流依赖成环，无法排序",
                details={"cycle": stack[stack.index(node_id):] + [node_id]},
            )
        state[node_id] = 1
        deps = _upstream_ids(by_id[node_id], known)
        for dep in sorted(deps, key=lambda nid: index[nid]):
            visit(dep, stack + [node_id])
        state[node_id] = 2
        order.append(node_id)

    for node in nodes:
        visit(node.id, [])

    return tuple(by_id[nid] for nid in order)


def _globals_prompts(data: dict) -> tuple:
    """globals.prompts 数组；每条带上 globals.apply_to（缺省按 all 处理）。"""
    globals_raw = data.get("globals")
    globals_raw = globals_raw if isinstance(globals_raw, dict) else {}
    apply_to = globals_raw.get("apply_to")
    apply_to = apply_to if isinstance(apply_to, str) and apply_to else "all"
    prompts = globals_raw.get("prompts")
    prompts = prompts if isinstance(prompts, list) else []
    out = []
    for prompt in prompts:
        if not isinstance(prompt, dict):
            continue
        out.append(dict(prompt, apply_to=apply_to))
    return tuple(out)


def load_flow(pkg_dir) -> Flow:
    """读一个工作流包，返回 Flow。

    先跑 flowpkg 的十项校验；不通过抛 PlatformError（PRECONDITION_FAILED），
    details 里带每条校验结论。
    """
    pkg = os.path.abspath(os.fspath(pkg_dir))

    findings = flowpkg.validate(pkg)
    errors = [f for f in findings if f.level == "ERROR"]
    if errors:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "工作流包校验不通过：%s" % pkg,
            details={
                "pkg": pkg,
                "codes": sorted({f.code for f in errors}),
                "findings": [str(f) for f in findings],
                "errors": [str(f) for f in errors],
            },
        )

    data = flowpkg.load_json(os.path.join(pkg, flowpkg.FLOW_NAME))
    if not isinstance(data, dict):
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "flow.json 顶层必须是对象",
            details={"pkg": pkg},
        )

    fmt = data.get("format")
    if fmt != FLOW_FORMAT:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "只认 format 为 %s 的工作流包，实际是 %r" % (FLOW_FORMAT, fmt),
            details={"pkg": pkg, "format": fmt, "expected": FLOW_FORMAT},
        )
    fmt_version = data.get("format_version")
    fmt_major = str(fmt_version).split(".", 1)[0] if fmt_version is not None else ""
    if fmt_major != FLOW_FORMAT_MAJOR:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "不支持的 format_version：%r" % (fmt_version,),
            details={
                "pkg": pkg,
                "format_version": fmt_version,
                "expected_major": FLOW_FORMAT_MAJOR,
            },
        )

    identity = data.get("identity")
    identity = identity if isinstance(identity, dict) else {}

    roles_raw = data.get("roles")
    roles_raw = roles_raw if isinstance(roles_raw, dict) else {}
    roles = {}
    for name, spec in roles_raw.items():
        needs = spec.get("needs") if isinstance(spec, dict) else None
        roles[name] = tuple(needs) if isinstance(needs, list) else ()

    nodes_raw = data.get("nodes")
    nodes_raw = nodes_raw if isinstance(nodes_raw, list) else []
    nodes = _topo_sort([_node(raw) for raw in nodes_raw])

    runtime = data.get("runtime")
    runtime = dict(runtime) if isinstance(runtime, dict) else {}

    return Flow(
        id=identity.get("id"),
        name=identity.get("name"),
        version=identity.get("version"),
        # 哈希直接用 flowpkg 的实现，不自己重算。
        workflow_hash=flowpkg.workflow_hash(pkg),
        roles=roles,
        nodes=nodes,
        runtime=runtime,
        globals_prompts=_globals_prompts(data),
    )


def unsupported_nodes(flow) -> tuple:
    """工头明确拒绝的节点（discussion_pool、human 等）。

    agent_stage 由 harness 执行；json_validator 是确定性节点；note 是被动注入/展示
    节点，不单独占一个 stage。其余类型必须明确拒绝，不静默跳过。
    """
    return tuple(node for node in flow.nodes if node.type not in SUPPORTED_NODE_TYPES)
