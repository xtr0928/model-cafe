#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 平台命令行（M2 契约第 10 节）。

用法（不要用 python3 -m platform.cli，标准库 platform 会被遮蔽）：

    python3 platform/cli.py init-project <path> [--allow-dirty] [--data-dir <dir>]
    python3 platform/cli.py doctor
    python3 platform/cli.py run-once --project <path> --harness kimi \
        --prompt-file <file> [--data-dir <dir>] [--timeout <秒>]
    python3 platform/cli.py run --flow <包目录> --project <目录> --binding <platform.toml> \
        [--data-dir <目录>] [--profiles <目录>] [--allow-dirty] [--allow-unverified] \
        [--max-stages N] [--input <id>=<文件路径>] \
        [--sync-url <地址> --sync-token-env <环境变量名>]
    python3 platform/cli.py export <包目录> --out <目录> [--git]
    python3 platform/cli.py import <包目录> [--json] [--profiles DIR] [--binding FILE]

只创建或修改本任务书列出的文件；只用标准库，零依赖。
密钥值不出现在命令行参数、日志与输出里：doctor 只报版本与在不在 PATH。
"""

from __future__ import annotations

import argparse
import dataclasses
import json
import os
import shutil
import subprocess
import sys

if sys.version_info < (3, 11):
    sys.stderr.write(
        "Model Cafe 需要 Python 3.11+（推荐 3.13）。当前版本：%s\n"
        % sys.version.split()[0]
    )
    raise SystemExit(2)
from pathlib import Path

# platform/ 自己就是导入根。
_HERE = Path(__file__).resolve().parent
if str(_HERE) not in sys.path:
    sys.path.insert(0, str(_HERE))

import gitops  # noqa: E402
from core.errors import ErrorCategory, PlatformError  # noqa: E402
from core.events import EventStore  # noqa: E402
from core.ids import new_id  # noqa: E402
from host.acp import AcpSession  # noqa: E402
from host.dialects.kimi import KimiDialect  # noqa: E402

__all__ = ["main", "build_parser"]

#: doctor 要看的 harness。
DOCTOR_BINARIES = ("kimi", "dsh", "zcode", "qoderclicn", "mcode")

#: run-once 支持的 harness。M2 只落地 Kimi。
HARNESSES = {
    "kimi": {
        "argv": ["kimi", "acp"],
        "dialect": lambda: KimiDialect(),
    },
}

#: harness 可执行文件的额外查找目录（本机 npm 全局 bin）。
EXTRA_BIN_DIRS = (Path.home() / ".local" / "bin",)

#: doctor 探测版本时的超时（秒）。
VERSION_TIMEOUT = 20.0


# --------------------------------------------------------------------------
# 基础工具
# --------------------------------------------------------------------------
def _resolve_data_dir(explicit, project=None) -> Path:
    """data_dir：显式参数 > 环境变量 CAFE_DATA_DIR > 项目目录下的 .cafe。"""
    if explicit:
        return Path(explicit).expanduser().resolve()
    env = os.environ.get("CAFE_DATA_DIR")
    if env:
        return Path(env).expanduser().resolve()
    if project is not None:
        return (Path(project).expanduser().resolve() / ".cafe")
    return (Path.cwd() / ".cafe")


def _resolve_binary(name: str):
    """找可执行文件：先看 PATH，再看 ~/.local/bin。找不到返回 None。"""
    found = shutil.which(name)
    if found:
        return found
    for directory in EXTRA_BIN_DIRS:
        candidate = directory / name
        if candidate.is_file() and os.access(str(candidate), os.X_OK):
            return str(candidate)
    return None


def _binary_version(path) -> str:
    """跑一次 --version，取第一行；失败返回空串。"""
    try:
        proc = subprocess.run(
            [path, "--version"],
            capture_output=True,
            text=True,
            timeout=VERSION_TIMEOUT,
            check=False,
        )
    except (OSError, subprocess.SubprocessError):
        return ""
    output = (proc.stdout or "") + (proc.stderr or "")
    for line in output.splitlines():
        line = line.strip()
        if line:
            return line
    return ""


def _dump(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, indent=2, default=str)


def _read_prompt(path) -> str:
    target = Path(path).expanduser()
    try:
        return target.read_text(encoding="utf-8")
    except OSError as exc:
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "读提示词文件失败：%s" % exc,
            details={"path": str(target)},
        ) from exc


# --------------------------------------------------------------------------
# 事件
# --------------------------------------------------------------------------
def _emit_project_events(store, baseline, repo_state) -> None:
    """项目层事件。顺序：detected → initialized → baseline_committed → dirty_recorded。"""
    actor = {"type": "platform", "id": "cafe"}
    store.append(
        "project.detected",
        actor=actor,
        payload={
            "path": repo_state.path,
            "is_repo": repo_state.state.is_repo,
            "head": repo_state.state.head,
            "branch": repo_state.state.branch,
            "clean": repo_state.state.clean,
            "git_version": repo_state.state.git_version,
        },
    )
    store.append(
        "project.initialized",
        actor=actor,
        payload={
            "path": repo_state.path,
            "created_repo": baseline.created_repo,
            "branch": baseline.branch,
            "identity": baseline.identity,
            "gitignore_written": baseline.gitignore_written,
            "gitignore_appended": list(baseline.gitignore_appended),
            "gitignore_missing": list(baseline.gitignore_missing),
        },
    )
    if baseline.baseline_commit:
        store.append(
            "project.baseline_committed",
            actor=actor,
            payload={
                "path": repo_state.path,
                "baseline_commit": baseline.baseline_commit,
                "branch": baseline.branch,
                "created_repo": baseline.created_repo,
            },
        )
    if baseline.dirty_paths:
        store.append(
            "project.dirty_recorded",
            actor=actor,
            payload={"path": repo_state.path, "dirty_paths": list(baseline.dirty_paths)},
        )


# --------------------------------------------------------------------------
# 子命令
# --------------------------------------------------------------------------
def cmd_init_project(args) -> int:
    project = Path(args.path).expanduser().resolve()
    if not project.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "项目目录不存在：%s" % project,
            details={"path": str(project)},
        )

    data_dir = _resolve_data_dir(args.data_dir, project)

    # 先探测再建基线：被拒（工作区脏）时也能记下脏路径。
    state = gitops.detect(project)
    try:
        baseline = gitops.ensure_baseline(project, allow_dirty=args.allow_dirty)
    except PlatformError as exc:
        if exc.category == ErrorCategory.PRECONDITION_FAILED:
            store = EventStore(data_dir)
            try:
                store.append(
                    "project.dirty_recorded",
                    actor={"type": "platform", "id": "cafe"},
                    payload={
                        "path": str(project),
                        "dirty_paths": list(exc.details.get("dirty_paths") or []),
                        "rejected": True,
                    },
                )
            finally:
                store.close()
        raise

    store = EventStore(data_dir)
    try:
        _emit_project_events(store, baseline, _RepoContext(path=str(project), state=state))
    finally:
        store.close()

    print(_dump(dataclasses.asdict(baseline)))
    return 0


def cmd_doctor(args) -> int:
    lines = []
    lines.append("python: %s" % sys.version.split()[0])
    lines.append("python-exe: %s" % sys.executable)

    git_version = ""
    git_path = shutil.which("git")
    if git_path:
        git_version = _binary_version(git_path)
    lines.append("git: %s" % (git_version or "not found"))

    for name in DOCTOR_BINARIES:
        path = _resolve_binary(name)
        if path is None:
            lines.append("%s: not found in PATH" % name)
            continue
        in_path = shutil.which(name) is not None
        version = _binary_version(path)
        lines.append(
            "%s: %s (%s, in PATH: %s)"
            % (name, version or "version unknown", path, "yes" if in_path else "no")
        )

    print(chr(10).join(lines))
    return 0


def cmd_doctor_dispatch(args) -> int:
    """doctor 的入口：带 --flow 走分享包体检/试跑；否则走原来的本机环境体检。"""
    if getattr(args, "flow", None):
        return cmd_doctor_flow(args)
    return cmd_doctor(args)


def cmd_run_once(args) -> int:
    project = Path(args.project).expanduser().resolve()
    if not project.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "项目目录不存在：%s" % project,
            details={"path": str(project)},
        )

    harness_key = args.harness
    if harness_key not in HARNESSES:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "M2 只支持这些 harness：%s" % ", ".join(sorted(HARNESSES)),
            details={"harness": harness_key},
        )
    spec = HARNESSES[harness_key]

    data_dir = _resolve_data_dir(args.data_dir, project)
    prompt_text = _read_prompt(args.prompt_file)

    state = gitops.detect(project)
    baseline = gitops.ensure_baseline(project, allow_dirty=False)

    store = EventStore(data_dir)
    run_id = new_id("run")
    attempt_id = new_id("attempt")
    agent_id = new_id("agent")
    session = None
    turn = None
    exit_error = None

    try:
        _emit_project_events(store, baseline, _RepoContext(path=str(project), state=state))
        store.append(
            "run.started",
            run_id=run_id,
            attempt_id=attempt_id,
            agent_id=agent_id,
            actor={"type": "platform", "id": "cafe"},
            payload={
                "harness": harness_key,
                "project": str(project),
                "data_dir": str(data_dir),
            },
        )

        binary = _resolve_binary(spec["argv"][0])
        if binary is None:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "找不到 harness 可执行文件：%s" % spec["argv"][0],
                details={"harness": harness_key},
            )
        argv = [binary] + list(spec["argv"][1:])

        env = dict(os.environ)
        env["PATH"] = os.pathsep.join(
            [str(d) for d in EXTRA_BIN_DIRS if d.is_dir()] + [env.get("PATH", "")]
        )
        env.setdefault("CAFE_DATA_DIR", str(data_dir))

        timeouts = {}
        if args.timeout:
            timeouts["prompt"] = float(args.timeout)
            timeouts["total_timeout"] = float(args.timeout)

        session = AcpSession(
            harness=harness_key,
            argv=argv,
            cwd=str(project),
            env=env,
            dialect=spec["dialect"](),
            events=store,
            run_id=run_id,
            stage_id=None,
            attempt_id=attempt_id,
            agent_id=agent_id,
            timeouts=timeouts,
        )
        session.start()
        turn = session.prompt(prompt_text)
    except PlatformError as exc:
        exit_error = exc
    finally:
        if session is not None:
            try:
                session.close()
            except Exception:
                pass

    last_seq = store.last_seq()
    events_jsonl = str(store.mirror_path(run_id))
    if session is not None:
        frames_jsonl = str(session.frames_path())
    else:
        frames_jsonl = str(
            Path(data_dir)
            / "runs"
            / run_id
            / "attempts"
            / attempt_id
            / "frames.jsonl"
        )

    if exit_error is None:
        store.append(
            "run.finished",
            run_id=run_id,
            attempt_id=attempt_id,
            agent_id=agent_id,
            actor={"type": "platform", "id": "cafe"},
            payload={
                "harness": harness_key,
                "turn_status": turn.status if turn else None,
            },
        )
    else:
        store.append(
            "run.failed",
            run_id=run_id,
            attempt_id=attempt_id,
            agent_id=agent_id,
            actor={"type": "platform", "id": "cafe"},
            payload={"harness": harness_key, "error": exit_error.to_dict()},
        )
    last_seq = store.last_seq()
    store.close()

    if exit_error is not None:
        print(
            _dump(
                {
                    "ok": False,
                    "error": exit_error.to_dict(),
                    "baseline": dataclasses.asdict(baseline),
                    "last_seq": last_seq,
                    "events_jsonl": events_jsonl,
                }
            ),
            file=sys.stderr,
        )
        return 1

    print(
        _dump(
            {
                "ok": True,
                "baseline": dataclasses.asdict(baseline),
                "turn": turn.to_dict() if turn else None,
                "last_seq": last_seq,
                "events_jsonl": events_jsonl,
                "frames_jsonl": frames_jsonl,
                "run_id": run_id,
                "attempt_id": attempt_id,
            }
        )
    )
    return 0


def cmd_run(args) -> int:
    """按阶段表跑一个工作流（M3 契约第 9 节）。"""
    # 放在函数里导入：runner 自己把 platform/ 放进 sys.path，模块顶层不碰它。
    from runner.runner import run_workflow

    project = Path(args.project).expanduser().resolve()
    if not project.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "项目目录不存在：%s" % project,
            details={"path": str(project)},
        )

    flow_pkg = Path(args.flow).expanduser().resolve()
    if not flow_pkg.is_dir():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "工作流包目录不存在：%s" % flow_pkg,
            details={"path": str(flow_pkg)},
        )

    binding_path = Path(args.binding).expanduser().resolve()
    if not binding_path.is_file():
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "本机绑定文件不存在：%s" % binding_path,
            details={"path": str(binding_path)},
        )

    data_dir = _resolve_data_dir(args.data_dir, project)
    profiles_dir = (
        Path(args.profiles).expanduser().resolve()
        if args.profiles
        else (_HERE / "profiles")
    )

    inputs = {}
    for item in args.input or []:
        if "=" not in item:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "--input 的格式是 <id>=<文件路径>，实际是 %r" % (item,),
                details={"input": item},
            )
        key, _, path = item.partition("=")
        key = key.strip()
        if not key:
            raise PlatformError(
                ErrorCategory.PRECONDITION_FAILED,
                "--input 缺输入 id：%r" % (item,),
                details={"input": item},
            )
        inputs[key] = _read_prompt(path)

    result = run_workflow(
        flow_pkg=flow_pkg,
        project=project,
        data_dir=data_dir,
        binding_path=binding_path,
        profiles_dir=profiles_dir,
        allow_dirty=bool(args.allow_dirty),
        allow_unverified=bool(args.allow_unverified),
        max_stages=args.max_stages,
        inputs=inputs,
        sync_url=args.sync_url,
        sync_token_env=args.sync_token_env,
    )
    print(_dump(result))
    return 0


# --------------------------------------------------------------------------
# M5 控制面：command 子命令
# --------------------------------------------------------------------------
def _command_control(args):
    """造一个控制面核心（事件中心 + 控制面）。"""
    from control.service import ControlPlane

    data_dir = Path(args.data_dir).expanduser().resolve()
    store = EventStore(data_dir)
    return store, ControlPlane(store, data_dir)


def _cmd_command_propose(args) -> int:
    """command propose：读请求文件，提议一条命令。"""
    request_path = Path(args.request).expanduser()
    try:
        raw = request_path.read_text(encoding="utf-8")
    except OSError as exc:
        raise PlatformError(
            ErrorCategory.IO_ERROR,
            "请求文件读不出来：%s（%s）" % (request_path, exc),
            details={"path": str(request_path)},
        ) from exc
    try:
        request = json.loads(raw)
    except ValueError as exc:
        raise PlatformError(
            ErrorCategory.PROTOCOL_ERROR,
            "请求文件不是合法 JSON：%s" % exc,
            details={"path": str(request_path)},
        ) from exc
    if not isinstance(request, dict):
        raise PlatformError(
            ErrorCategory.PROTOCOL_ERROR,
            "请求文件的内容必须是对象",
            details={"path": str(request_path)},
        )
    if not isinstance(request.get("requester"), dict):
        request["requester"] = {
            "type": args.actor_type,
            "id": args.actor_id,
        }

    store, control = _command_control(args)
    try:
        result = control.propose(request)
    finally:
        store.close()
    print(_dump(result))
    return 0 if result.get("ok") else 1


def _cmd_command_approve(args) -> int:
    """command approve：人类批准（actor.type 固定 human）。"""
    store, control = _command_control(args)
    try:
        result = control.approve(args.approval, actor={"type": "human", "id": args.actor_id})
    finally:
        store.close()
    print(_dump(result))
    return 0 if result.get("ok") else 1


def _cmd_command_reject(args) -> int:
    """command reject：人类拒绝（actor.type 固定 human）。"""
    store, control = _command_control(args)
    try:
        result = control.reject(args.approval, actor={"type": "human", "id": args.actor_id})
    finally:
        store.close()
    print(_dump(result))
    return 0 if result.get("ok") else 1


def _cmd_command_status(args) -> int:
    """command status：查一条命令。"""
    store, control = _command_control(args)
    try:
        result = control.status(args.command)
    finally:
        store.close()
    print(_dump(result))
    return 0 if result.get("ok") else 1


def _cmd_command_serve(args) -> int:
    """command serve：起控制面 HTTP 服务（只绑 127.0.0.1）。"""
    from control.service import DEFAULT_HOST, ControlPlaneServer

    if args.host != DEFAULT_HOST:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "控制面只绑 %s，不许绑别的地址（收到 %r）" % (DEFAULT_HOST, args.host),
            details={"host": args.host, "allowed": DEFAULT_HOST},
        )

    store, control = _command_control(args)
    server = ControlPlaneServer(control, host=args.host, port=args.port)
    try:
        print(
            _dump(
                {
                    "ok": True,
                    "service": "control-plane",
                    "host": server.server_address[0],
                    "port": server.server_address[1],
                }
            ),
            flush=True,
        )
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        store.close()
    return 0


def cmd_command(args) -> int:
    """command 子命令的总入口。"""
    action = getattr(args, "command_action", None)
    handlers = {
        "propose": _cmd_command_propose,
        "approve": _cmd_command_approve,
        "reject": _cmd_command_reject,
        "status": _cmd_command_status,
        "serve": _cmd_command_serve,
    }
    handler = handlers.get(action)
    if handler is None:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "command 子命令不认识：%r" % (action,),
            details={"action": action, "known": sorted(handlers)},
        )
    return handler(args)


# --------------------------------------------------------------------------
# M7 控制面：provider 子命令（档案、四道闸、切换提议、用量统计）
# --------------------------------------------------------------------------
#: provider 档案的默认目录。
DEFAULT_PROFILES_DIR = _HERE / "profiles"

#: 探针证据的默认目录（相对仓库根）。
DEFAULT_EVIDENCE_DIR = _HERE.parent / "tests" / "probes" / "logs" / "m7"


def _resolve_profiles_dir(args) -> Path:
    """能力档案目录：显式参数 > 默认 platform/profiles。"""
    explicit = getattr(args, "profiles", None)
    if explicit:
        return Path(explicit).expanduser().resolve()
    return DEFAULT_PROFILES_DIR.resolve()


def _provider_profile_path(harness, provider, profiles_dir) -> Path:
    """provider 档案路径：<profiles_dir>/providers/<harness>/<provider>.json。"""
    return (
        Path(profiles_dir).expanduser()
        / "providers"
        / str(harness)
        / ("%s.json" % provider)
    )


def _gate_status(profile) -> dict:
    """按档案里的 verified 块给四道闸的结论。

    口径与 T1 的 missing_gates 一致：只有显式的真值（is True）算过闸。
    """
    from providers.profiles import GATES, missing_gates

    missing = list(missing_gates(profile))
    gates = {}
    for name in GATES:
        ok = name not in missing
        gates[name] = {
            "ok": ok,
            "reason": "档案 verified 记录为真" if ok else "档案 verified 缺这一项或不为真",
        }
    return {
        "gates": gates,
        "missing": missing,
        "passed": not missing,
    }


def _evidence_path_for(harness, provider, profiles_dir):
    """证据文件路径：档案里写了就用档案的，否则看默认的探针证据目录。"""
    from providers.profiles import load_provider_profile

    profile = load_provider_profile(harness, provider, profiles_dir)
    if isinstance(profile, dict):
        recorded = profile.get("evidence_path")
        if isinstance(recorded, str) and recorded.strip():
            return recorded.strip()
    candidate = DEFAULT_EVIDENCE_DIR / ("%s-%s-probe.json" % (harness, provider))
    if candidate.is_file():
        return str(candidate)
    return None


def _cmd_provider_list(args) -> int:
    """provider list：列每个 harness 下的 provider 与四道闸状态。纯读。"""
    from providers.profiles import list_providers, load_provider_profile, provider_identity

    profiles_dir = _resolve_profiles_dir(args)
    providers_root = profiles_dir / "providers"
    harnesses = {}
    if providers_root.is_dir():
        for harness_dir in sorted(providers_root.iterdir()):
            if not harness_dir.is_dir():
                continue
            harness = harness_dir.name
            entries = []
            for provider in list_providers(harness, profiles_dir):
                profile = load_provider_profile(harness, provider, profiles_dir)
                if profile is None:
                    continue
                status = _gate_status(profile)
                identity = provider_identity(profile)
                provider_block = profile.get("provider")
                api_key_env = None
                if isinstance(provider_block, dict):
                    candidate = provider_block.get("api_key_env")
                    if isinstance(candidate, str) and candidate.strip():
                        # 只登记环境变量名，绝不打印密钥值（硬约束 28）。
                        api_key_env = candidate.strip()
                entries.append(
                    {
                        "provider": identity["provider"],
                        "model": identity["model"],
                        "api_key_env": api_key_env,
                        "gates": status["gates"],
                        "missing": status["missing"],
                        "passed": status["passed"],
                        "verified_at": profile.get("verified_at"),
                        "verified_by": profile.get("verified_by"),
                    }
                )
            harnesses[harness] = entries
    print(
        _dump(
            {
                "ok": True,
                "profiles_dir": str(profiles_dir),
                "harnesses": harnesses,
            }
        )
    )
    return 0


def _cmd_provider_gate(args) -> int:
    """provider gate：打印某个 provider 的四道闸判定与证据路径。纯读。"""
    from providers.profiles import load_provider_profile, provider_identity

    profiles_dir = _resolve_profiles_dir(args)
    profile = load_provider_profile(args.harness, args.provider, profiles_dir)
    if profile is None:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "provider 档案不存在：%s"
            % _provider_profile_path(args.harness, args.provider, profiles_dir),
            details={
                "harness": args.harness,
                "provider": args.provider,
                "profiles_dir": str(profiles_dir),
            },
        )
    status = _gate_status(profile)
    identity = provider_identity(profile)
    print(
        _dump(
            {
                "ok": True,
                "harness": args.harness,
                "provider": identity["provider"],
                "model": identity["model"],
                "gates": status["gates"],
                "missing": status["missing"],
                "passed": status["passed"],
                "verified_at": profile.get("verified_at"),
                "verified_by": profile.get("verified_by"),
                "evidence_path": _evidence_path_for(
                    args.harness, args.provider, profiles_dir
                ),
            }
        )
    )
    return 0


def _resolve_binding_path(args) -> Path:
    """本机绑定文件：显式参数 > 环境变量 CAFE_BINDING > 当前目录的 platform.toml。"""
    explicit = getattr(args, "binding", None)
    if explicit:
        return Path(explicit).expanduser().resolve()
    from_env = os.environ.get("CAFE_BINDING")
    if from_env:
        return Path(from_env).expanduser().resolve()
    return (Path.cwd() / "platform.toml").resolve()


def _cmd_provider_switch(args) -> int:
    """provider switch：只生成 diff 与提议，**不落盘**（契约第 5 节第 4、5 条）。"""
    from providers.switch import plan_switch

    profiles_dir = _resolve_profiles_dir(args)
    binding_path = _resolve_binding_path(args)
    plan = plan_switch(
        binding_path,
        role=args.role,
        to_provider=args.to,
        profiles_dir=profiles_dir,
        reason=args.reason,
    )
    if plan["blocked"]:
        print(
            _dump(
                {
                    "ok": False,
                    "blocked": True,
                    "role": plan["role"],
                    "from": plan["from"],
                    "to": plan["to"],
                    "gate_missing": plan["gate_missing"],
                    "reason": plan["reason"],
                    "next_step": "目标 provider 未过闸，不许换；先补齐四道闸的证据",
                }
            ),
            file=sys.stderr,
        )
        return 1
    print(
        _dump(
            {
                "ok": True,
                "blocked": False,
                "role": plan["role"],
                "from": plan["from"],
                "to": plan["to"],
                "gate_missing": plan["gate_missing"],
                "reason": plan["reason"],
                "current_sha256": plan["current_sha256"],
                "diff": plan["diff"],
                "new_text": plan["new_text"],
                "applied": False,
                "next_step": (
                    "这只是提议：落盘要走 M5 的 binding.propose_update ＋ "
                    "binding.apply_update（人类批准）"
                ),
            }
        )
    )
    return 0


def _cmd_provider_stats(args) -> int:
    """provider stats：按模型身份统计用量。T4 的统计模块没落盘就明说未就绪。"""
    try:
        from providers import usage as usage_mod
    except ImportError:
        print(
            "统计模块未就绪：T4 的 providers/usage.py 还没落盘，不许自己造一份统计。",
            file=sys.stderr,
        )
        return 1
    data_dir = Path(args.data_dir).expanduser().resolve() if args.data_dir else (
        Path.cwd() / ".cafe"
    )
    store = EventStore(data_dir)
    try:
        events = store.read()
    finally:
        store.close()
    print(_dump({"ok": True, "data_dir": str(data_dir), "stats": usage_mod.aggregate(events)}))
    return 0


def cmd_provider(args) -> int:
    """provider 子命令的总入口。"""
    action = getattr(args, "provider_action", None)
    handlers = {
        "list": _cmd_provider_list,
        "gate": _cmd_provider_gate,
        "switch": _cmd_provider_switch,
        "stats": _cmd_provider_stats,
    }
    handler = handlers.get(action)
    if handler is None:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "provider 子命令不认识：%r" % (action,),
            details={"action": action, "known": sorted(handlers)},
        )
    return handler(args)


# --------------------------------------------------------------------------
# M8 分享：export / import 子命令
# --------------------------------------------------------------------------
def cmd_export(args) -> int:
    """export：把工作流包导成分享包（不含绑定、密钥与绝对路径）。"""
    from share.export import export_package

    src = Path(args.package).expanduser().resolve()
    out_arg = getattr(args, "out", None) or getattr(args, "out_positional", None)
    if not out_arg:
        raise PlatformError(
            ErrorCategory.PRECONDITION_FAILED,
            "缺输出目录：--out <目录>",
            details={"package": str(src)},
        )
    out = Path(out_arg).expanduser().resolve()

    store = None
    try:
        if getattr(args, "data_dir", None):
            store = EventStore(_resolve_data_dir(args.data_dir))
        result = export_package(src, out, events=store, git=bool(args.git))
    finally:
        if store is not None:
            store.close()
    print(_dump(result))
    return 0


def cmd_import(args) -> int:
    """import：导入体检报告。

    T1 只留骨架：导入模块（platform/share/import_report.py，M8-T2）没落盘时，
    打印"导入模块未就绪（等 M8-T2）"并以非零退出。T2 落盘后由 T2 接管这段。
    """
    try:
        from share.import_report import build_report, render_text
    except ImportError:
        print("导入模块未就绪（等 M8-T2）", file=sys.stderr)
        return 1
    report = build_report(
        Path(args.package).expanduser().resolve(),
        profiles_dir=_resolve_profiles_dir(args),
        binding_path=getattr(args, "binding", None),
    )
    if getattr(args, "json", False):
        print(_dump(report))
    else:
        print(render_text(report))
    rejected = [
        role for role in (report.get("roles") or []) if role.get("status") == "rejected"
    ]
    return 1 if rejected else 0


# --------------------------------------------------------------------------
# M6：assistant 子命令（助手会话，只读工具 + 只能提议）
# --------------------------------------------------------------------------
def cmd_assistant(args) -> int:
    """assistant ask / serve：起独立的助手会话（M6-T4）。"""
    from assistant.session import AssistantSession

    action = getattr(args, "assistant_action", None)
    data_dir = _resolve_data_dir(getattr(args, "data_dir", None))
    profiles_dir = _resolve_profiles_dir(args)
    binding_path = _resolve_binding_path(args)
    session = AssistantSession(
        data_dir=data_dir,
        profiles_dir=profiles_dir,
        binding_path=binding_path,
    )
    try:
        if action == "serve":
            return _assistant_serve(session, as_json=bool(getattr(args, "json", False)))
        question = getattr(args, "question", "") or ""
        if not str(question).strip():
            print("缺少问题：assistant ask <问题>", file=sys.stderr)
            return 2
        result = session.ask(question)
        if getattr(args, "json", False):
            print(_dump(result))
        else:
            print(result.get("answer") or "")
            if result.get("event_ids") or result.get("attempt_ids"):
                print("")
                print("引用：event_ids=%s attempt_ids=%s" % (
                    ",".join(result.get("event_ids") or []) or "-",
                    ",".join(result.get("attempt_ids") or []) or "-"))
        return 0
    finally:
        try:
            session.close()
        except Exception:  # noqa: BLE001
            pass


def _assistant_serve(session, *, as_json=False) -> int:
    """常驻问答：从 stdin 逐行读问题。空行跳过；遇到 EOF 退出。"""
    import json as _json

    for line in sys.stdin:
        question = line.strip()
        if not question:
            continue
        result = session.ask(question)
        if as_json:
            print(_dump(result), flush=True)
        else:
            print(result.get("answer") or "", flush=True)
    return 0


# --------------------------------------------------------------------------
# M8：doctor --flow（体检分享包；--trial 才试跑）
# --------------------------------------------------------------------------
def cmd_doctor_flow(args) -> int:
    """doctor --flow <包目录> [--trial]：只打体检报告；--trial 才在临时目录试跑。"""
    from share.import_report import build_report, render_text

    pkg = Path(args.flow).expanduser().resolve()
    profiles_dir = _resolve_profiles_dir(args)
    binding_path = _resolve_binding_path(args)
    if not Path(binding_path).is_file():
        binding_path = None
    if getattr(args, "trial", False):
        from share.trial import trial
        result = trial(pkg, binding_path=binding_path, profiles_dir=profiles_dir)
        if getattr(args, "json", False):
            print(_dump(result))
        else:
            print("试跑：%s" % ("成功" if result.get("ok") else "失败"))
            print("  stage_id：%s" % (result.get("stage_id") or "-"))
            print("  产物：%s" % (", ".join(result.get("artifact_ids") or []) or "-"))
            if result.get("failure"):
                print("  失败分类：%s" % result["failure"])
                print("  下一步：%s" % result.get("next_step"))
            print("  临时目录：%s" % result.get("work_root"))
        return 0 if result.get("ok") else 1
    report = build_report(pkg, profiles_dir=profiles_dir, binding_path=binding_path)
    if getattr(args, "json", False):
        print(_dump(report))
    else:
        print(render_text(report))
    rejected = any(r.get("status") == "rejected" for r in report.get("roles") or [])
    return 1 if rejected else 0


# --------------------------------------------------------------------------
# Workbench：本地 Agent 协作工作台
# --------------------------------------------------------------------------
def cmd_workbench(args) -> int:
    """起 Workbench 本地网页服务（只绑 127.0.0.1，默认端口 61903）。"""
    from workbench.server import run_server

    return run_server(
        workspace=getattr(args, "workspace", None),
        data_dir=getattr(args, "data_dir", None),
        profiles_dir=getattr(args, "profiles", None),
        host=getattr(args, "host", "127.0.0.1"),
        port=getattr(args, "port", 61903),
        open_browser=bool(getattr(args, "open", False)),
    )


# --------------------------------------------------------------------------
# 辅助
# --------------------------------------------------------------------------
class _RepoContext:
    """把探测结果与路径一起带着走。"""

    __slots__ = ("path", "state")

    def __init__(self, path, state):
        self.path = path
        self.state = state


# --------------------------------------------------------------------------
# 入口
# --------------------------------------------------------------------------
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="platform/cli.py",
        description="Model Cafe 平台命令行（M2）",
    )
    sub = parser.add_subparsers(dest="command")

    init_parser = sub.add_parser("init-project", help="初始化项目 git 基线")
    init_parser.add_argument("path", help="项目目录")
    init_parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="工作区已有改动时也继续（脏文件只登记，不提交）",
    )
    init_parser.add_argument("--data-dir", default=None, help="平台数据目录")
    init_parser.set_defaults(func=cmd_init_project)

    doctor_parser = sub.add_parser(
        "doctor", help="体检本机环境；带 --flow 时改为对分享包出导入体检报告（--trial 试跑）"
    )
    # M8-T3：给已有 doctor 加分享包选项（不带 --flow 时行为与原来一模一样）
    doctor_parser.add_argument("--flow", default=None, help="分享包目录（给了就做导入体检）")
    doctor_parser.add_argument("--trial", action="store_true", help="在临时目录试跑只读阶段")
    doctor_parser.add_argument("--binding", default=None, help="本机绑定 platform.toml 的路径")
    doctor_parser.add_argument("--profiles", default=None, help="能力档案目录")
    doctor_parser.add_argument("--json", action="store_true", help="输出 JSON")
    doctor_parser.set_defaults(func=cmd_doctor_dispatch)

    run_parser = sub.add_parser("run-once", help="跑一轮真实 harness")
    run_parser.add_argument("--project", required=True, help="项目目录")
    run_parser.add_argument("--harness", required=True, help="harness 名（M2：kimi）")
    run_parser.add_argument("--prompt-file", required=True, help="提示词文件")
    run_parser.add_argument("--data-dir", default=None, help="平台数据目录")
    run_parser.add_argument("--timeout", type=float, default=None, help="本轮超时秒数")
    run_parser.set_defaults(func=cmd_run_once)

    workflow_parser = sub.add_parser("run", help="按阶段表跑一个工作流")
    workflow_parser.add_argument("--flow", required=True, help="工作流包目录")
    workflow_parser.add_argument("--project", required=True, help="项目目录")
    workflow_parser.add_argument("--binding", required=True, help="本机绑定 platform.toml")
    workflow_parser.add_argument("--data-dir", default=None, help="平台数据目录")
    workflow_parser.add_argument("--profiles", default=None, help="能力档案目录")
    workflow_parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="工作区已有改动时也继续（脏文件只登记，不提交）",
    )
    workflow_parser.add_argument(
        "--allow-unverified",
        action="store_true",
        help="未实测的能力降级放行（降级会留痕）",
    )
    workflow_parser.add_argument(
        "--max-stages", type=int, default=None, help="最多跑几个阶段"
    )
    workflow_parser.add_argument(
        "--input",
        action="append",
        default=None,
        metavar="<id>=<文件路径>",
        help="外部输入，可重复给",
    )
    workflow_parser.add_argument(
        "--sync-url",
        default=None,
        help="Model Cafe 服务地址；与 --sync-token-env 成对给才启用 outbox",
    )
    workflow_parser.add_argument(
        "--sync-token-env",
        default=None,
        metavar="<环境变量名>",
        help="放成员 token 的环境变量名（只给名字，令牌值从环境里读）",
    )
    workflow_parser.set_defaults(func=cmd_run)

    # ---- M5 控制面：command 子命令 ----------------------------------
    command_parser = sub.add_parser("command", help="控制面命令（提议、审批、状态、服务）")
    command_sub = command_parser.add_subparsers(dest="command_action")

    propose_parser = command_sub.add_parser("propose", help="提议一条命令")
    propose_parser.add_argument("--data-dir", required=True, help="平台数据目录")
    propose_parser.add_argument("--request", required=True, help="命令请求 JSON 文件")
    propose_parser.add_argument(
        "--actor-type", default="cli", help="请求人类型（默认 cli）"
    )
    propose_parser.add_argument(
        "--actor-id", default="cli", help="请求人 id（默认 cli）"
    )
    propose_parser.set_defaults(func=cmd_command)

    approve_parser = command_sub.add_parser("approve", help="人类批准一条命令")
    approve_parser.add_argument("--data-dir", required=True, help="平台数据目录")
    approve_parser.add_argument("--approval", required=True, help="审批 id")
    approve_parser.add_argument("--actor-id", required=True, help="批准人 id")
    approve_parser.set_defaults(func=cmd_command)

    reject_parser = command_sub.add_parser("reject", help="人类拒绝一条命令")
    reject_parser.add_argument("--data-dir", required=True, help="平台数据目录")
    reject_parser.add_argument("--approval", required=True, help="审批 id")
    reject_parser.add_argument("--actor-id", required=True, help="拒绝人 id")
    reject_parser.set_defaults(func=cmd_command)

    status_parser = command_sub.add_parser("status", help="查一条命令的状态")
    status_parser.add_argument("--data-dir", required=True, help="平台数据目录")
    status_parser.add_argument("--command", required=True, help="命令 id")
    status_parser.set_defaults(func=cmd_command)

    serve_parser = command_sub.add_parser("serve", help="起控制面 HTTP 服务（只绑 127.0.0.1）")
    serve_parser.add_argument("--data-dir", required=True, help="平台数据目录")
    serve_parser.add_argument(
        "--host", default="127.0.0.1", help="监听地址（只允许 127.0.0.1）"
    )
    serve_parser.add_argument("--port", type=int, default=61901, help="监听端口")
    serve_parser.set_defaults(func=cmd_command)

    # ---- M7：provider 子命令 ---------------------------------------
    provider_parser = sub.add_parser(
        "provider", help="provider 档案、四道闸、切换提议与用量统计"
    )
    provider_sub = provider_parser.add_subparsers(dest="provider_action")

    provider_list_parser = provider_sub.add_parser(
        "list", help="列每个 harness 下的 provider 与四道闸状态（纯读）"
    )
    provider_list_parser.add_argument(
        "--profiles", default=None, help="能力档案目录（默认 platform/profiles）"
    )
    provider_list_parser.set_defaults(func=cmd_provider)

    provider_gate_parser = provider_sub.add_parser(
        "gate", help="打印某个 provider 的四道闸判定与证据路径（纯读）"
    )
    provider_gate_parser.add_argument("harness", help="harness 名")
    provider_gate_parser.add_argument("provider", help="provider id")
    provider_gate_parser.add_argument(
        "--profiles", default=None, help="能力档案目录（默认 platform/profiles）"
    )
    provider_gate_parser.set_defaults(func=cmd_provider)

    provider_switch_parser = provider_sub.add_parser(
        "switch", help="生成改绑 diff 与提议（只提议，不落盘）"
    )
    provider_switch_parser.add_argument("--role", required=True, help="要换的角色名")
    provider_switch_parser.add_argument("--to", required=True, help="要换成的 provider id")
    provider_switch_parser.add_argument("--reason", required=True, help="切换原因")
    provider_switch_parser.add_argument(
        "--binding", default=None, help="本机绑定 platform.toml 的路径"
    )
    provider_switch_parser.add_argument(
        "--profiles", default=None, help="能力档案目录（默认 platform/profiles）"
    )
    provider_switch_parser.set_defaults(func=cmd_provider)

    provider_stats_parser = provider_sub.add_parser(
        "stats", help="按模型身份统计用量"
    )
    provider_stats_parser.add_argument(
        "--data-dir", default=None, help="平台数据目录（默认 ./.cafe）"
    )
    provider_stats_parser.set_defaults(func=cmd_provider)

    # ---- M8 分享：export / import ----------------------------------
    export_parser = sub.add_parser(
        "export", help="把工作流包导成分享包（不含绑定、密钥与绝对路径）"
    )
    export_parser.add_argument("package", help="工作流包目录")
    export_parser.add_argument(
        "out_positional",
        nargs="?",
        default=None,
        metavar="<目录>",
        help="输出目录（也可以用 --out 给）",
    )
    export_parser.add_argument("--out", default=None, help="输出目录")
    export_parser.add_argument(
        "--git",
        action="store_true",
        help="在输出目录里 git init、首次提交并打 tag v<版本>",
    )
    export_parser.add_argument(
        "--data-dir",
        default=None,
        help="平台数据目录（给了才落 share.exported 事件）",
    )
    export_parser.set_defaults(func=cmd_export)

    import_parser = sub.add_parser(
        "import", help="导入分享包并出体检报告（M8-T2 接管）"
    )
    import_parser.add_argument("package", help="分享包目录")
    import_parser.add_argument(
        "--json", action="store_true", help="输出 JSON 而不是文本"
    )
    import_parser.add_argument(
        "--profiles", default=None, help="能力档案目录（默认 platform/profiles）"
    )
    import_parser.add_argument(
        "--binding", default=None, help="本机绑定文件 platform.toml 的路径"
    )
    import_parser.set_defaults(func=cmd_import)

    # ---- M6：助手会话 ---------------------------------------------
    assistant_parser = sub.add_parser(
        "assistant", help="助手会话：配置只读工具、只提议不批准（M6-T4）"
    )
    assistant_sub = assistant_parser.add_subparsers(dest="assistant_action")

    ask_parser = assistant_sub.add_parser("ask", help="问助手一个问题")
    ask_parser.add_argument("question", help="要问的问题")
    ask_parser.add_argument("--data-dir", default=None, help="平台数据目录")
    ask_parser.add_argument("--binding", default=None, help="本机绑定 platform.toml 的路径")
    ask_parser.add_argument("--profiles", default=None, help="能力档案目录")
    ask_parser.add_argument("--json", action="store_true", help="输出 JSON")
    ask_parser.set_defaults(func=cmd_assistant)

    serve_parser = assistant_sub.add_parser("serve", help="常驻问答（从 stdin 逐行读问题）")
    serve_parser.add_argument("--data-dir", default=None, help="平台数据目录")
    serve_parser.add_argument("--binding", default=None, help="本机绑定 platform.toml 的路径")
    serve_parser.add_argument("--profiles", default=None, help="能力档案目录")
    serve_parser.add_argument("--json", action="store_true", help="每行输出 JSON")
    serve_parser.set_defaults(func=cmd_assistant)

    # ---- Workbench：可运行 / 可分享 / 可迁移 / 可编辑的协作工作台 ----
    workbench_parser = sub.add_parser(
        "workbench", help="起本地 Agent 协作工作台网页（工作流画布 + 运行时间线 + 审批）"
    )
    workbench_parser.add_argument("--workspace", default=None, help="工作区目录（默认 ./workbench_data）")
    workbench_parser.add_argument("--data-dir", default=None, help="平台数据目录（默认 <workspace>/data）")
    workbench_parser.add_argument("--profiles", default=None, help="能力档案目录（默认 <workspace>/profiles）")
    workbench_parser.add_argument("--host", default="127.0.0.1", help="监听地址（只允许 127.0.0.1）")
    workbench_parser.add_argument("--port", type=int, default=61903, help="监听端口（默认 61903）")
    workbench_parser.add_argument("--open", action="store_true", help="启动后自动打开浏览器")
    workbench_parser.set_defaults(func=cmd_workbench)

    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "command", None):
        parser.print_help()
        return 2
    try:
        return args.func(args)
    except PlatformError as exc:
        print(_dump({"ok": False, "error": exc.to_dict()}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
