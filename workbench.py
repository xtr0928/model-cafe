#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe · Workbench 一键启动器（默认端口 61903）。

    python3 workbench.py
    python3 workbench.py --port 61903 --open
    python3 workbench.py --workspace /path/to/workspace

等价于 python3 platform/cli.py workbench。默认只绑定 127.0.0.1。
"""

from __future__ import annotations

import sys
from pathlib import Path

if sys.version_info < (3, 11):
    sys.stderr.write(
        "Model Cafe · Workbench 需要 Python 3.11+（推荐 3.13；需要 tomllib）。"
        "当前版本：%s\n" % sys.version.split()[0]
    )
    raise SystemExit(2)

ROOT = Path(__file__).resolve().parent
PLATFORM = ROOT / "platform"
if str(PLATFORM) not in sys.path:
    sys.path.insert(0, str(PLATFORM))

from workbench.server import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
