#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Model Cafe HTTP 传输（契约第 8.3 节）。

只用标准库：urllib.request、json。零依赖。

错误口径：
- socket.timeout / TimeoutError → TransportTimeout；
- URLError 且 reason 是 timeout → TransportTimeout；
- 其它网络错误（连接被拒、连接重置等）→ TransportError；
- HTTP 4xx/5xx → TransportError，带状态码与响应体摘要。

token 只出现在请求体里。任何异常消息、异常附带字段都不含 token。
TransportTimeout 是 TransportError 的子类，调用方要用 except TransportError
兜住时不会漏掉超时。
"""

from __future__ import annotations

import json
import socket
import urllib.error
import urllib.parse
import urllib.request

# 异常里带的响应体最多留这么多字符，避免刷屏。
MAX_ERROR_BODY = 2000
REDACTED = "***"


class TransportError(Exception):
    """传输层错误。

    status：HTTP 状态码；纯网络错误没有状态码（None）。
    body：服务端响应体摘要（截断过，且已把 token 换成 ***）。
    """

    def __init__(self, message, *, status=None, body=None):
        self.status = status
        self.body = body
        super().__init__(message)


class TransportTimeout(TransportError):
    """超时。单独一个类是为了让调用方能区分「超时」和「其它网络错误」。"""


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    """禁止自动跟随重定向：token 在请求体里，不能被 307/308 带去别的主机。"""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: D401
        return None


_OPENER = urllib.request.build_opener(_NoRedirectHandler())


class HttpTransport:
    """Model Cafe 的 HTTP 客户端。

    只用标准库 urllib.request。构造参数固定：base_url、token、timeout。
    """

    def __init__(self, base_url, token, *, timeout=10.0):
        self.base_url = str(base_url).rstrip("/")
        parsed = urllib.parse.urlparse(self.base_url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            raise ValueError("base_url 必须是 http:// 或 https:// 地址")
        self._token = token
        self.timeout = float(timeout)

    # ---------- 内部 ----------

    def _url(self, path):
        text = str(path)
        if not text.startswith("/"):
            text = "/" + text
        return self.base_url + text

    def _safe_text(self, raw):
        """把响应体转成可放进异常的文本：截断，并把 token 换成 ***。"""
        if isinstance(raw, (bytes, bytearray)):
            text = bytes(raw).decode("utf-8", "replace")
        else:
            text = str(raw)
        if self._token:
            text = text.replace(str(self._token), REDACTED)
        if len(text) > MAX_ERROR_BODY:
            text = text[:MAX_ERROR_BODY] + "…"
        return text

    # ---------- 对外 ----------

    def post(self, path, body):
        """POST 一个 JSON 对象，返回解析后的 JSON 对象。

        body 里可以自带 token；这里统一再写一次 token 字段（同一个值）。
        成功返回 dict；失败抛 TransportTimeout 或 TransportError。
        """
        payload = dict(body) if isinstance(body, dict) else {"body": body}
        payload["token"] = self._token
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            self._url(path),
            data=data,
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )

        try:
            with _OPENER.open(request, timeout=self.timeout) as response:
                raw = response.read()
        except urllib.error.HTTPError as exc:
            # 4xx/5xx：带状态码与响应体摘要。
            raise TransportError(
                "HTTP %d：%s" % (exc.code, path),
                status=exc.code,
                body=self._safe_text(exc.read()),
            ) from None
        except socket.timeout:
            # socket.timeout 在新 Python 里就是 TimeoutError。
            raise TransportTimeout("请求超时：%s" % path) from None
        except urllib.error.URLError as exc:
            reason = getattr(exc, "reason", None)
            if isinstance(reason, (socket.timeout, TimeoutError)):
                raise TransportTimeout("请求超时：%s" % path) from None
            raise TransportError(
                "网络错误：%s（%s）" % (path, type(reason).__name__)
            ) from None
        except TimeoutError:
            raise TransportTimeout("请求超时：%s" % path) from None
        except OSError as exc:
            raise TransportError(
                "网络错误：%s（%s）" % (path, type(exc).__name__)
            ) from None

        text = raw.decode("utf-8", "replace")
        try:
            parsed = json.loads(text)
        except ValueError:
            raise TransportError("响应不是合法 JSON：%s" % path) from None
        if not isinstance(parsed, dict):
            raise TransportError("响应不是 JSON 对象：%s" % path) from None
        return parsed
