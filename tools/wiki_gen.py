#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 代码 Wiki 生成器（零第三方依赖）。

用法：
    python3 tools/wiki_gen.py
    make wiki

生成内容：
    docs/wiki/README.md                Wiki 首页与阅读指南
    docs/wiki/architecture.md          架构、模块关系与核心执行链
    docs/wiki/files-index.md           全仓库文件索引
    docs/wiki/non-code-files.md        非代码文件目录（配置/文档/夹具/日志）
    docs/wiki/classes.md               全项目类与继承关系
    docs/wiki/function-index*.md       函数/方法速查索引（按区域拆分）
    docs/wiki/files/<path>.md          每个代码文件的逐函数详细页

范围：
- 详细页覆盖所有 tracked 的代码文件：.py / .js / .mjs / .sh / .html / .css 与 mc；
- Python 使用 AST 提取类、继承、方法、函数、嵌套函数、参数、注解、返回推断、
  调用、抛出异常与 docstring；JavaScript 使用静态正则提取函数与返回片段；
- 非代码文件（JSON/TOML/YAML/Markdown/日志/夹具等）统一进入 non-code-files.md。
"""

from __future__ import annotations

import ast
import hashlib
import json
import os
import posixpath
import re
import subprocess
import sys
import tomllib
from collections import OrderedDict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WIKI_DIR = ROOT / "docs" / "wiki"
FILES_DIR = WIKI_DIR / "files"
FUNCTION_INDEX_DIR = WIKI_DIR / "function-index"

CODE_SUFFIXES = (".py", ".js", ".mjs", ".sh", ".html", ".css")
CODE_NAMES = {"mc"}
IGNORED_PREFIXES = ("docs/wiki/",)
IGNORED_DIRS = {".git", "__pycache__", "reference", "exports", "workbench_data", ".venv", "node_modules"}

VERB_MAP = (
    ("get_", "获取"), ("list_", "列出"), ("load_", "加载"), ("read_", "读取"),
    ("write_", "写入"), ("save_", "保存"), ("create_", "创建"), ("build_", "构建"),
    ("make_", "构造"), ("parse_", "解析"), ("validate_", "校验"), ("check_", "检查"),
    ("verify_", "核验"), ("resolve_", "解析"), ("ensure_", "确保"), ("run_", "运行"),
    ("start_", "启动"), ("stop_", "停止"), ("cancel_", "取消"), ("handle_", "处理"),
    ("do_", "处理"), ("render_", "渲染"), ("find_", "查找"), ("scan_", "扫描"),
    ("detect_", "探测"), ("extract_", "提取"), ("normalize_", "归一化"),
    ("format_", "格式化"), ("append_", "追加"), ("delete_", "删除"), ("remove_", "删除"),
    ("update_", "更新"), ("transition_", "状态迁移"), ("dispatch_", "分发"),
    ("collect_", "收集"), ("emit_", "发射"), ("open_", "打开"), ("close_", "关闭"),
    ("flush_", "刷写"), ("export_", "导出"), ("import_", "导入"), ("plan_", "规划"),
    ("recommend_", "推荐"), ("queue_", "排队"), ("mark_", "标记"), ("record_", "记录"),
    ("emit_", "产生"), ("apply_", "应用"), ("propose_", "提议"), ("approve_", "批准"),
    ("reject_", "拒绝"), ("execute_", "执行"), ("fetch_", "请求"), ("probe_", "探测"),
    ("select_", "选择"), ("pick_", "挑选"), ("rank_", "排序"), ("score_", "评分"),
    ("diff_", "比较差异"), ("compare_", "比较"), ("snapshot_", "快照"), ("restore_", "恢复"),
    ("backup_", "备份"), ("gc_", "回收"), ("usage_", "统计用量"), ("label_", "生成标签"),
    ("short_", "缩短"), ("pretty_", "格式化"), ("json_", "JSON 处理"),
)

JS_VERB_MAP = {
    "render": "渲染", "load": "加载", "refresh": "刷新", "fetch": "获取", "api": "调用 API",
    "open": "打开", "close": "关闭", "toggle": "切换", "show": "显示", "hide": "隐藏",
    "format": "格式化", "esc": "HTML 转义", "bind": "绑定", "create": "创建", "update": "更新",
    "delete": "删除", "handle": "处理", "build": "构建", "collect": "收集", "pretty": "格式化",
    "toast": "显示提示", "state": "状态", "badge": "生成徽章", "event": "事件", "parse": "解析",
    "reset": "重置", "clear": "清空", "copy": "复制", "download": "下载", "upload": "上传",
    "start": "启动", "stop": "停止", "save": "保存", "run": "运行", "submit": "提交",
    "select": "选择", "pick": "挑选", "sync": "同步", "scroll": "滚动", "focus": "聚焦",
    "navigate": "导航", "route": "路由", "init": "初始化", "mount": "挂载",
}


# --------------------------------------------------------------------------
# 基础工具
# --------------------------------------------------------------------------
def tracked_files() -> list[str]:
    """返回所有纳入仓库的文件（含未提交的新文件，排除 wiki 自身与运行目录）。"""
    names: set[str] = set()
    try:
        raw = subprocess.check_output(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=str(ROOT),
        )
        names.update(p for p in raw.decode("utf-8", "replace").split("\0") if p)
    except Exception:
        for base, dirs, files in os.walk(ROOT):
            dirs[:] = [d for d in dirs if d not in IGNORED_DIRS]
            for name in files:
                rel = Path(base, name).relative_to(ROOT).as_posix()
                names.add(rel)
    names.add("tools/wiki_gen.py")
    out = []
    for rel in sorted(names):
        if rel.startswith(IGNORED_PREFIXES):
            continue
        parts = rel.split("/")
        if any(part in IGNORED_DIRS for part in parts):
            continue
        if not (ROOT / rel).is_file():
            continue
        out.append(rel)
    return out


def is_code_file(rel: str) -> bool:
    name = posixpath.basename(rel)
    if name in CODE_NAMES:
        return True
    return name.endswith(CODE_SUFFIXES)


def is_python_file(rel: str) -> bool:
    if rel.endswith(".py"):
        return True
    if posixpath.basename(rel) == "mc":
        try:
            first = (ROOT / rel).read_text(encoding="utf-8", errors="replace").splitlines()[0]
            return "python" in first
        except Exception:
            return False
    return False


def read_text(rel: str) -> str:
    try:
        return (ROOT / rel).read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def md_escape(value) -> str:
    text = str(value if value is not None else "")
    text = text.replace("\\", "\\\\").replace("|", "\\|").replace("\n", " ")
    return text.strip()


def td(value, limit: int | None = None) -> str:
    text = str(value if value is not None else "").strip()
    if limit and len(text) > limit:
        text = text[: limit - 1].rstrip() + "…"
    return md_escape(text)


def clean_doc(doc) -> str:
    if not doc:
        return ""
    lines = [line.rstrip() for line in str(doc).strip().splitlines()]
    while lines and not lines[0].strip():
        lines.pop(0)
    return "\n".join(lines).strip()


def first_sentence(doc: str) -> str:
    for line in (doc or "").splitlines():
        line = line.strip()
        if line:
            return re.sub(r"^[-*#>\s]+", "", line).strip()
    return ""


def humanize_identifier(name: str) -> str:
    text = re.sub(r"^_+", "", str(name or ""))
    text = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", text)
    text = text.replace("_", " ").strip()
    return text


def code_link_from_page(source_rel: str, page_rel: str) -> str:
    """从 wiki 页面（相对 docs/wiki）计算到仓库源码的相对链接。"""
    page_dir = posixpath.dirname(page_rel)  # e.g. files/platform/core
    # page lives under docs/wiki/<page_rel>
    wiki_rel_from_repo = posixpath.join("docs", "wiki", page_dir or ".")
    return posixpath.relpath(source_rel, start=wiki_rel_from_repo)


def wiki_link_from_page(target_rel: str, page_rel: str) -> str:
    """从 wiki 页面到另一个 wiki 页面（target_rel 相对 docs/wiki）的相对链接。"""
    page_dir = posixpath.dirname(page_rel)
    return posixpath.relpath(target_rel, start=page_dir or ".")


def anchor_slug(value: str) -> str:
    digest = hashlib.sha1(str(value).encode("utf-8")).hexdigest()[:10]
    clean = re.sub(r"[^A-Za-z0-9_.-]+", "-", str(value)).strip("-")[:40]
    return "%s-%s" % (clean or "x", digest)


# --------------------------------------------------------------------------
# Python AST 分析
# --------------------------------------------------------------------------
def _unparse(node, default="") -> str:
    if node is None:
        return default
    try:
        return ast.unparse(node)
    except Exception:
        return default


def _arg_records(args: ast.arguments) -> list[dict]:
    records: list[dict] = []
    pos = list(args.posonlyargs) + list(args.args)
    defaults = [None] * (len(pos) - len(args.defaults)) + list(args.defaults)
    posonly_count = len(args.posonlyargs)
    for index, arg in enumerate(pos):
        records.append({
            "name": arg.arg,
            "annotation": _unparse(arg.annotation, ""),
            "default": _unparse(defaults[index], "") if defaults[index] is not None else "",
            "kind": "仅位置参数" if index < posonly_count else "位置参数",
            "required": defaults[index] is None,
        })
    if args.vararg is not None:
        records.append({
            "name": "*" + args.vararg.arg,
            "annotation": _unparse(args.vararg.annotation, ""),
            "default": "",
            "kind": "可变位置参数",
            "required": False,
        })
    if args.kwonlyargs and args.vararg is None:
        records.append({
            "name": "*",
            "annotation": "",
            "default": "",
            "kind": "仅关键字分隔符",
            "required": False,
        })
    for arg, default in zip(args.kwonlyargs, args.kw_defaults):
        records.append({
            "name": arg.arg,
            "annotation": _unparse(arg.annotation, ""),
            "default": _unparse(default, "") if default is not None else "",
            "kind": "仅关键字参数",
            "required": default is None,
        })
    if args.kwarg is not None:
        records.append({
            "name": "**" + args.kwarg.arg,
            "annotation": _unparse(args.kwarg.annotation, ""),
            "default": "",
            "kind": "可变关键字参数",
            "required": False,
        })
    return records


def _format_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    parts: list[str] = []
    pos = list(node.args.posonlyargs) + list(node.args.args)
    defaults = [None] * (len(pos) - len(node.args.defaults)) + list(node.args.defaults)
    posonly_count = len(node.args.posonlyargs)

    def one(arg, default):
        text = arg.arg
        if arg.annotation is not None:
            text += ": " + _unparse(arg.annotation)
        if default is not None:
            text += " = " + _unparse(default)
        return text

    for index, arg in enumerate(pos):
        parts.append(one(arg, defaults[index]))
        if index + 1 == posonly_count and posonly_count:
            parts.append("/")
    if node.args.vararg is not None:
        text = "*" + node.args.vararg.arg
        if node.args.vararg.annotation is not None:
            text += ": " + _unparse(node.args.vararg.annotation)
        parts.append(text)
    elif node.args.kwonlyargs:
        parts.append("*")
    for arg, default in zip(node.args.kwonlyargs, node.args.kw_defaults):
        parts.append(one(arg, default))
    if node.args.kwarg is not None:
        text = "**" + node.args.kwarg.arg
        if node.args.kwarg.annotation is not None:
            text += ": " + _unparse(node.args.kwarg.annotation)
        parts.append(text)
    prefix = "async " if isinstance(node, ast.AsyncFunctionDef) else ""
    ret = " -> " + _unparse(node.returns) if node.returns is not None else ""
    return "%sdef %s(%s)%s" % (prefix, node.name, ", ".join(parts), ret)


def _iter_function_nodes(node: ast.AST):
    """遍历函数体，但不进入嵌套函数/类/lambda。"""
    for child in ast.iter_child_nodes(node):
        if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            continue
        yield child
        yield from _iter_function_nodes(child)


def _callee_name(call: ast.Call) -> str:
    text = _unparse(call.func, "")
    text = text.split("(")[0]
    return text.split(".")[-1] if text else ""


def _infer_expr_type(expr) -> str:
    if expr is None:
        return "None"
    if isinstance(expr, ast.Constant):
        value = expr.value
        if value is None:
            return "None"
        return type(value).__name__
    if isinstance(expr, ast.Dict):
        return "dict"
    if isinstance(expr, ast.List):
        return "list"
    if isinstance(expr, ast.Tuple):
        return "tuple"
    if isinstance(expr, ast.Set):
        return "set"
    if isinstance(expr, ast.JoinedStr):
        return "str"
    if isinstance(expr, (ast.BoolOp, ast.Compare)):
        return "bool"
    if isinstance(expr, (ast.ListComp, ast.GeneratorExp, ast.SetComp)):
        return "list/生成器"
    if isinstance(expr, ast.DictComp):
        return "dict"
    if isinstance(expr, ast.Call):
        name = _callee_name(expr)
        known = {"dict", "list", "tuple", "str", "int", "float", "bool", "set", "bytes", "Path"}
        if name in known:
            return name
        return "%s()" % name if name else "表达式"
    if isinstance(expr, ast.Name):
        return "变量 %s" % expr.id
    if isinstance(expr, ast.Attribute):
        return "属性 %s" % _unparse(expr, "")
    if isinstance(expr, ast.Await):
        return "await 结果"
    if isinstance(expr, ast.IfExp):
        left = _infer_expr_type(expr.body)
        right = _infer_expr_type(expr.orelse)
        return left if left == right else "%s|%s" % (left, right)
    return "表达式"


def _analyze_function_body(node) -> dict:
    calls: list[str] = []
    raises: list[str] = []
    returns: list[str] = []
    saw_return = False
    for child in _iter_function_nodes(node):
        if isinstance(child, ast.Call):
            name = _callee_name(child)
            if name and name not in calls:
                calls.append(name)
        elif isinstance(child, ast.Raise):
            exc = child.exc
            if exc is not None:
                text = _unparse(exc, "异常")
                text = text.split("(")[0].split(".")[-1]
                if text and text not in raises:
                    raises.append(text)
        elif isinstance(child, ast.Return):
            saw_return = True
            value = _infer_expr_type(child.value)
            if value not in returns:
                returns.append(value)
        elif isinstance(child, ast.Yield) and "生成器" not in returns:
            returns.append("生成器")
        elif isinstance(child, ast.YieldFrom) and "生成器" not in returns:
            returns.append("生成器")
    if not saw_return and not returns:
        returns = ["None"]
    return {"calls": calls[:15], "raises": raises[:10], "returns": returns[:10]}


def _parse_doc_sections(doc: str) -> dict:
    params: dict[str, str] = {}
    returns: list[str] = []
    section = None
    last_param = None
    for raw in (doc or "").splitlines():
        line = raw.strip()
        low = line.lower().rstrip(":：")
        if low in ("args", "arguments", "parameters", "参数"):
            section = "params"
            last_param = None
            continue
        if low in ("returns", "return", "yields", "返回", "返回值"):
            section = "returns"
            last_param = None
            continue
        if low in ("raises", "exceptions", "异常", "抛出"):
            section = "raises"
            last_param = None
            continue
        if not line:
            continue
        if section == "params":
            m = re.match(r"^[-*]?\s*([A-Za-z_]\w*)\s*(?:\([^)]*\))?\s*[:：]\s*(.*)$", line)
            if m:
                last_param = m.group(1)
                params[last_param] = m.group(2).strip()
            elif last_param and raw[:1].isspace():
                params[last_param] = (params[last_param] + " " + line).strip()
            elif re.match(r"^[A-Za-z\u4e00-\u9fff ]{2,24}[:：]$", line):
                section = None
        elif section == "returns":
            if re.match(r"^[A-Za-z\u4e00-\u9fff ]{2,24}[:：]$", line):
                section = None
            else:
                returns.append(line)
    return {"params": params, "returns": " ".join(returns).strip()}


def _infer_python_purpose(node, name: str, doc: str, owner: str | None,
                          body: dict, kind: str) -> str:
    if doc:
        return first_sentence(doc)
    if name.startswith("test_"):
        words = humanize_identifier(name[5:])
        calls = body.get("calls") or []
        suffix = ("；调用 " + "、".join(calls[:3])) if calls else ""
        return "测试用例：%s%s" % (words or name, suffix)
    if name == "__init__":
        return "初始化 `%s` 实例" % (owner or "类")
    verb = ""
    rest = name
    for prefix, zh in VERB_MAP:
        if name.startswith(prefix):
            verb = zh
            rest = name[len(prefix):]
            break
    if not verb:
        verb = "内部辅助" if name.startswith("_") else ("方法" if owner else "函数")
    rest_text = humanize_identifier(rest)
    purpose = ("%s %s" % (verb, rest_text)).strip() if rest_text else verb
    calls = body.get("calls") or []
    returns = body.get("returns") or []
    extras = []
    if calls:
        extras.append("主要调用 " + "、".join("`%s`" % c for c in calls[:4]))
    if returns and returns != ["None"]:
        extras.append("返回 " + "/".join(returns[:3]))
    if extras:
        purpose += "（" + "；".join(extras) + "）"
    return purpose


def _collect_imports(tree: ast.Module) -> list[str]:
    mods: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name not in mods:
                    mods.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            name = ("." * node.level) + (node.module or "")
            if name and name not in mods:
                mods.append(name)
    return mods


def _collect_constants(body: list, owner: str | None = None) -> list[dict]:
    out = []
    for st in body:
        if isinstance(st, ast.Assign):
            value = _unparse(st.value, "")
            for target in st.targets:
                if isinstance(target, ast.Name):
                    out.append({
                        "name": target.id, "value": value[:120],
                        "annotation": "", "line": getattr(st, "lineno", 0),
                    })
        elif isinstance(st, ast.AnnAssign) and isinstance(st.target, ast.Name):
            out.append({
                "name": st.target.id,
                "value": _unparse(st.value, "")[:120] if st.value is not None else "",
                "annotation": _unparse(st.annotation, ""),
                "line": getattr(st, "lineno", 0),
            })
    return out


def analyze_python(rel: str) -> dict:
    text = read_text(rel)
    lines = text.splitlines()
    try:
        tree = ast.parse(text, filename=rel)
    except SyntaxError as exc:
        return {
            "kind": "python", "lines": len(lines), "parse_error": str(exc),
            "module_doc": "", "imports": [], "constants": [],
            "classes": [], "functions": [],
        }
    module_doc = clean_doc(ast.get_docstring(tree))
    classes: list[dict] = []
    functions: list[dict] = []
    class_counter = [0]
    fn_counter = [0]

    def record_class(node: ast.ClassDef, qualname: str, parent_class: str | None):
        class_counter[0] += 1
        doc = clean_doc(ast.get_docstring(node))
        bases = [_unparse(b) for b in node.bases]
        keywords = ["%s=%s" % (kw.arg, _unparse(kw.value)) for kw in node.keywords if kw.arg]
        rec = {
            "anchor": "cls-%d" % (class_counter[0] - 1),
            "name": node.name,
            "qualname": qualname,
            "bases": bases,
            "keywords": keywords,
            "decorators": [_unparse(d) for d in node.decorator_list],
            "line": node.lineno,
            "doc": doc,
            "purpose": first_sentence(doc) or ("类 `%s`" % qualname),
            "attributes": _collect_constants(node.body),
            "methods": [],
            "parent_class": parent_class,
        }
        classes.append(rec)
        return rec

    def record_function(node, qualname: str, owner: dict | None, in_function: bool):
        fn_counter[0] += 1
        doc = clean_doc(ast.get_docstring(node))
        body = _analyze_function_body(node)
        sec = _parse_doc_sections(doc)
        params = _arg_records(node.args)
        for param in params:
            param["desc"] = sec["params"].get(param["name"].lstrip("*"), "")
        decorators = [_unparse(d) for d in node.decorator_list]
        is_async = isinstance(node, ast.AsyncFunctionDef)
        if owner is not None:
            if "staticmethod" in decorators:
                base_kind = "静态方法"
            elif "classmethod" in decorators:
                base_kind = "类方法"
            elif "property" in decorators:
                base_kind = "属性"
            else:
                base_kind = "方法"
        elif in_function:
            base_kind = "嵌套函数"
        else:
            base_kind = "函数"
        if is_async:
            base_kind = "异步" + base_kind
        rec = {
            "anchor": "fn-%d" % (fn_counter[0] - 1),
            "name": node.name,
            "qualname": qualname,
            "kind": base_kind,
            "owner": owner["qualname"] if owner else None,
            "owner_class": owner,
            "line": node.lineno,
            "decorators": decorators,
            "signature": _format_signature(node),
            "params": params,
            "return_annotation": _unparse(node.returns, ""),
            "inferred_returns": body["returns"],
            "doc": doc,
            "purpose": _infer_python_purpose(
                node, node.name, doc,
                owner["qualname"] if owner else None, body, base_kind,
            ),
            "calls": body["calls"],
            "raises": body["raises"],
            "doc_returns": sec["returns"],
            "is_async": is_async,
            "in_function": in_function,
        }
        functions.append(rec)
        if owner is not None:
            owner["methods"].append(rec["qualname"])
        return rec

    def visit(node, prefix: str = "", owner: dict | None = None, in_function: bool = False):
        if isinstance(node, ast.ClassDef):
            qual = prefix + node.name
            rec = record_class(node, qual, owner["qualname"] if owner else None)
            for child in node.body:
                visit(child, qual + ".", rec, False)
            return
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            qual = prefix + node.name
            record_function(node, qual, owner, in_function)
            for child in node.body:
                visit(child, qual + ".<locals>.", None, True)
            return
        for child in ast.iter_child_nodes(node):
            visit(child, prefix, owner, in_function)

    for top in tree.body:
        visit(top, "", None, False)

    return {
        "kind": "python",
        "lines": len(lines),
        "parse_error": None,
        "module_doc": module_doc,
        "imports": _collect_imports(tree),
        "constants": _collect_constants(tree.body),
        "classes": classes,
        "functions": functions,
    }


# --------------------------------------------------------------------------
# JavaScript / 前端 / Shell 分析
# --------------------------------------------------------------------------
JS_FUNC_RE = re.compile(r"^(\s*)(?:export\s+)?(async\s+)?function\s+([A-Za-z_$][\w$]*)\s*\(([^)]*)\)")
JS_ARROW_RE = re.compile(
    r"^(\s*)(?:export\s+)?(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(async\s+)?"
    r"(?:\(([^)]*)\)|([A-Za-z_$][\w$]*))\s*=>"
)
JS_CLASS_RE = re.compile(r"^(\s*)(?:export\s+)?class\s+([A-Za-z_$][\w$]*)(?:\s+extends\s+([A-Za-z_$][\w$.]*))?")


def _is_separator_comment(text: str) -> bool:
    body = re.sub(r"^[/#*\s]+", "", str(text or "")).strip()
    return not body or set(body) <= set("-=_*~ ")


def _preceding_comment(lines: list[str], index: int) -> str:
    out: list[str] = []
    j = index - 1
    while j >= 0 and len(out) < 8:
        raw = lines[j].strip()
        if raw.startswith("//"):
            if _is_separator_comment(raw):
                break
            out.append(raw[2:].strip())
            j -= 1
        elif raw.startswith("/*") or raw.startswith("*") or raw.endswith("*/"):
            if _is_separator_comment(raw):
                break
            cleaned = raw.strip("/*").strip()
            if cleaned and cleaned != "/":
                out.append(cleaned)
            j -= 1
            if raw.startswith("/*"):
                break
        elif not raw:
            break
        else:
            break
    return " ".join(reversed([x for x in out if x and not x.startswith("@")])).strip()


def _js_module_doc(lines: list[str]) -> str:
    out: list[str] = []
    in_block = False
    for line in lines[:20]:
        raw = line.strip()
        if raw.startswith("/*"):
            in_block = True
            raw = raw[2:].strip()
        if in_block:
            if raw.endswith("*/"):
                raw = raw[:-2].strip()
                if raw:
                    out.append(raw)
                break
            if raw.startswith("*"):
                raw = raw[1:].strip()
            if raw:
                out.append(raw)
        elif raw.startswith("//"):
            out.append(raw[2:].strip())
        elif out:
            break
    return "\n".join(out).strip()


JS_SPECIAL_PURPOSE = {
    "$": "DOM 单元素查询（querySelector）",
    "$$": "DOM 多元素查询（querySelectorAll）",
    "esc": "HTML 转义，防止把动态文本注入 DOM",
    "pretty": "把对象格式化成可读 JSON 文本",
    "shortId": "缩短 ID，便于界面展示",
    "fmtTime": "把时间值格式化为本地可读时间",
    "fmtRelative": "把时间值格式化为相对时间",
    "api": "封装 fetch API 请求并统一处理错误",
    "toast": "在页面右上角显示短暂提示",
}


def _js_purpose(name: str, comment: str, returns: list[str]) -> str:
    if name in JS_SPECIAL_PURPOSE:
        return JS_SPECIAL_PURPOSE[name]
    if comment:
        return comment.splitlines()[0].strip()
    parts = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?=[A-Z]|$)|[0-9]+", name)
    zh_parts = []
    for part in parts:
        low = part.lower()
        zh_parts.append(JS_VERB_MAP.get(low, part))
    purpose = " ".join(zh_parts).strip() or name
    if returns:
        purpose += "（返回 `%s`）" % returns[0][:48]
    return purpose


def analyze_js(rel: str) -> dict:
    text = read_text(rel)
    lines = text.splitlines()
    functions: list[dict] = []
    classes: list[dict] = []
    idx = 0
    for lineno, line in enumerate(lines, start=1):
        cm = JS_CLASS_RE.match(line)
        if cm:
            idx += 1
            classes.append({
                "anchor": "cls-%d" % (idx - 1),
                "name": cm.group(2),
                "qualname": cm.group(2),
                "bases": [cm.group(3)] if cm.group(3) else [],
                "keywords": [], "decorators": [],
                "line": lineno,
                "doc": _preceding_comment(lines, lineno - 1),
                "purpose": _preceding_comment(lines, lineno - 1) or ("JavaScript 类 `%s`" % cm.group(2)),
                "attributes": [], "methods": [], "parent_class": None,
            })
        fm = JS_FUNC_RE.match(line)
        am = None if fm else JS_ARROW_RE.match(line)
        if not fm and not am:
            continue
        if fm:
            indent = len(fm.group(1))
            is_async = bool(fm.group(2))
            name = fm.group(3)
            params_text = fm.group(4)
            kind = "异步函数" if is_async else "函数"
        else:
            indent = len(am.group(1))
            name = am.group(2)
            is_async = bool(am.group(3))
            params_text = am.group(4) if am.group(4) is not None else am.group(5) or ""
            kind = "异步箭头函数" if is_async else "箭头函数"
        returns: list[str] = []
        calls: list[str] = []
        for j in range(lineno, min(len(lines), lineno + 120)):
            raw = lines[j]
            stripped = raw.strip()
            if not stripped:
                continue
            cur_indent = len(raw) - len(raw.lstrip())
            if cur_indent < indent:
                break
            if cur_indent == indent and stripped.startswith("}"):
                break
            mret = re.search(r"\breturn\b\s*(.*)", stripped)
            if mret:
                val = mret.group(1).strip().rstrip(";")
                val = val.split(";", 1)[0].strip()
                if "} catch" in val:
                    val = val.split("} catch", 1)[0].strip()
                if val and len(val) <= 100 and val not in returns:
                    returns.append(val)
            for callee in re.findall(r"\b([A-Za-z_$][\w$]*)\s*\(", stripped):
                if callee not in {"if", "for", "while", "switch", "catch", "function", "return", "typeof", "new"}:
                    if callee not in calls:
                        calls.append(callee)
        params = []
        for p in [x.strip() for x in params_text.split(",") if x.strip()]:
            pname = p.split("=", 1)[0].strip()
            default = p.split("=", 1)[1].strip() if "=" in p else ""
            params.append({
                "name": pname, "annotation": "动态（JS）", "default": default,
                "kind": "参数", "required": not bool(default), "desc": "",
            })
        comment = _preceding_comment(lines, lineno - 1)
        functions.append({
            "anchor": "fn-%d" % len(functions),
            "name": name,
            "qualname": name,
            "kind": kind,
            "owner": None,
            "owner_class": None,
            "line": lineno,
            "decorators": [],
            "signature": "%s%s(%s)" % ("async " if is_async else "", name, params_text),
            "params": params,
            "return_annotation": "动态（JavaScript 无静态类型）",
            "inferred_returns": returns[:5] or ["动态/未显式 return"],
            "doc": comment,
            "purpose": _js_purpose(name, comment, returns),
            "calls": calls[:15],
            "raises": [],
            "doc_returns": "",
            "is_async": is_async,
            "in_function": indent > 2,
        })
    return {
        "kind": "javascript", "lines": len(lines), "parse_error": None,
        "module_doc": _js_module_doc(lines),
        "imports": [], "constants": [], "classes": classes, "functions": functions,
    }


SHELL_FUNC_RE = re.compile(r"^\s*(?:function\s+)?([A-Za-z_]\w*)\s*\(\)\s*\{")


def analyze_shell(rel: str) -> dict:
    text = read_text(rel)
    lines = text.splitlines()
    functions = []
    for lineno, line in enumerate(lines, start=1):
        m = SHELL_FUNC_RE.match(line)
        if not m:
            continue
        comment = _preceding_comment(lines, lineno - 1)
        name = m.group(1)
        functions.append({
            "anchor": "fn-%d" % len(functions),
            "name": name, "qualname": name, "kind": "Shell 函数",
            "owner": None, "owner_class": None, "line": lineno,
            "decorators": [], "signature": "%s()" % name,
            "params": [], "return_annotation": "Shell 退出码（0 成功）",
            "inferred_returns": ["exit code"],
            "doc": comment,
            "purpose": comment or ("Shell 函数 `%s`" % name),
            "calls": [], "raises": [], "doc_returns": "",
            "is_async": False, "in_function": False,
        })
    return {
        "kind": "shell", "lines": len(lines), "parse_error": None,
        "module_doc": "", "imports": [], "constants": [],
        "classes": [], "functions": functions,
    }


def analyze_code_file(rel: str) -> dict:
    if is_python_file(rel):
        return analyze_python(rel)
    if rel.endswith((".js", ".mjs")):
        return analyze_js(rel)
    if rel.endswith(".sh"):
        return analyze_shell(rel)
    text = read_text(rel)
    lines = text.splitlines()
    info = {
        "kind": rel.rsplit(".", 1)[-1] if "." in rel else "text",
        "lines": len(lines), "parse_error": None,
        "module_doc": "", "imports": [], "constants": [],
        "classes": [], "functions": [],
    }
    if rel.endswith(".html"):
        title = re.search(r"<title>(.*?)</title>", text, re.S | re.I)
        ids = re.findall(r'\bid="([^"]+)"', text)
        scripts = re.findall(r'<script[^>]*src="([^"]+)"', text, re.I)
        info["module_doc"] = "HTML 页面：标题 %s；元素 id %d 个；外链脚本 %d 个。" % (
            (title.group(1).strip() if title else "无"), len(set(ids)), len(scripts),
        )
        info["html"] = {"title": title.group(1).strip() if title else "",
                        "ids": sorted(set(ids)), "scripts": scripts}
    elif rel.endswith(".css"):
        info["module_doc"] = "CSS 样式表：规则块约 %d 个，CSS 变量约 %d 个。" % (
            text.count("{"), len(set(re.findall(r"--[A-Za-z0-9_-]+", text))),
        )
    return info


# --------------------------------------------------------------------------
# 非代码文件概览
# --------------------------------------------------------------------------
def summarize_noncode(rel: str) -> tuple[str, str]:
    """返回 (文件类型, 一句话摘要)。"""
    path = ROOT / rel
    suffix = path.suffix.lower()
    try:
        size = path.stat().st_size
    except OSError:
        size = 0
    if size == 0:
        return suffix.lstrip(".") or "empty", "空文件"
    if suffix == ".md":
        text = read_text(rel)
        lines = text.splitlines()
        title = ""
        for line in lines:
            if line.startswith("#"):
                title = line.lstrip("#").strip()
                break
        para = ""
        for line in lines:
            s = line.strip()
            if not s:
                continue
            if s.startswith(("#", "|", "-", "*", "```", ">", "<", "![", "[![", "---")):
                continue
            if set(s) <= set("=-_* "):
                continue
            para = re.sub(r"[`*_\[\]]", "", s)
            break
        return "markdown", (title + ("：" if title and para else "") + para)[:160] or "Markdown 文档"
    if suffix == ".json":
        try:
            obj = json.loads(read_text(rel))
            if isinstance(obj, dict):
                keys = list(obj.keys())[:8]
                extra = "，workflow_hash=%s" % obj.get("workflow_hash") if obj.get("workflow_hash") else ""
                return "json", "JSON 对象，顶层键：%s%s" % ("、".join(keys), extra)
            if isinstance(obj, list):
                return "json", "JSON 数组，%d 项" % len(obj)
            return "json", "JSON 标量（%s）" % type(obj).__name__
        except Exception as exc:
            return "json", "JSON 解析失败：%s" % str(exc)[:100]
    if suffix == ".toml":
        try:
            obj = tomllib.loads(read_text(rel))
            return "toml", "TOML 配置，顶层键：%s" % "、".join(list(obj.keys())[:10])
        except Exception as exc:
            return "toml", "TOML 解析失败：%s" % str(exc)[:100]
    if suffix in (".yml", ".yaml"):
        text = read_text(rel)
        first = next((l.strip() for l in text.splitlines() if l.strip()), "")
        return "yaml", "YAML 配置：%s" % first[:120]
    if suffix in (".db", ".sqlite", ".sqlite3"):
        return "sqlite", "SQLite 测试/运行数据夹具（%d 字节）" % size
    if suffix in (".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".zip"):
        return "binary", "二进制文件（%d 字节）" % size
    if suffix in (".log", ".jsonl", ".txt", ".out", ".err", ".yml"):
        text = read_text(rel)
        first = next((l.strip() for l in text.splitlines() if l.strip()), "")
        return suffix.lstrip(".") or "text", first[:120] or "文本数据夹具"
    text = read_text(rel)
    first = next((l.strip() for l in text.splitlines() if l.strip()), "")
    return suffix.lstrip(".") or "text", first[:120] or "文本文件"


# --------------------------------------------------------------------------
# 继承关系增强
# --------------------------------------------------------------------------
def _base_simple_name(base: str) -> str:
    text = str(base or "").split("[", 1)[0].strip()
    return text.split(".")[-1]


def build_class_registry(analyses: dict[str, dict]) -> dict[str, list[dict]]:
    registry: dict[str, list[dict]] = {}
    for rel, analysis in analyses.items():
        for cls in analysis.get("classes") or []:
            cls["file"] = rel
            registry.setdefault(cls["name"], []).append(cls)
    return registry


def resolve_base(cls: dict, registry: dict[str, list[dict]]) -> dict | None:
    bases = cls.get("bases") or []
    if not bases:
        return None
    simple = _base_simple_name(bases[0])
    candidates = registry.get(simple) or []
    if not candidates:
        return None
    for candidate in candidates:
        if candidate.get("file") == cls.get("file"):
            return candidate
    return candidates[0] if len(candidates) == 1 else None


def find_overrides(cls: dict, method_name: str, registry: dict[str, list[dict]]) -> list[dict]:
    found = []
    seen = set()
    stack = [cls]
    while stack:
        cur = stack.pop()
        for base in cur.get("bases") or []:
            simple = _base_simple_name(base)
            for candidate in registry.get(simple) or []:
                key = (candidate.get("file"), candidate.get("qualname"))
                if key in seen:
                    continue
                seen.add(key)
                for method in candidate.get("methods") or []:
                    if method.split(".")[-1] == method_name:
                        found.append(candidate)
                stack.append(candidate)
    return found


# --------------------------------------------------------------------------
# Markdown 渲染
# --------------------------------------------------------------------------
def render_doc_block(doc: str) -> str:
    if not doc:
        return ""
    safe = doc.replace("```", "'''")
    return "<details><summary>docstring / 说明原文</summary>\n\n```text\n%s\n```\n</details>\n" % safe


def render_class_section(cls: dict, rel: str, page_rel: str, registry, analyses) -> str:
    out = []
    source_link = code_link_from_page(rel, page_rel) + "#L%d" % cls["line"]
    out.append('<a id="%s"></a>' % cls["anchor"])
    out.append("### `%s`" % cls["qualname"])
    out.append("")
    bases = cls.get("bases") or []
    resolved = []
    for base in bases:
        simple = _base_simple_name(base)
        candidates = registry.get(simple) or []
        target = candidates[0] if candidates else None
        if target:
            target_rel = "files/%s.md" % target["file"]
            link = wiki_link_from_page(target_rel, page_rel) + "#" + target["anchor"]
            resolved.append("`%s`（[%s](%s)）" % (base, target["qualname"], link))
        else:
            resolved.append("`%s`" % base)
    out.append("- **定义位置**：`%s:%d`（[查看源码](%s)）" % (rel, cls["line"], source_link))
    out.append("- **继承自**：%s" % ("、".join(resolved) if resolved else "无（根类/普通类）"))
    if cls.get("keywords"):
        out.append("- **类关键字**：%s" % "、".join("`%s`" % k for k in cls["keywords"]))
    if cls.get("decorators"):
        out.append("- **装饰器**：%s" % "、".join("`@%s`" % d for d in cls["decorators"]))
    out.append("- **所属文件**：[`%s`](%s)" % (rel, wiki_link_from_page("files/%s.md" % rel, page_rel)))
    out.append("- **作用**：%s" % cls.get("purpose") or "—")
    if cls.get("attributes"):
        attrs = []
        for attr in cls["attributes"][:20]:
            val = attr.get("annotation") or attr.get("value") or ""
            attrs.append("`%s`%s" % (attr["name"], (" = `%s`" % val[:60]) if val else ""))
        out.append("- **类属性/常量**：%s" % "、".join(attrs))
    if cls.get("methods"):
        out.append("- **方法**（%d）：%s" % (len(cls["methods"]), "、".join("`%s`" % m.split(".")[-1] for m in cls["methods"][:40])))
    else:
        out.append("- **方法**：无")
    out.append("")
    if cls.get("doc"):
        out.append(render_doc_block(cls["doc"]))
    return "\n".join(out)


def render_function_section(fn: dict, rel: str, page_rel: str, registry, analyses) -> str:
    out = []
    source_link = code_link_from_page(rel, page_rel) + "#L%d" % fn["line"]
    out.append('<a id="%s"></a>' % fn["anchor"])
    out.append("### `%s`" % fn["qualname"])
    out.append("")
    out.append("- **定义**：`%s`" % fn["signature"].replace("`", "'"))
    out.append("- **定义位置**：`%s:%d`（[查看源码](%s)）" % (rel, fn["line"], source_link))
    kind = fn.get("kind") or "函数"
    owner = fn.get("owner")
    if owner:
        owner_cls = None
        for cls in (analyses.get(rel) or {}).get("classes") or []:
            if cls["qualname"] == owner:
                owner_cls = cls
                break
        bases = owner_cls.get("bases") if owner_cls else []
        owner_link = ""
        if owner_cls:
            owner_link = "（[%s](%s#%s)）" % (
                owner_cls["qualname"],
                wiki_link_from_page("files/%s.md" % rel, page_rel),
                owner_cls["anchor"],
            )
        out.append("- **种类与所属**：%s，属于类 `%s`%s；类基类：%s" % (
            kind, owner, owner_link, "、".join("`%s`" % b for b in bases) or "无",
        ))
        overrides = find_overrides(owner_cls, fn["name"], registry) if owner_cls else []
        if overrides:
            out.append("- **继承/覆盖**：覆盖自 %s" % "、".join(
                "`%s.%s`" % (c["name"], fn["name"]) for c in overrides[:6]))
        else:
            out.append("- **继承/覆盖**：非覆盖方法（或基类未在项目内定义）")
    else:
        out.append("- **种类与所属**：%s（顶层/嵌套函数；不涉及类继承）" % kind)
    if fn.get("decorators"):
        out.append("- **装饰器**：%s" % "、".join("`@%s`" % d for d in fn["decorators"]))
    if fn.get("is_async"):
        out.append("- **异步**：是（`async def`）")
    out.append("- **参数**：")
    params = fn.get("params") or []
    if not params:
        out.append("  - 无")
    else:
        out.append("")
        out.append("  | 参数 | 类型注解 | 默认值 | 参数种类 | 必填 | 说明 |")
        out.append("  |---|---|---|---|---|---|")
        for p in params:
            out.append("  | `%s` | %s | %s | %s | %s | %s |" % (
                md_escape(p["name"]),
                ("`%s`" % md_escape(p["annotation"])) if p.get("annotation") else "—",
                ("`%s`" % md_escape(p["default"])) if p.get("default") else "—",
                md_escape(p.get("kind") or "—"),
                "是" if p.get("required") else "否",
                td(p.get("desc") or "—"),
            ))
        out.append("")
    ann = fn.get("return_annotation") or ""
    inferred = fn.get("inferred_returns") or []
    if fn.get("kind") == "javascript" or (fn.get("signature") or "").startswith("async ") and "def " not in (fn.get("signature") or "") and "function" not in (fn.get("signature") or ""):
        pass
    ret_parts = []
    if ann:
        ret_parts.append("标注 `%s`" % ann)
    else:
        ret_parts.append("未标注")
    if inferred:
        ret_parts.append("静态推断 `%s`" % " | ".join(inferred[:5]))
    if fn.get("doc_returns"):
        ret_parts.append("docstring 说明：%s" % fn["doc_returns"][:200])
    out.append("- **输出类型**：%s" % "；".join(ret_parts))
    out.append("- **作用**：%s" % (fn.get("purpose") or "—"))
    if fn.get("calls"):
        out.append("- **主要调用**：%s" % "、".join("`%s`" % c for c in fn["calls"][:12]))
    if fn.get("raises"):
        out.append("- **可能抛出**：%s" % "、".join("`%s`" % r for r in fn["raises"][:8]))
    out.append("")
    if fn.get("doc"):
        out.append(render_doc_block(fn["doc"]))
    return "\n".join(out)


def render_code_file_page(rel: str, analysis: dict, page_rel: str, registry, analyses) -> str:
    source_link = code_link_from_page(rel, page_rel)
    home_link = wiki_link_from_page("README.md", page_rel)
    index_link = wiki_link_from_page("files-index.md", page_rel)
    classes = analysis.get("classes") or []
    functions = analysis.get("functions") or []
    out = []
    out.append("# `%s`" % rel)
    out.append("")
    out.append("[← Wiki 首页](%s) · [文件索引](%s) · [源码](%s) · 行数 %d · 类 %d · 函数/方法 %d" % (
        home_link, index_link, source_link, analysis.get("lines", 0), len(classes), len(functions)))
    out.append("")
    out.append("> 本页由 `tools/wiki_gen.py` 自动生成；修改源码后运行 `python3 tools/wiki_gen.py` 重新生成。")
    out.append("")
    out.append("## 文件概述")
    out.append("")
    out.append("- **路径**：`%s`" % rel)
    out.append("- **语言/类型**：%s" % analysis.get("kind"))
    out.append("- **行数**：%d" % analysis.get("lines", 0))
    if analysis.get("parse_error"):
        out.append("- **解析告警**：`%s`" % analysis["parse_error"])
    doc = analysis.get("module_doc") or ""
    out.append("- **模块用途**：%s" % (first_sentence(doc) or "（模块未写 docstring，详见下方符号定义）"))
    out.append("")
    if doc:
        out.append("### 模块 docstring")
        out.append("")
        out.append(render_doc_block(doc))
    if analysis.get("imports"):
        out.append("## 依赖导入")
        out.append("")
        out.append("、".join("`%s`" % m for m in analysis["imports"][:80]))
        out.append("")
    constants = analysis.get("constants") or []
    if constants:
        out.append("## 模块常量 / 全局变量")
        out.append("")
        out.append("| 名称 | 注解 | 值预览 | 行 |")
        out.append("|---|---|---|---|")
        for c in constants:
            out.append("| `%s` | %s | `%s` | %d |" % (
                md_escape(c["name"]),
                ("`%s`" % md_escape(c["annotation"])) if c.get("annotation") else "—",
                td(c.get("value") or "—", 90),
                c.get("line", 0),
            ))
        out.append("")
    if classes:
        out.append("## 类与继承")
        out.append("")
        for cls in classes:
            out.append(render_class_section(cls, rel, page_rel, registry, analyses))
            out.append("")
    else:
        out.append("## 类与继承")
        out.append("")
        out.append("本文件未定义类。")
        out.append("")
    if functions:
        out.append("## 函数与方法")
        out.append("")
        for fn in functions:
            out.append(render_function_section(fn, rel, page_rel, registry, analyses))
            out.append("")
    else:
        out.append("## 函数与方法")
        out.append("")
        out.append("本文件不包含函数定义。")
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_noncode_page(items: list[tuple[str, str, str, int]]) -> str:
    """items: (rel, kind, summary, size)."""
    out = ["# 非代码文件目录", "",
           "> 本页收录仓库中不包含函数定义的文档、配置、JSON/TOML/YAML、日志与数据夹具。",
           "> 代码文件的逐函数详细页见 [文件索引](files-index.md)。", ""]
    groups: OrderedDict[str, list] = OrderedDict()
    for item in items:
        rel = item[0]
        top = rel.split("/")[0] if "/" in rel else "(根目录)"
        if rel.startswith("examples/flow-packages/"):
            top = "examples/flow-packages"
        elif rel.startswith("tests/probes/logs/"):
            top = "tests/probes/logs（测试夹具/日志）"
        elif rel.startswith("tasks/"):
            top = "tasks（阶段任务书）"
        elif rel.startswith("docs/"):
            top = "docs（项目文档）"
        elif rel.startswith("deploy/"):
            top = "deploy（部署脚本）"
        groups.setdefault(top, []).append(item)
    out.append("## 分组导航")
    out.append("")
    for group in groups:
        out.append("- [%s](#%s)" % (group, anchor_slug(group)))
    out.append("")
    for group, group_items in groups.items():
        out.append('<a id="%s"></a>' % anchor_slug(group))
        out.append("## %s" % group)
        out.append("")
        out.append("| 文件 | 类型 | 大小 | 说明 |")
        out.append("|---|---|---|---|")
        for rel, kind, summary, size in group_items:
            anchor = anchor_slug("file:" + rel)
            out.append('| <a id="%s"></a>`%s` | %s | %d B | %s |' % (
                anchor, md_escape(rel), md_escape(kind), size, td(summary, 180)))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_files_index(all_files: list[str], analyses: dict[str, dict], noncode_items: list[tuple[str, str, str, int]]) -> str:
    code_by_rel = analyses
    noncode_map = {rel: (kind, summary, size) for rel, kind, summary, size in noncode_items}
    out = ["# 全仓库文件索引", "",
           "每个代码文件都有独立的逐函数详细页；非代码文件收录在 [非代码文件目录](non-code-files.md)。", "",
           "返回 [Wiki 首页](README.md) · [架构说明](architecture.md) · [类与继承](classes.md) · [函数索引](function-index.md)", ""]

    groups: OrderedDict[str, list[str]] = OrderedDict()
    for rel in all_files:
        if rel.startswith("platform/"):
            parts = rel.split("/")
            group = "/".join(parts[:2]) if len(parts) > 2 else "platform"
        elif rel.startswith("tests/"):
            if rel.startswith("tests/probes/logs/"):
                group = "tests/probes/logs"
            elif rel.startswith("tests/probes/"):
                group = "tests/probes"
            else:
                group = "tests"
        elif rel.startswith("examples/"):
            group = "examples/flow-packages" if rel.startswith("examples/flow-packages/") else "examples"
        elif rel.startswith("tasks/"):
            group = "tasks"
        elif rel.startswith("docs/"):
            group = "docs"
        elif rel.startswith("deploy/"):
            group = "deploy"
        else:
            group = "(根目录)"
        groups.setdefault(group, []).append(rel)

    out.append("## 目录分组")
    out.append("")
    for group in groups:
        out.append("- [%s](#%s)（%d 个文件）" % (group, anchor_slug(group), len(groups[group])))
    out.append("")
    for group, rels in groups.items():
        out.append('<a id="%s"></a>' % anchor_slug(group))
        out.append("## %s" % group)
        out.append("")
        out.append("| 文件 | 类型 | 行数 | 函数 | 类 | 用途/摘要 |")
        out.append("|---|---|---|---|---|---|")
        for rel in rels:
            if rel in code_by_rel:
                analysis = code_by_rel[rel]
                link = "files/%s.md" % rel
                summary = first_sentence(analysis.get("module_doc") or "")
                if not summary:
                    summary = "代码文件（%s）" % analysis.get("kind")
                out.append("| [`%s`](%s) | %s | %d | %d | %d | %s |" % (
                    md_escape(rel), link, md_escape(analysis.get("kind")),
                    analysis.get("lines", 0), len(analysis.get("functions") or []),
                    len(analysis.get("classes") or []), td(summary, 130)))
            elif rel in noncode_map:
                kind, summary, size = noncode_map[rel]
                link = "non-code-files.md#" + anchor_slug("file:" + rel)
                out.append("| [`%s`](%s) | %s | — | 0 | 0 | %s |" % (
                    md_escape(rel), link, md_escape(kind), td(summary, 130)))
            else:
                out.append("| `%s` | — | — | 0 | 0 | — |" % md_escape(rel))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_classes_page(analyses: dict[str, dict], registry: dict[str, list[dict]]) -> str:
    out = ["# 类与继承关系", "",
           "本页汇总项目内所有 Python/JavaScript 类。详细方法签名见各自文件页。", "",
           "返回 [Wiki 首页](README.md) · [文件索引](files-index.md)", ""]
    # 继承反转表
    children: dict[str, list[str]] = {}
    for rel, analysis in analyses.items():
        for cls in analysis.get("classes") or []:
            for base in cls.get("bases") or []:
                simple = _base_simple_name(base)
                if simple in registry:
                    children.setdefault(simple, []).append("%s.%s" % (rel, cls["qualname"]))
    out.append("## 项目内继承关系")
    out.append("")
    if children:
        for base in sorted(children):
            out.append("- `%s` ← %s" % (base, "、".join("`%s`" % x for x in sorted(set(children[base])))))
    else:
        out.append("（未解析到项目内继承关系）")
    out.append("")
    out.append("## 全部类")
    out.append("")
    groups: OrderedDict[str, list[tuple[str, dict]]] = OrderedDict()
    for rel, analysis in sorted(analyses.items()):
        for cls in analysis.get("classes") or []:
            area = rel.split("/")[0] if "/" in rel else "(根目录)"
            if rel.startswith("platform/"):
                area = "/".join(rel.split("/")[:2])
            groups.setdefault(area, []).append((rel, cls))
    for area, items in groups.items():
        out.append("### %s" % area)
        out.append("")
        out.append("| 类 | 继承自 | 方法数 | 作用 | 详情 |")
        out.append("|---|---|---|---|---|")
        for rel, cls in items:
            bases = cls.get("bases") or []
            resolved_bases = []
            for b in bases:
                candidates = registry.get(_base_simple_name(b)) or []
                if candidates:
                    target = candidates[0]
                    resolved_bases.append("[`%s`](files/%s.md#%s)" % (b, target["file"], target["anchor"]))
                else:
                    resolved_bases.append("`%s`" % b)
            link = "files/%s.md#%s" % (rel, cls["anchor"])
            out.append("| `%s` | %s | %d | %s | [`%s`](%s) |" % (
                md_escape(cls["qualname"]),
                "、".join(resolved_bases) or "—",
                len(cls.get("methods") or []),
                td(cls.get("purpose") or "—", 100),
                md_escape(rel), link,
            ))
        out.append("")
    return "\n".join(out).rstrip() + "\n"


def function_index_group(rel: str) -> str:
    """把函数索引按包/测试阶段拆成适中大小的页面。"""
    if rel.startswith("platform/"):
        parts = rel.split("/")
        if len(parts) >= 3:
            return "platform-" + parts[1]
        return "platform-root"
    if rel.startswith("tests/"):
        name = posixpath.basename(rel)
        if rel.startswith("tests/probes/"):
            return "tests-probes"
        for stage in ("m3", "m4", "m5", "m6", "m7", "m8", "m9"):
            if name.startswith("test_" + stage) or name.startswith(stage + "_"):
                return "tests-" + stage
        if name.startswith("test_workbench"):
            return "tests-workbench"
        return "tests-other"
    return "scripts-web"


FUNCTION_INDEX_TITLES = {
    "platform-core": "platform/core 核心事件与基础库",
    "platform-runner": "platform/runner 执行引擎",
    "platform-control": "platform/control 命令与审批",
    "platform-workbench": "platform/workbench 工作台",
    "platform-web": "platform/web 前端 SPA 与页面",
    "platform-host": "platform/host 协议宿主与 dialect",
    "platform-providers": "platform/providers Provider 与四道闸",
    "platform-share": "platform/share 导入导出与试跑",
    "platform-assistant": "platform/assistant 助手",
    "platform-sync": "platform/sync Outbox 与传输",
    "platform-mcp": "platform/mcp MCP 服务",
    "platform-root": "platform 根工具（flowpkg/gitops/cli/maintenance）",
    "tests-m3": "tests M3 流与状态机",
    "tests-m4": "tests M4 只读、mustFix、失败矩阵",
    "tests-m5": "tests M5 命令与审批",
    "tests-m6": "tests M6 助手与指导",
    "tests-m7": "tests M7 Provider 与模型",
    "tests-m8": "tests M8 分享/导入/试跑",
    "tests-m9": "tests M9 dialect 与能力矩阵",
    "tests-workbench": "tests Workbench 端到端",
    "tests-probes": "tests/probes 独立探针与夹具脚本",
    "tests-other": "tests 其他测试与自检脚本",
    "scripts-web": "根入口脚本 / 示例 / 前端",
}


def render_function_index(group: str, pairs: list[tuple[str, list[dict]]]) -> str:
    title = FUNCTION_INDEX_TITLES.get(group, group)
    out = ["# 函数与方法索引：%s" % title, "",
           "返回 [函数总索引](../function-index.md) · [文件索引](../files-index.md)", "",
           "| 文件 | 符号 | 签名 | 种类/所属 | 输出类型 | 作用 | 详情 |",
           "|---|---|---|---|---|---|---|"]
    for rel, funcs in pairs:
        for fn in funcs:
            owner = fn.get("owner") or "—"
            kind = fn.get("kind") or "函数"
            ret = fn.get("return_annotation") or ("推断: " + "/".join((fn.get("inferred_returns") or ["—"])[:2]))
            link = "../files/%s.md#%s" % (rel, fn["anchor"])
            out.append("| [`%s`](../files/%s.md) | `%s` | `%s` | %s / %s | %s | %s | [打开](%s) |" % (
                td(rel, 50), rel, md_escape(fn["qualname"]), md_escape(fn["signature"]),
                md_escape(kind), td(owner, 40), td(ret, 60), td(fn.get("purpose") or "—", 90), link,
            ))
    out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_function_index_home(analyses: dict[str, dict], groups: dict[str, int]) -> str:
    out = ["# 函数与方法总索引", "",
           "全项目函数/方法按包/测试阶段拆分，避免单页过长：", ""]
    for group in sorted(groups):
        title = FUNCTION_INDEX_TITLES.get(group, group)
        out.append("- [%s](function-index/%s.md)（%d 个函数/方法）" % (title, group, groups[group]))
    out.append("")
    out.append("返回 [Wiki 首页](README.md) · [文件索引](files-index.md) · [类与继承](classes.md)")
    out.append("")
    return "\n".join(out)


def render_wiki_home(all_files: list[str], analyses: dict[str, dict], noncode_count: int,
                     class_count: int, function_count: int, documented: int) -> str:
    py_files = [r for r in analyses if analyses[r].get("kind") == "python"]
    js_files = [r for r in analyses if analyses[r].get("kind") == "javascript"]
    web_assets = [r for r in analyses if analyses[r].get("kind") in ("html", "css")]
    shell_files = [r for r in analyses if analyses[r].get("kind") == "shell"]
    out = ["# Model Cafe 代码 Wiki", "",
           "> 本 Wiki 由 `tools/wiki_gen.py` 基于仓库源码自动生成，覆盖每个代码文件中的类、继承关系、函数、方法、嵌套函数、参数、返回类型与作用说明。", "",
           "生成时间：%s" % datetime.now().astimezone().isoformat(timespec="seconds"), "",
           "## 统计", "",
           "| 指标 | 数量 |", "|---|---|",
           "| 仓库纳入统计文件 | %d |" % len(all_files),
           "| 代码文件（Python/JS/Shell/HTML/CSS/mc） | %d |" % len(analyses),
           "| Python 文件 | %d |" % len(py_files),
           "| JavaScript 文件 | %d |" % len(js_files),
           "| HTML/CSS 文件 | %d |" % len(web_assets),
           "| Shell 脚本 | %d |" % len(shell_files),
           "| 非代码文件（文档/配置/夹具/日志） | %d |" % noncode_count,
           "| 类（含嵌套类） | %d |" % class_count,
           "| 函数/方法（含嵌套函数） | %d |" % function_count,
           "| 带 docstring 的函数/方法 | %d |" % documented,
           "", "## 快速导航", "",
           "- [架构与核心执行链](architecture.md)",
           "- [全仓库文件索引](files-index.md)",
           "- [函数与方法总索引](function-index.md)",
           "- [类与继承关系](classes.md)",
           "- [非代码文件目录](non-code-files.md)",
           "- [维护/重新生成](#重新生成)",
           "", "## 阅读指南", "",
           "每个代码文件页包含：", "",
           "1. **文件概述**：路径、语言、行数、模块 docstring；",
           "2. **依赖导入**与**模块常量**；",
           "3. **类与继承**：定义位置、直接基类、解析到的项目内基类、装饰器、类属性、方法列表；",
           "4. **函数与方法**：",
           "   - 定义签名（`def`/`async def`、参数注解、默认值、返回注解）；",
           "   - 种类与所属类（含基类，以及是否覆盖基类方法）；",
           "   - 参数表（名称/类型/默认值/位置或关键字种类/是否必填/说明）；",
           "   - 输出类型（源码标注 + AST 静态推断 + docstring 返回值说明）；",
           "   - 作用（优先 docstring 首行，否则按命名与调用/返回自动概述）；",
           "   - 主要调用、可能抛出的异常、docstring 原文。", "",
           "> 说明：Python 的函数/类由 AST 精确提取；JavaScript 使用静态正则提取函数声明与箭头函数，"
           "返回类型标注为“动态（JS）”，并给出代码中的 return 片段；非代码文件没有函数，统一收录在 "
           "[非代码文件目录](non-code-files.md)。", "",
           "## 按包导航", ""]
    package_files: OrderedDict[str, list[str]] = OrderedDict()
    for rel in analyses:
        if rel.startswith("platform/"):
            parts = rel.split("/")
            package = "/".join(parts[:2]) if len(parts) > 2 else "platform"
        elif rel.startswith("tests/"):
            package = "tests" if not rel.startswith("tests/probes/") else "tests/probes"
        elif rel.startswith("examples/"):
            package = "examples"
        else:
            package = "(根目录脚本与入口)"
        package_files.setdefault(package, []).append(rel)
    for package, rels in package_files.items():
        out.append("### %s" % package)
        out.append("")
        for rel in rels:
            analysis = analyses[rel]
            link = "files/%s.md" % rel
            summary = first_sentence(analysis.get("module_doc") or "") or "代码文件"
            out.append("- [`%s`](%s) — %s" % (rel, link, summary[:120]))
        out.append("")
    out.append("## 重新生成")
    out.append("")
    out.append("```bash")
    out.append("python3 tools/wiki_gen.py")
    out.append("# 或")
    out.append("make wiki")
    out.append("```")
    out.append("")
    return "\n".join(out).rstrip() + "\n"


def render_architecture(analyses: dict[str, dict]) -> str:
    def link(rel: str, label: str | None = None) -> str:
        if rel in analyses:
            return "[`%s`](files/%s.md)" % (label or rel, rel)
        return "`%s`" % (label or rel)

    return """# Model Cafe 架构与核心执行链

返回 [Wiki 首页](README.md) · [文件索引](files-index.md) · [类与继承](classes.md)

## 1. 总体分层

Model Cafe 是一个**本地优先、零第三方依赖**的多 Agent 工作流协作平台。核心边界是：

```mermaid
flowchart TD
    UI["Workbench SPA (platform/web/workbench)"] --> WB["Workbench HTTP Server (workbench/server.py)"]
    WB --> APP["WorkbenchApp (workbench/app.py)"]
    APP --> CONTROL["ControlPlane (control/service.py)"]
    CONTROL --> CMD["CommandStore (control/commands.py)"]
    CONTROL --> APR["ApprovalStore (control/approvals.py)"]
    CONTROL --> REV["RevisionReader (control/revision.py)"]
    CONTROL --> EXEC["Executors (control/executors.py)"]
    EXEC --> RUNNER["runner/runner.py"]
    APP --> RUNNER
    RUNNER --> FLOW["flow.py + flowpkg.py 十项校验"]
    RUNNER --> STATE["StateStore (runner/state.py)"]
    RUNNER --> ART["ArtifactStore (runner/artifacts.py)"]
    RUNNER --> SNAP["snapshot.py 只读快照"]
    RUNNER --> PRE["preflight.py 能力体检"]
    RUNNER --> HOST["host/* ACP/DSH/ZCode 会话"]
    RUNNER --> EVENTS["EventStore (core/events.py)"]
    STATE --> EVENTS
    CONTROL --> EVENTS
    OUTBOX["sync/outbox.py"] --> EVENTS
    OUTBOX --> TRANSPORT["sync/transport.py"]
    APP --> SHARE["share/export/import_report/trial"]
    APP --> PROV["providers/*"]
    APP --> ASSIST["assistant/*"]
    APP --> MCP["mcp/submit_server.py + assistant_server.py"]
    APP --> MAINT["maintenance.py"]
```

## 2. 目录与职责

| 目录/模块 | 职责 | 代表文件 |
|---|---|---|
| 根入口 | 启动脚本、兼容旧版 61900 服务、`mc` 协作 CLI、工作流校验/资产管理 | %s、%s、%s、%s |
| `platform/core` | 事实源事件库、错误分类、ID、JSON Schema、本机密钥读取 | %s、%s、%s、%s、%s |
| `platform/runner` | 工作流解析、拓扑排序、阶段执行、状态机、快照、只读裁决、产物不可变存储、mustFix、失败矩阵、预检 | %s、%s、%s、%s |
| `platform/control` | Command API、L1/L2 审批、revision 指纹、执行器与 HTTP 薄壳 | %s、%s、%s、%s、%s |
| `platform/host` | 子进程 JSON-RPC、ACP 会话、DSH/ZCode 私有协议与各 harness dialect | %s、%s、%s、%s |
| `platform/workbench` | Workbench 业务层、本地 HTTP/SSE 服务、内置演示 harness | %s、%s、%s |
| `platform/share` | 分享包导出、导入体检、只读试跑、绑定 diff | %s、%s、%s、%s |
| `platform/providers` | 四道闸判定、provider 档案、本机探测、切换与用量归属 | %s、%s、%s、%s、%s |
| `platform/assistant` | 只读查询、命令提议、提示词注入、人类指导与助手会话 | %s、%s、%s、%s、%s |
| `platform/sync` | 跨机事件/产物 outbox 与 HTTP 传输 | %s、%s |
| `platform/mcp` | Agent 调用的提交工具 MCP server 与助手 MCP server | %s、%s |
| `platform/web/workbench` | 零构建原生 SPA（画布、运行、审批、分享、Provider、系统巡检） | %s、%s、%s |
| `platform/maintenance.py` | 用量、完整性巡检、安全 GC、备份/恢复、项目重基线、链头锚点 | %s |
| `tools/wiki_gen.py` | 本 Wiki 的自动生成器 | %s |

## 3. 核心执行链

### 3.1 工作流运行

1. 用户在画布发起运行 → Workbench 生成命令提议（`run.start` 是 L2，必须人类批准）；
2. `ControlPlane.execute()` 依次执行四步：审批检查 → 重算 `expected_revision` → 目标占用检查 → 执行器；
3. `exec_run_start` 生成 `run_id` 并在后台线程调用 `run_workflow()`；
4. `run_workflow`：
   - 先建 `runs` 记录（即使后续失败也留痕）；
   - `gitops.ensure_baseline` 确保项目 Git 基线与 `PROJECT.sha256.json`；
   - `flowpkg.validate` 十项校验 + `runner/flow.py` 拓扑排序；
   - `binding.load_binding` + `preflight.preflight` 能力/四道闸体检；
   - 按拓扑序逐个节点执行：
     - `agent_stage`：只读快照 → 构造 MCP `submit_artifact` 工具 → 启动 harness 会话 → 权限裁决 → 产物收集 → mustFix 门禁；
     - `json_validator`：0 LLM，解析输入 JSON → 严格 Schema 校验 → 提交产物；
     - `note`：不占 stage，作为条件注入提示词；
   - 每步写事件，状态投影与事件同 SQLite 事务；
   - 结束写入 `run.json`、flush outbox、作废未注入指导、关闭数据库连接。
5. 任意失败都经过 `failmatrix` 分类并落 `failure.classified`，Run/Stage/Attempt 不允许停在中间态。

### 3.2 事件与完整性链

- 所有事实事件写入 `platform.db` 的 `events` 表（全局严格递增 `seq`），并在事务提交后追加到 `runs/<run_id>/events.jsonl`；
- `event_chain` 表保存每条事件的 `prev_hash/content_hash`，`EventStore.verify()` 同时核对镜像一致性和哈希链；
- 可导出离线链头锚点（`platform/maintenance.py anchor`），防止整链重算篡改；
- 项目级 `PROJECT.sha256.json` + 仓库外锚点 + Git baseline 构成项目完整性边界；
- 工作流包 `MANIFEST.sha256.json` + `workflow_hash` + 十项校验构成包完整性边界；
- 产物 `artifact.json + sha256` 不可变存储；命令审批绑定 `action_hash + expected_revision`。

### 3.3 只读与权限

- 只读等级统一输出 `audit-readonly`（尽力阻止、事后检测；不是安全边界）；
- 只读阶段：MCP 权限裁决只放行平台提交工具 + 阶段前后快照比对；
- edit 阶段：写路径限制在 worktree 根内，命令白名单拒绝 shell 元字符、重定向、find -exec/-delete、git branch 写操作等；
- 只读阶段出现快照差异直接 `readonly_violation` 失败且不自动还原。

## 4. 状态机与错误语义

- Run：`created → initialized → checked → bound → running → succeeded/blocked/failed/cancelled`
- Stage：`pending → dispatching → running → gating → succeeded`，支持 `retry_wait`、`waiting_*`、`blocked/failed/cancelled`
- Attempt：`created → starting → active → ended`，取消走 `cancelling → ended`
- 失败矩阵 `runner/failmatrix.py` 把错误类别映射为 `terminal / retryable / max_retries / next_action`；不可重试或重试耗尽后落终态。

## 5. 类与继承概览

项目的类以数据对象和独立服务为主，继承层级很浅：

- `ErrorCategory(str, Enum)`、`PlatformError(Exception)` 定义统一错误语义；
- `AcpDialect` 是所有 harness dialect 的基类：`KimiDialect / QCodeDialect / MCodeDialect / QoderDialect / ZCodeDialect` 等继承它；
- `_TracingHost(ProcHost)` 扩展进程宿主；`TransportTimeout(TransportError)` 细分超时；
- `Artifact / Flow / Node / Port / Snapshot / Event / Baseline / RepoState / Check / PreflightReport / RoleBinding / Binding` 为不可变或数据投影对象；
- 服务类（`EventStore / StateStore / ArtifactStore / CommandStore / ApprovalStore / ControlPlane / WorkbenchApp / Outbox` 等）以组合而非深继承组织。

完整基类、覆盖关系与每个类的方法列表见 [类与继承关系](classes.md)。

## 6. 测试与可复现性

- `make check`：全量 `compileall` + `mc` 语法检查；
- `make test-core`：核心契约（事件、流包、状态机、产物、M4、维护工具）；
- `make test-workbench`：Workbench HTTP 端到端；
- 额外契约：M5/M6/M8/M9 测试与 spotcheck 探针；
- GitHub Actions 在 Python 3.13 上执行上述测试；
- M9 matrix 在缺少本地 `reference/` 研究资料时自动 skip，不把未提交资料当依赖。

---

> 本页为架构导读；逐文件、逐函数的精确定义与参数/返回类型请从 [文件索引](files-index.md) 进入。
""" % (
        link("server.py"), link("workbench.py"), link("workflow.py"), link("mc"),
        link("platform/core/events.py"), link("platform/core/errors.py"),
        link("platform/core/ids.py"), link("platform/core/jsonschema.py"),
        link("platform/core/secrets.py"),
        link("platform/runner/runner.py"), link("platform/runner/state.py"),
        link("platform/runner/flow.py"), link("platform/runner/artifacts.py"),
        link("platform/control/commands.py"), link("platform/control/approvals.py"),
        link("platform/control/revision.py"), link("platform/control/service.py"),
        link("platform/control/executors.py"),
        link("platform/host/acp.py"), link("platform/host/dsh.py"),
        link("platform/host/zcode.py"), link("platform/host/jsonrpc.py"),
        link("platform/workbench/app.py"), link("platform/workbench/server.py"),
        link("platform/workbench/demo_harness.py"),
        link("platform/share/export.py"), link("platform/share/import_report.py"),
        link("platform/share/trial.py"), link("platform/share/binding_diff.py"),
        link("platform/providers/gates.py"), link("platform/providers/profiles.py"),
        link("platform/providers/probe.py"), link("platform/providers/switch.py"),
        link("platform/providers/usage.py"),
        link("platform/assistant/queries.py"), link("platform/assistant/propose.py"),
        link("platform/assistant/prompt.py"), link("platform/assistant/guidance.py"),
        link("platform/assistant/session.py"),
        link("platform/sync/outbox.py"), link("platform/sync/transport.py"),
        link("platform/mcp/submit_server.py"), link("platform/mcp/assistant_server.py"),
        link("platform/web/workbench/app.js"), link("platform/web/workbench/index.html"),
        link("platform/web/workbench/styles.css"), link("platform/maintenance.py"),
        link("tools/wiki_gen.py"),
    )


# --------------------------------------------------------------------------
# 主流程
# --------------------------------------------------------------------------
def main() -> int:
    all_files = tracked_files()
    # 代码文件单独分析
    code_files = [rel for rel in all_files if is_code_file(rel)]
    analyses: dict[str, dict] = {}
    for rel in code_files:
        analyses[rel] = analyze_code_file(rel)
    registry = build_class_registry(analyses)

    # 清理旧的生成结果，避免已删除文件留下幽灵页面
    if FILES_DIR.exists():
        for child in sorted(FILES_DIR.rglob("*"), reverse=True):
            if child.is_file():
                child.unlink()
            elif child.is_dir():
                try:
                    child.rmdir()
                except OSError:
                    pass
    FILES_DIR.mkdir(parents=True, exist_ok=True)
    FUNCTION_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    for old in FUNCTION_INDEX_DIR.glob("*.md"):
        old.unlink()

    # 代码文件详细页
    for rel, analysis in analyses.items():
        page_rel = "files/%s.md" % rel
        page_path = WIKI_DIR / page_rel
        page_path.parent.mkdir(parents=True, exist_ok=True)
        page_path.write_text(render_code_file_page(rel, analysis, page_rel, registry, analyses),
                             encoding="utf-8")

    # 非代码文件目录
    noncode_items: list[tuple[str, str, str, int]] = []
    for rel in all_files:
        if rel in analyses:
            continue
        kind, summary = summarize_noncode(rel)
        try:
            size = (ROOT / rel).stat().st_size
        except OSError:
            size = 0
        noncode_items.append((rel, kind, summary, size))
    (WIKI_DIR / "non-code-files.md").write_text(render_noncode_page(noncode_items), encoding="utf-8")

    # 函数索引：按包/测试阶段拆分
    groups: dict[str, list[tuple[str, list[dict]]]] = {}
    group_counts: dict[str, int] = {}
    for rel, analysis in sorted(analyses.items()):
        funcs = analysis.get("functions") or []
        if not funcs:
            continue
        group = function_index_group(rel)
        groups.setdefault(group, []).append((rel, funcs))
        group_counts[group] = group_counts.get(group, 0) + len(funcs)
    for group, pairs in groups.items():
        (FUNCTION_INDEX_DIR / ("%s.md" % group)).write_text(
            render_function_index(group, pairs), encoding="utf-8")
    (WIKI_DIR / "function-index.md").write_text(
        render_function_index_home(analyses, group_counts), encoding="utf-8")

    # 类索引、文件索引、架构与首页
    (WIKI_DIR / "classes.md").write_text(render_classes_page(analyses, registry), encoding="utf-8")
    (WIKI_DIR / "files-index.md").write_text(
        render_files_index(all_files, analyses, noncode_items), encoding="utf-8")
    (WIKI_DIR / "architecture.md").write_text(render_architecture(analyses), encoding="utf-8")

    class_count = sum(len(a.get("classes") or []) for a in analyses.values())
    function_count = sum(len(a.get("functions") or []) for a in analyses.values())
    documented = sum(
        1 for a in analyses.values() for f in (a.get("functions") or []) if f.get("doc")
    )
    (WIKI_DIR / "README.md").write_text(
        render_wiki_home(all_files, analyses, len(noncode_items), class_count, function_count, documented),
        encoding="utf-8",
    )

    print("Wiki 已生成：%s" % WIKI_DIR)
    print("  tracked files: %d" % len(all_files))
    print("  code files: %d" % len(analyses))
    print("  non-code files: %d" % len(noncode_items))
    print("  classes: %d" % class_count)
    print("  functions/methods: %d (with docstring: %d)" % (function_count, documented))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
