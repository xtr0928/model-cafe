#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""进程宿主与 JSON-RPC 对端（M2 T3）。

只导出本包内的东西，别处用下面的方式导入：

    import sys, os
    sys.path.insert(0, os.path.join(ROOT, "platform"))
    from host.proc import ProcHost, ProcExit
    from host.jsonrpc import Peer

注意：工作区里的 platform 目录和标准库的 platform 模块同名，
必须把 platform 目录本身放进 sys.path，不能 import platform.host。
"""

from .proc import EOF_SENTINEL, SENTINEL, ProcExit, ProcHost
from .jsonrpc import ErrorCategory, Peer, PlatformError, classify_error

__all__ = [
    "ProcExit",
    "ProcHost",
    "SENTINEL",
    "EOF_SENTINEL",
    "Peer",
    "PlatformError",
    "ErrorCategory",
    "classify_error",
]
