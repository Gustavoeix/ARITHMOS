"""Bounded local compiler invocations. Only generated inputs are accepted by callers."""

import os
import signal
import subprocess
import sys
import tempfile
from pathlib import Path


from contextlib import contextmanager
from contextvars import ContextVar
from functools import wraps

_permission = ContextVar("arithmos_formalization", default=None)


@contextmanager
def _scope(mode):
    token = _permission.set(mode)
    try:
        yield
    finally:
        _permission.reset(token)


def compatibility():
    """Explicit opt-in to the archived 1.1 workflows, never set by packet data."""
    return _scope("legacy")


def enabled():
    return _permission.get() is not None


def formal_only(fn):
    @wraps(fn)
    def guarded(*args, **kw):
        if not enabled():
            raise ValueError(
                "AXIOMA locked: use final after audit or explicit --legacy"
            )
        return fn(*args, **kw)

    return guarded


def authorize(packet, anchor):
    from .discovery import audit
    from .hermes import unpack, encode, require

    s = unpack(packet)
    require(
        s["phase"] == "AUDITED" and encode(audit(packet, anchor)) == encode(packet),
        "final audit required",
    )
    return _scope("audited")


def limits():
    import resource

    for kind, value in [
        (resource.RLIMIT_CPU, 18),
        (resource.RLIMIT_FSIZE, 16 * 1024**2),
        (resource.RLIMIT_AS, 4 * 1024**3),
        (resource.RLIMIT_CORE, 0),
    ]:
        hard = resource.getrlimit(kind)[1]
        maximum = min(value, hard) if hard >= 0 else value
        resource.setrlimit(kind, (maximum, maximum))


def execute(binary, args, cwd, *, lean_path=None):
    if any(str(arg).endswith(".lean") for arg in args) and not enabled():
        raise ValueError("AXIOMA locked")
    kwargs = {}
    if sys.platform.startswith("linux"):
        kwargs["preexec_fn"] = limits
    env = {
        "PATH": os.defpath,
        "HOME": cwd,
        "TMPDIR": cwd,
        "openin_any": "p",
        "openout_any": "p",
    }
    if lean_path:
        env["LEAN_PATH"] = lean_path
    if os.name == "nt":
        env["SystemRoot"] = os.environ["SystemRoot"]
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        proc = subprocess.Popen(
            [str(Path(binary).absolute()), *args],
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=err,
            start_new_session=os.name == "posix",
            **kwargs,
        )
        try:
            proc.wait(timeout=20)
        except BaseException:
            if os.name == "posix":
                os.killpg(proc.pid, signal.SIGKILL)
            else:
                proc.kill()
            proc.wait()
            raise
        logs = []
        for stream in (out, err):
            if stream.tell() > 65536:
                raise ValueError("compiler output exceeded 64 KiB")
            stream.seek(0)
            logs.append(stream.read().decode(errors="replace"))
        if proc.returncode:
            raise ValueError(
                f"compiler failed ({proc.returncode}) " + " ".join(logs)[-400:]
            )
        return subprocess.CompletedProcess(proc.args, proc.returncode, *logs)
