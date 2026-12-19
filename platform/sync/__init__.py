#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe 同步层：outbox 与传输（契约第 8 节）。

导入约定：platform/ 进 sys.path 之后用 `from sync.outbox import Outbox` 这样的路径。
"""

from .outbox import Outbox
from .transport import HttpTransport, TransportError, TransportTimeout

__all__ = [
    "Outbox",
    "HttpTransport",
    "TransportError",
    "TransportTimeout",
]
