#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""进程宿主：显式 cwd 与 env、参数数组启动、stdout/stderr 并发读、四类超时、
取消与进程组终止、退出码与信号记录。

按 M2 架构契约第 7 节实现，只用 Python 3.13 标准库：

- 子进程用 subprocess.Popen(start_new_session=True) 起，参数数组直接传，不拼 shell。
- stdout 与 stderr 各一个读线程，避免管道写满造成假死。
- stdout 按行读 JSON 帧；非 JSON 行算协议错误，不进 frames。
- 单帧超过 max_frame_bytes 视为协议错误，不解析。
- 进程退出后往 frames 队列放一个哨兵 SENTINEL，唤醒所有等待中的消费者。
- 四类超时分别计时：start_timeout / first_event_timeout / idle_timeout / total_timeout。
  ProcHost 只提供计时依据与退出信息（timeout_kind），不抛 PlatformError；
  调用方（Peer、AcpSession）据此转成 PlatformError(TIMEOUT)。
"""

import collections
import json
import os
import queue
import signal
import subprocess
import threading
import time
from dataclasses import dataclass


class _Sentinel:
    """frames 队列的结束哨兵类型。"""

    __slots__ = ()

    def __repr__(self) -> str:
        return "<host.SENTINEL>"

    def __bool__(self) -> bool:
        return False


#: 进程退出后放进 frames 队列的哨兵对象（唯一实例）。
SENTINEL = _Sentinel()
EOF_SENTINEL = SENTINEL

#: 协议错误行在 protocol_errors 里的最大长度。
PROTOCOL_ERROR_MAX_CHARS = 2000

#: stderr_tail 保留的行数。
STDERR_TAIL_LINES = 500


@dataclass(frozen=True)
class ProcExit:
    """进程退出信息。reason 取 exited / terminated / killed。"""

    code: int | None
    signal: str | None
    reason: str


class ProcHost:
    """托管一个 harness 子进程，读它的 stdout 帧与 stderr，管控超时与终止。"""

    def __init__(self, argv, *, cwd, env, start_timeout=30.0, first_event_timeout=30.0,
                 idle_timeout=120.0, total_timeout=900.0, max_frame_bytes=8 * 1024 * 1024,
                 on_frame=None, on_stderr=None):
        self.argv = list(argv)
        self.cwd = os.fspath(cwd)
        self.env = dict(env)
        self.start_timeout = float(start_timeout) if start_timeout else None
        self.first_event_timeout = float(first_event_timeout) if first_event_timeout else None
        self.idle_timeout = float(idle_timeout) if idle_timeout else None
        self.total_timeout = float(total_timeout) if total_timeout else None
        self.max_frame_bytes = int(max_frame_bytes)
        self.on_frame = on_frame
        self.on_stderr = on_stderr

        # 已解析的帧队列；非 JSON 行不进队列。进程退出后追加哨兵 SENTINEL。
        self.frames: queue.Queue = queue.Queue()
        # stdout 上的非 JSON 行，每行截断到 2000 字符。
        self.protocol_errors: list[str] = []
        # 最近 500 行 stderr。
        self.stderr_tail: collections.deque = collections.deque(maxlen=STDERR_TAIL_LINES)

        self.proc: subprocess.Popen | None = None
        self.pid: int | None = None
        self.exit: ProcExit | None = None

        # 计时依据（monotonic 秒）。
        self.started_at: float | None = None
        self.first_frame_at: float | None = None
        self.first_response_at: float | None = None
        self.last_activity_at: float | None = None
        # 超时种类：start_timeout / first_event_timeout / idle_timeout / total_timeout。
        self.timeout_kind: str | None = None
        self.timeout_detail: dict | None = None

        self._lock = threading.RLock()
        self._exit_event = threading.Event()
        self._sentinel_done = False
        self._terminate_requested = False
        self._pipes_closed = False
        self._stdout_thread: threading.Thread | None = None
        self._stderr_thread: threading.Thread | None = None
        self._wait_thread: threading.Thread | None = None
        self._watch_thread: threading.Thread | None = None

    # ------------------------------------------------------------------ 启动

    def start(self) -> None:
        """起子进程，并拉起读 stdout、读 stderr、等退出、盯超时四个线程。"""
        with self._lock:
            if self.proc is not None:
                raise RuntimeError("进程已经启动过了")
            self.proc = subprocess.Popen(
                self.argv,
                cwd=self.cwd,
                env=dict(self.env),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )
            self.pid = self.proc.pid
            self.started_at = time.monotonic()
            self.last_activity_at = self.started_at

        self._stdout_thread = threading.Thread(target=self._read_stdout, name="host-stdout", daemon=True)
        self._stderr_thread = threading.Thread(target=self._read_stderr, name="host-stderr", daemon=True)
        self._wait_thread = threading.Thread(target=self._wait_process, name="host-wait", daemon=True)
        self._watch_thread = threading.Thread(target=self._watch_timeouts, name="host-timeout", daemon=True)
        for th in (self._stdout_thread, self._stderr_thread, self._wait_thread, self._watch_thread):
            th.start()

    # ------------------------------------------------------------------ 发送

    def send(self, obj: dict) -> None:
        """写一行 JSON 并 flush。"""
        proc = self.proc
        if proc is None or proc.stdin is None:
            raise RuntimeError("进程还没启动")
        data = (json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8")
        with self._lock:
            proc.stdin.write(data)
            proc.stdin.flush()

    # ------------------------------------------------------------------ 读线程

    def _read_stdout(self) -> None:
        proc = self.proc
        try:
            stream = proc.stdout
            while True:
                raw = stream.readline()
                if not raw:
                    break
                self._handle_stdout_line(raw)
        except (ValueError, OSError):
            pass
        finally:
            self._maybe_sentinel()

    def _handle_stdout_line(self, raw: bytes) -> None:
        with self._lock:
            self.last_activity_at = time.monotonic()
        if len(raw) > self.max_frame_bytes:
            body = raw[: self.max_frame_bytes].decode("utf-8", "replace")
            self._record_protocol_error(
                "frame too large: %d bytes > max_frame_bytes=%d: %s"
                % (len(raw), self.max_frame_bytes, body)
            )
            return
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError:
            self._record_protocol_error(repr(raw))
            return
        text = text.strip()
        if not text:
            # 空行不算协议错误，直接忽略。
            return
        try:
            frame = json.loads(text)
        except ValueError:
            self._record_protocol_error(text)
            return
        if not isinstance(frame, dict):
            self._record_protocol_error(text)
            return
        now = time.monotonic()
        with self._lock:
            if self.first_frame_at is None:
                self.first_frame_at = now
            if "id" in frame and frame.get("method") is None:
                if self.first_response_at is None:
                    self.first_response_at = now
        self.frames.put(frame)
        if self.on_frame is not None:
            try:
                self.on_frame(frame)
            except Exception:
                pass

    def _record_protocol_error(self, text: str) -> None:
        with self._lock:
            self.protocol_errors.append(text[:PROTOCOL_ERROR_MAX_CHARS])

    def _read_stderr(self) -> None:
        proc = self.proc
        try:
            stream = proc.stderr
            while True:
                raw = stream.readline()
                if not raw:
                    break
                text = raw.decode("utf-8", "replace").rstrip("\r\n")
                with self._lock:
                    self.stderr_tail.append(text)
                if self.on_stderr is not None:
                    try:
                        self.on_stderr(text)
                    except Exception:
                        pass
        except (ValueError, OSError):
            pass

    # ------------------------------------------------------------------ 退出

    def _wait_process(self) -> None:
        proc = self.proc
        code = proc.wait()
        with self._lock:
            self.exit = self._build_exit(code)
        self._exit_event.set()
        # stdout 读完再放哨兵，保证哨兵是队列最后一条。
        th = self._stdout_thread
        if th is not None:
            th.join(timeout=2.0)
            if th.is_alive():
                try:
                    proc.stdout.close()
                except Exception:
                    pass
                th.join(timeout=1.0)
        err_thread = self._stderr_thread
        if err_thread is not None:
            err_thread.join(timeout=1.0)
        self._close_pipes()
        self._maybe_sentinel()

    def _build_exit(self, code: int | None) -> ProcExit:
        if code is None:
            reason = "terminated" if self._terminate_requested else "exited"
            return ProcExit(code=None, signal=None, reason=reason)
        if code < 0:
            signum = -code
            try:
                name = signal.Signals(signum).name
            except ValueError:
                name = "SIG%d" % signum
            reason = "terminated" if signum == int(signal.SIGTERM) else "killed"
            return ProcExit(code=None, signal=name, reason=reason)
        reason = "terminated" if self._terminate_requested else "exited"
        return ProcExit(code=code, signal=None, reason=reason)

    def _maybe_sentinel(self) -> None:
        with self._lock:
            if self._sentinel_done or self.exit is None:
                return
            self._sentinel_done = True
        self.frames.put(SENTINEL)

    @property
    def exited(self) -> bool:
        """进程是否已经退出。"""
        return self.exit is not None

    def wait_exit(self, timeout=None) -> ProcExit:
        """等进程退出并返回退出信息；超时抛内置 TimeoutError，由调用方转 PlatformError(TIMEOUT)。"""
        with self._lock:
            if self.exit is not None:
                return self.exit
        if not self._exit_event.wait(timeout):
            raise TimeoutError("等待进程退出超时：timeout=%r" % (timeout,))
        with self._lock:
            return self.exit

    # ------------------------------------------------------------------ 终止

    def _signal_group(self, sig: int) -> None:
        proc = self.proc
        if proc is None or proc.poll() is not None:
            return
        try:
            os.killpg(os.getpgid(proc.pid), sig)
        except (ProcessLookupError, PermissionError, OSError):
            try:
                proc.send_signal(sig)
            except (ProcessLookupError, OSError):
                pass

    def terminate(self, *, grace=5.0) -> ProcExit:
        """先 SIGTERM 整个进程组，超时后 SIGKILL。"""
        with self._lock:
            if self.exit is not None:
                return self.exit
            self._terminate_requested = True
        if self.proc is None:
            return ProcExit(code=None, signal=None, reason="terminated")
        self._signal_group(signal.SIGTERM)
        if self._exit_event.wait(timeout=grace):
            with self._lock:
                return self.exit
        self._signal_group(signal.SIGKILL)
        self._exit_event.wait(timeout=grace)
        with self._lock:
            if self.exit is not None:
                return self.exit
        return ProcExit(code=None, signal=None, reason="killed")

    def close(self) -> ProcExit:
        """幂等；没退出先 terminate。"""
        with self._lock:
            if self.exit is not None:
                self._close_pipes()
                return self.exit
        result = self.terminate()
        self._close_pipes()
        return result

    def _close_pipes(self) -> None:
        """收掉子进程的三个管道，避免文件描述符泄漏。"""
        with self._lock:
            if self._pipes_closed:
                return
            self._pipes_closed = True
            proc = self.proc
        if proc is None:
            return
        for stream in (proc.stdin, proc.stdout, proc.stderr):
            try:
                if stream is not None:
                    stream.close()
            except Exception:
                pass

    # ------------------------------------------------------------------ 超时

    def _watch_timeouts(self) -> None:
        while not self._exit_event.wait(0.2):
            try:
                self._check_timeouts()
            except Exception:
                pass

    def _check_timeouts(self) -> None:
        now = time.monotonic()
        with self._lock:
            if self.exit is not None or self.timeout_kind is not None:
                return
            started = self.started_at
            if started is None:
                return
            deadlines = []
            if self.first_frame_at is None:
                if self.start_timeout is not None:
                    deadlines.append((started + self.start_timeout, "start_timeout"))
            else:
                if self.first_response_at is None and self.first_event_timeout is not None:
                    deadlines.append(
                        (self.first_frame_at + self.first_event_timeout, "first_event_timeout")
                    )
                if self.idle_timeout is not None and self.last_activity_at is not None:
                    deadlines.append((self.last_activity_at + self.idle_timeout, "idle_timeout"))
            if self.total_timeout is not None:
                deadlines.append((started + self.total_timeout, "total_timeout"))
            expired = [(d, k) for (d, k) in deadlines if d <= now]
            if not expired:
                return
            deadline, kind = min(expired)
            self.timeout_kind = kind
            self.timeout_detail = {
                "kind": kind,
                "deadline": deadline,
                "elapsed": now - started,
            }
        # 超时后收掉整个进程组，别让进程继续跑。
        try:
            self.terminate(grace=2.0)
        except Exception:
            pass
