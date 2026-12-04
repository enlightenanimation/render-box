"""The process and file calls the local tier and the worker share, one each for POSIX (Linux, macOS) and Windows.

The engine starts every call as a process group of its own and ends a call by ending that whole group; a worker ends
its op the same way. POSIX has process groups and signals; Windows has neither ``killpg`` nor ``SIGKILL``, so a call
there starts in a new process group and ends with ``taskkill /T`` (the tree), ``/F`` when hard. Standard library only:
the worker imports it beside ``protocol``.

Public API: ``WINDOWS``; ``detached()`` (the ``Popen`` keywords that start a group of its own); ``kill_tree(pid, *,
hard)``; ``wait_exited(process, timeout)`` (an exit waited for, the process left unreaped where the host allows);
``alive(pid)``; ``lock(file)`` (an exclusive lock held until the file closes); ``host_gib()``;
``children_cpu_s()`` (None where the host does not count it); ``KILLED_CODES`` (the exit codes of a process ended by
``kill_tree(..., hard=True)``).
"""
from __future__ import annotations

import os
import signal
import subprocess
import sys
import time
from typing import IO, Any

WINDOWS = sys.platform == "win32"
#: Exit codes of a process ``kill_tree(..., hard=True)`` ended: ``-SIGKILL`` from ``Popen``, ``128 + SIGKILL`` through a
#: runner. ``taskkill /F`` leaves exit code 1, which says nothing, so Windows names none.
KILLED_CODES: frozenset[int] = frozenset() if WINDOWS else frozenset({-signal.SIGKILL, 128 + signal.SIGKILL})


def detached() -> dict[str, Any]:
    """``Popen`` keywords that start the child as a process group of its own, which outlives the engine."""
    if WINDOWS:
        return {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW}
    return {"start_new_session": True}


def kill_tree(pid: int, *, hard: bool) -> None:
    """End process ``pid`` and everything it started: SIGTERM (or SIGKILL when ``hard``) to its group on POSIX,
    ``taskkill /T`` (``/F`` when ``hard``) on Windows. A process already gone is no error."""
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", *(["/F"] if hard else [])], stdin=subprocess.DEVNULL,
                       capture_output=True, check=False)
        return
    try:
        os.killpg(pid, signal.SIGKILL if hard else signal.SIGTERM)
    except (ProcessLookupError, PermissionError):
        pass


def wait_exited(process: subprocess.Popen, timeout: float) -> None:
    """Return once ``process`` has exited, without reaping it where the host can (``waitid`` with ``WNOWAIT``: Linux),
    so its pid, which is its group's id, stays taken until the caller has killed that group (``kill_tree``) and reaps
    it (``Popen.wait``). Elsewhere (macOS, Windows) it waits as ``Popen.wait`` does. ``subprocess.TimeoutExpired``
    after ``timeout`` seconds."""
    flags = ("waitid", "P_PID", "WEXITED", "WNOWAIT", "WNOHANG")
    if WINDOWS or not all(hasattr(os, name) for name in flags):
        process.wait(timeout=timeout)
        return
    end, delay = time.monotonic() + timeout, 0.0005
    while True:
        try:
            if os.waitid(os.P_PID, process.pid, os.WEXITED | os.WNOWAIT | os.WNOHANG) is not None:
                return
        except ChildProcessError:   # reaped already
            return
        left = end - time.monotonic()
        if left <= 0:
            raise subprocess.TimeoutExpired(process.args, timeout)
        delay = min(delay * 2, left, 0.01)   # at most 10 ms between an op's exit and the driver seeing it
        time.sleep(delay)


def alive(pid: int) -> bool:
    """Whether process ``pid`` still runs; a child of this process that ended is reaped. On Windows ``os.kill(pid, 0)``
    would end the process, so the answer comes from ``OpenProcess`` and its exit code."""
    if WINDOWS:
        import ctypes  # noqa: PLC0415

        kernel = ctypes.windll.kernel32
        handle = kernel.OpenProcess(0x1000, False, pid)   # PROCESS_QUERY_LIMITED_INFORMATION
        if not handle:
            return False
        try:
            code = ctypes.c_ulong()
            return bool(kernel.GetExitCodeProcess(handle, ctypes.byref(code))) and code.value == 259   # STILL_ACTIVE
        finally:
            kernel.CloseHandle(handle)
    try:
        done, _ = os.waitpid(pid, os.WNOHANG)
        if done == pid:
            return False
    except ChildProcessError:
        pass
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def lock(file: IO[Any]) -> None:
    """An exclusive lock on the open ``file``, waited for, held until the file closes."""
    if WINDOWS:
        import msvcrt  # noqa: PLC0415

        file.seek(0)
        while True:
            try:
                msvcrt.locking(file.fileno(), msvcrt.LK_LOCK, 1)
                return
            except OSError:   # LK_LOCK gives up after ten seconds; a lock is waited for as long as it is held
                continue
    import fcntl  # noqa: PLC0415

    fcntl.flock(file, fcntl.LOCK_EX)


def host_gib() -> int:
    """The host's memory in whole GiB; 0 when it cannot be read."""
    if WINDOWS:
        import ctypes  # noqa: PLC0415

        class Status(ctypes.Structure):
            _fields_ = [("length", ctypes.c_ulong), ("load", ctypes.c_ulong), ("total", ctypes.c_ulonglong),
                        ("free", ctypes.c_ulonglong), ("page_total", ctypes.c_ulonglong),
                        ("page_free", ctypes.c_ulonglong), ("virtual_total", ctypes.c_ulonglong),
                        ("virtual_free", ctypes.c_ulonglong), ("extended", ctypes.c_ulonglong)]

        status = Status(length=ctypes.sizeof(Status))
        return int(status.total // 2 ** 30) if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)) else 0
    try:
        return int(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") // 2 ** 30)
    except (ValueError, OSError):
        return 0


def children_cpu_s() -> float | None:
    """The CPU seconds (user and system) this process's ended children used; None on Windows, which does not count
    them."""
    if WINDOWS:
        return None
    import resource  # noqa: PLC0415

    usage = resource.getrusage(resource.RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime
