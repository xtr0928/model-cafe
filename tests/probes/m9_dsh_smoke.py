#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 DSH 真实冒烟（用终端卡私密注入的 DEEPSEEK_API_KEY）。

只读一轮：dsh --profile headless --json --permission-mode read-only "只回答两个字：可用"
不打印密钥（只打印是否设置）；输出里的 sk- 样式串会被替换成 ***。
证据落 tests/probes/logs/m9/dsh-real-smoke.json（不含密钥）。
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "platform"))

SECRET_RE = re.compile(r"sk-[A-Za-z0-9_\-]{8,}")


def scrub(text):
    if not isinstance(text, str):
        return text
    return SECRET_RE.sub("***", text)


def main():
    from core.secrets import apply_secrets_to_env, key_source_label, resolve_secret
    value, source = resolve_secret("DEEPSEEK_API_KEY")
    key_set = bool(value)
    out = {"ok": False, "key_present": key_set, "key_source": source,
           "key_source_label": key_source_label(source) if source else None}
    if not key_set:
        out["error"] = ("DEEPSEEK_API_KEY 没设置：进程环境、专用密钥文件与 MiniMax Code 配置里都没找到")
        print(json.dumps(out, ensure_ascii=False))
        return 1
    env, _sources = apply_secrets_to_env(["DEEPSEEK_API_KEY"])
    from host.dsh import DshSession
    session = DshSession(
        harness="dsh", argv=["dsh"], cwd=str(ROOT),
        env=env, events=None, run_id="dsh-smoke", stage_id=None,
        attempt_id="att_dsh_smoke", agent_id=None, mcp_servers=[],
        mode="readonly", timeouts={"prompt": 120.0},
    )
    try:
        session.start()
        turn = session.prompt("只回答两个字：可用")
        out["ok"] = turn.status == "completed"
        out["status"] = turn.status
        out["answer"] = scrub((turn.text or "")[:200])
        if turn.error:
            out["error"] = scrub(json.dumps(turn.error, ensure_ascii=False)[:300])
    except Exception as exc:  # noqa: BLE001
        out["error"] = scrub(type(exc).__name__ + ": " + str(exc))[:300]
    finally:
        try:
            session.close()
        except Exception:
            pass
    try:
        log_dir = ROOT / "tests" / "probes" / "logs" / "m9"
        log_dir.mkdir(parents=True, exist_ok=True)
        (log_dir / "dsh-real-smoke.json").write_text(
            json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except Exception:
        pass
    print(json.dumps(out, ensure_ascii=False))
    return 0 if out.get("ok") else 1


if __name__ == "__main__":
    sys.exit(main())
