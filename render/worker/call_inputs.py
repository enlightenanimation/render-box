"""What the CPU and media command builders read from a worker call, in one place.

Every FFmpeg argv a CPU builder makes passes through ``guard_inputs``: ``-protocol_whitelist file,pipe`` before each
``-i``, so an input that names another protocol (an HLS playlist pointing at ``http``, a ``concat`` list naming
``tcp``) opens nothing beyond the worker's own files, egress policy or not (design v8 section 5, gate G1).

A builder receives the worker's call (``protocol`` ``render.worker_call.v2``) and reads four things from it:
``params``, the names of its inputs (each input's ``name``, its path in the worker's tree, as ``render.call.v2``
names it), the number of output slots (every slot but the last, which is the log's) and, through ``tool``, the path of
each program it runs, from the record of the image or host the call runs on (``protocol.carried(call)["tools"]``:
the recipe's layout in the image, what ``render setup`` found on a native host). Standard library only: the
GPU node imports this beside ``ops_media``.
"""
from __future__ import annotations

from typing import Any

from ..protocol import RenderRefusal, carried


def input_names(call: Any) -> set[str]:
    """The paths the call's inputs sit at in the worker's tree."""
    return {item["name"] for item in call.inputs}


def output_room(call: Any) -> int:
    """How many output files the call may write: its slots less the log's."""
    return len(call.slots) - 1


#: The one FFmpeg input rule: local files and pipes only. ``tool_run.py`` runs isolated and keeps its own copy.
PROTOCOL_WHITELIST = ("-protocol_whitelist", "file,pipe")


def guard_inputs(argv: list[str]) -> list[str]:
    """``argv`` with ``PROTOCOL_WHITELIST`` before every ``-i``: the option is per input in FFmpeg, so one copy at the
    front would guard only the first input."""
    guarded: list[str] = []
    for k, token in enumerate(argv):
        if token == "-i" and k > 0:
            guarded += PROTOCOL_WHITELIST
        guarded.append(token)
    return guarded


def refuse(message: str, code: str = "OP_NOT_ALLOWED") -> RenderRefusal:
    return RenderRefusal(code, message, 403)


def refuse_overwrite(call: Any, *outputs: str) -> None:
    """Refused by name when one of the files a tool writes in place (FFmpeg's ``-y``, ``-o``, a positional output) is
    also one of the call's inputs. An input is a hard link to the worker's store, read-only to the op: the tool
    would fail on it, or, where nothing makes it read-only, rewrite the bytes the store holds under that sha256."""
    named = sorted(input_names(call) & set(outputs))
    if named:
        raise refuse(f"{named[0]} is one of the call's inputs and the file this op writes: name the input another way")


def tool(call: Any, name: str) -> str:
    """The path of the program or folder ``name`` (``protocol.IMAGE_TOOLS``'s names) where the call runs; a host whose
    record lacks it refuses the call ``NOT_IN_IMAGE``, naming the step that adds it."""
    path = carried(call)["tools"].get(name)
    if not path:
        raise refuse(f"this engine has no {name}: run \"render setup\" where it runs to find or fetch it", "NOT_IN_IMAGE")
    return path


def one_input(call: Any, key: str, *, required: bool = True) -> str | None:
    """``params[key]`` when it names one of the call's inputs; a value that does not is refused by name."""
    value = call.params.get(key)
    if value is None and not required:
        return None
    if not isinstance(value, str) or value.startswith("-") or value not in input_names(call):
        raise refuse(f"params.{key} is one of the call's inputs")
    return value
