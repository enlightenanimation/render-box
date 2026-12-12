"""A ``work`` session's home as a cache (map part 5 #24): what a CPU sandbox installed or downloaded into its own
``/work/home`` (pip and npm caches, ``--user`` packages, fetched models) packed once the session goes quiet, so the
next session on the same world and image opens with it instead of rebuilding it.

The snapshot is a cache, never authority (the engine's stateless rule, as staging is). It holds ``home/`` and
nothing else: a work session commits every project file it changes to the world, so the project is the world's and a
snapshot never writes one (a restored project file could bring back a file another writer deleted). The world is
materialized as it is today whatever the snapshot holds.

``pack`` writes ``home/`` as a gzip tar by descriptor: a regular file is opened with ``O_NOFOLLOW`` and read to the
size its descriptor reports, a link is kept only when it points inside ``home/``, and a FIFO, socket or device is
left out (reading a FIFO would block the pack). It stops when ``stop`` is set (a call arrived: the tree may be
changing) and refuses past ``MAX_BYTES``. ``unpack`` checks every member before it writes any (``check``): a member
outside ``home/``, an absolute path, ``..``, a device, FIFO or other special file, or a symbolic or hard link that
points outside ``home/`` refuses the whole archive (``Refused``), and the session opens cold.
"""
from __future__ import annotations

import os
import posixpath
import shutil
import stat
import tarfile
import threading
from pathlib import Path
from typing import Callable

#: The one folder a snapshot holds, under ``/work``.
TOP = "home"
#: The largest home a snapshot keeps, in bytes of its files (the archive is smaller): past it no snapshot is taken.
MAX_BYTES = 2 * 2**30
#: How long a session is quiet after a call before its home is packed (or a third of its idle time, if shorter).
QUIET_S = 60
#: The longest the snapshot's upload may take; past it there is no snapshot, and nothing waits for it.
UPLOAD_S = 120


class Refused(Exception):
    """An archive (or a home) a snapshot does not take: the session opens cold, or takes no snapshot, and says why."""


def quiet_s(idle_s: float) -> float:
    return min(float(QUIET_S), max(1.0, idle_s / 3))


def _inside(name: str) -> bool:
    return name == TOP or name.startswith(TOP + "/")


def _normal(name: str) -> str | None:
    """The member's path as a relative POSIX path, or None when it is absolute or climbs out (``..``)."""
    if not name or name.startswith("/") or "\\" in name or "\x00" in name:
        return None
    parts = [part for part in name.split("/") if part not in ("", ".")]
    if not parts or ".." in parts:
        return None
    return "/".join(parts)


def _target(name: str, link: str) -> str | None:
    """Where a symbolic link at ``name`` points, as a path of the archive, or None when it is absolute or climbs out
    of the archive's top (the extraction's own ``data`` filter checks the real path again, where Python has it)."""
    if not link or link.startswith("/") or "\\" in link or "\x00" in link:
        return None
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(name), link))
    return None if resolved == ".." or resolved.startswith("../") or resolved.startswith("/") else resolved


def check(members: list[tarfile.TarInfo]) -> int:
    """The bytes the members' files hold, once every member is one a home may hold; else ``Refused``, naming it."""
    regular: set[str] = set()
    total = 0
    for member in members:
        name = _normal(member.name)
        if name is None or not _inside(name):
            raise Refused(f"member {member.name[:80]!r} is not under {TOP}/")
        if member.isdir():
            continue
        if member.isreg():
            total += member.size
            if total > MAX_BYTES:
                raise Refused(f"the archive's files pass {MAX_BYTES} bytes")
            regular.add(name)
            continue
        if member.issym():
            resolved = _target(name, member.linkname)
            if resolved is None or not _inside(resolved):
                raise Refused(f"link {name[:80]!r} points outside {TOP}/")
            continue
        if member.islnk():
            target = _normal(member.linkname)
            if target is None or not _inside(target) or target not in regular:
                raise Refused(f"hard link {name[:80]!r} points outside {TOP}/ or at no file before it")
            continue
        raise Refused(f"member {name[:80]!r} is a device, FIFO or other special file")
    return total


def unpack(archive: Path, work: Path) -> int:
    """``archive``'s ``home/`` in place of ``work/home`` (which must be empty), every member checked first; the bytes of
    its files. Nothing is written into ``work/home`` unless the whole archive unpacked: it is unpacked beside it and
    renamed in. ``Refused`` (or an ``OSError``/``tarfile.TarError``) leaves ``work/home`` as it was."""
    home = work / TOP
    landing = work / ".snapshot-restore"
    shutil.rmtree(landing, ignore_errors=True)
    try:
        with tarfile.open(archive, "r:gz") as tar:
            members = tar.getmembers()
            total = check(members)
            landing.mkdir(parents=True)
            extra = {"filter": "data"} if hasattr(tarfile, "data_filter") else {}
            tar.extractall(landing, members=members, **extra)
        unpacked = landing / TOP
        if not unpacked.is_dir():
            unpacked.mkdir()
        if home.exists():
            if any(home.iterdir()):
                raise Refused(f"{home} is not empty")
            home.rmdir()
        os.replace(unpacked, home)
        return total
    except tarfile.TarError as error:
        raise Refused(f"the archive is not a gzip tar: {error}"[:200]) from None
    finally:
        shutil.rmtree(landing, ignore_errors=True)


def pack(work: Path, dest: Path, stop: threading.Event) -> int | None:
    """``work/home`` as a gzip tar at ``dest``; the bytes of its files, or None when ``stop`` was set while packing
    (``dest`` is then removed). ``Refused`` past ``MAX_BYTES``; an entry that changes while it is read is an
    ``OSError`` or ``tarfile.TarError`` the caller takes as no snapshot."""
    home = work / TOP
    total = 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(dest, "w:gz", compresslevel=1) as tar:
            for base, dirs, names, dir_fd in os.fwalk(home, follow_symlinks=False):
                if stop.is_set():
                    raise _Stopped
                rel = Path(base).relative_to(work).as_posix()
                folder = tar.tarinfo(rel)
                folder.type, folder.mode = tarfile.DIRTYPE, 0o755
                tar.addfile(folder)
                dirs.sort()
                for name in sorted(names):
                    if stop.is_set():
                        raise _Stopped
                    total += _add(tar, f"{rel}/{name}", name, dir_fd)
                    if total > MAX_BYTES:
                        raise Refused(f"home holds more than {MAX_BYTES} bytes")
        return total
    except _Stopped:
        dest.unlink(missing_ok=True)
        return None
    except BaseException:
        dest.unlink(missing_ok=True)
        raise


class _Stopped(Exception):
    pass


def _add(tar: tarfile.TarFile, arcname: str, name: str, dir_fd: int) -> int:
    found = os.stat(name, dir_fd=dir_fd, follow_symlinks=False)
    info = tar.tarinfo(arcname)
    info.mtime = int(found.st_mtime)
    info.mode = stat.S_IMODE(found.st_mode) & 0o755
    if stat.S_ISLNK(found.st_mode):
        target = os.readlink(name, dir_fd=dir_fd)
        resolved = _target(arcname, target)
        if resolved is None or not _inside(resolved):
            return 0   # a link out of home is never kept: the restore would refuse the archive for it
        info.type, info.linkname = tarfile.SYMTYPE, target
        tar.addfile(info)
        return 0
    if not stat.S_ISREG(found.st_mode):
        return 0   # a FIFO, socket or device: never read, never kept
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0), dir_fd=dir_fd)
    with os.fdopen(fd, "rb") as stream:
        held = os.fstat(stream.fileno())
        if not stat.S_ISREG(held.st_mode):
            return 0
        info.size = held.st_size
        tar.addfile(info, stream)
    return info.size


def bounded(work_fn: Callable[[], None], timeout_s: float) -> str | None:
    """``work_fn`` on its own daemon thread; None when it returned within ``timeout_s``, else why not (its error, or
    that it was still running at the time). Nobody waits longer, and a late finish is never reported."""
    outcome: list[str | None] = []

    def run() -> None:
        try:
            work_fn()
            outcome.append(None)
        except Exception as error:  # noqa: BLE001 - any failure is "no snapshot"; the caller logs it
            outcome.append(f"{type(error).__name__}: {error}"[:200])
    thread = threading.Thread(target=run, name="snapshot-upload", daemon=True)
    thread.start()
    thread.join(timeout_s)
    return outcome[0] if outcome else f"still running after {timeout_s:.0f} s"
