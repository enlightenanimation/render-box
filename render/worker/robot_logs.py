"""Robot logs and outside datasets: ``log.read``, ``log.write`` and ``dataset.read``.

``log.read`` (``read``) turns a recorded robot log into one table of numbers a topic: an MCAP file (messages encoded
as ``json``, ``ros1msg`` or ``ros2msg``; chunks stored plain, or zstd and lz4 when those modules are present), a
ROS 1 bag (format 2.0; chunks plain or bz2) or a PX4 ULog. Each message is decoded from the definition the file
itself carries; numeric fields are flattened by their dotted names (``pose.position.x``, ``position[3]``) and text
fields are listed as dropped. Writes ``out/series/<topic>.csv`` (``t`` in seconds of log time, then the fields),
``out/topics.json`` (each topic's type, encoding, message count, first and last time, mean rate, fields, dropped)
and ``out/report.json``.

``log.write`` (``write``) writes the record of a batch of episodes (``rollouts.npz`` as ``env.rollout``,
``demo.generate`` and ``dataset.read`` save it) as an MCAP log, one JSON message per control step on one channel
per array (``/episode/actions`` ...), log time ``(step + episode offset) / hz``; or as an HDF5 file of the arrays
(h5py, where it runs). ``log.read`` reads the MCAP back.

``dataset.read`` (``dataset``) reads an outside demonstration dataset into that same record form, so
``policy.train`` clones it and ``env.rollout`` replays it: LeRobot (a ``.zip`` of the dataset folder,
``meta/info.json`` and the Parquet episode tables), robomimic, Minari and D4RL (HDF5 files), or a record ``.npz``.
Low-dimensional observation keys are joined side by side in a stated order; image and video keys are named in
``skipped`` and never read. RLDS's own TFRecord form needs TensorFlow Datasets and is refused by name.

Numbers only: nothing here invents a missing reward, success or time. h5py and pyarrow are needed only by the
HDF5 and Parquet paths; the rest is the standard library and NumPy."""
from __future__ import annotations

import bz2
import csv
import hashlib
import io
import json
import re
import struct
import zipfile
from collections.abc import Mapping
from pathlib import Path
from typing import Any

KIND_LOG = "render.log_read.v1"
KIND_WRITE = "render.log_write.v1"
KIND_DATASET = "render.dataset_read.v1"
MESSAGES_MAX = 2_000_000
EPISODES_MAX = 10_000
MCAP_MAGIC = b"\x89MCAP0\r\n"
BAG_MAGIC = b"#ROSBAG V2.0\n"
ULOG_MAGIC = b"ULog\x01\x12\x35"
READ_PARAMS = {"log", "topics", "max_messages"}
WRITE_PARAMS = {"record", "form", "hz"}
DATASET_PARAMS = {"dataset", "form", "obs_keys", "action_key", "max_episodes"}


class Absent(Exception):
    """The image lacks a module this path needs."""


class Refusal(Exception):
    """The call cannot be run as asked."""


class Failure(Exception):
    """The input gave no answer worth using."""


def _np() -> Any:
    import numpy  # noqa: PLC0415

    return numpy


def _unknown(params: Mapping[str, Any], allowed: set[str], op: str) -> None:
    extra = sorted(set(params) - allowed)
    if extra:
        raise Refusal(f"params.{extra[0]} is not one of {op}'s")


# --- message definitions (ROS 1 msg, ROS 2 msg) ---------------------------------------------------------------

PRIMS = {"bool": ("?", 1), "int8": ("b", 1), "uint8": ("B", 1), "byte": ("B", 1), "char": ("B", 1),
         "int16": ("h", 2), "uint16": ("H", 2), "int32": ("i", 4), "uint32": ("I", 4), "int64": ("q", 8),
         "uint64": ("Q", 8), "float32": ("f", 4), "float64": ("d", 8)}
SEPARATOR = re.compile(r"^={10,}\s*$", re.M)


def definitions(text: str, main: str) -> dict[str, list[tuple[str, str, int | None]]]:
    """``{type: [(field type, name, array length: None scalar, -1 variable, n fixed)]}`` from a concatenated msg
    definition: the main type first, then ``MSG: pkg/Type`` blocks. Constants and comments are dropped."""
    out: dict[str, list[tuple[str, str, int | None]]] = {}
    for index, block in enumerate(SEPARATOR.split(text)):
        lines = block.strip().splitlines()
        name = main
        if index:
            if not lines or not lines[0].startswith("MSG:"):
                continue
            name, lines = lines[0][4:].strip(), lines[1:]
        fields = []
        for raw in lines:
            line = raw.split("#", 1)[0].strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2 or "=" in parts[1] or (len(parts) > 2 and parts[2].startswith("=")):
                continue                                  # a constant (``uint8 OK=0``, ``int32 X = 1``)
            kind, field = parts[0], parts[1]
            size: int | None = None
            match = re.fullmatch(r"(.+)\[(<=)?(\d*)\]", kind)
            if match:
                kind = match.group(1)
                size = -1 if match.group(2) or not match.group(3) else int(match.group(3))
            kind = re.sub(r"<=\d+$", "", kind)          # a bounded string is a string
            fields.append((kind, field, size))
        out[name] = fields
    return out


def _resolve(kind: str, parent: str, defs: Mapping[str, Any]) -> str:
    if kind in defs:
        return kind
    if kind == "Header":
        for candidate in ("std_msgs/Header", "std_msgs/msg/Header"):
            if candidate in defs:
                return candidate
    package = parent.split("/")[0]
    for candidate in (f"{package}/{kind}", f"{package}/msg/{kind}"):
        if candidate in defs:
            return candidate
    tail = [name for name in defs if name.split("/")[-1] == kind.split("/")[-1]]
    if len(tail) == 1:
        return tail[0]
    raise Failure(f"type {kind} (in {parent}) is not defined in the log's own definition")


class Reader:
    """Decodes one message: ROS 1 (packed, little endian) or ROS 2 CDR (aligned, after its 4-byte header)."""

    def __init__(self, data: bytes, cdr: bool) -> None:
        self.cdr = cdr
        if cdr:
            if len(data) < 4:
                raise Failure("a CDR message shorter than its header")
            if data[1] not in (0, 1):
                raise Failure(f"CDR representation {data[1]} is not plain CDR")
            self.endian = "<" if data[1] == 1 else ">"
            self.data, self.at = data[4:], 0
        else:
            self.endian, self.data, self.at = "<", data, 0

    def _align(self, size: int) -> None:
        if self.cdr and size > 1:
            self.at += (-self.at) % size

    def prim(self, code: str, size: int) -> Any:
        self._align(size)
        value = struct.unpack_from(self.endian + code, self.data, self.at)[0]
        self.at += size
        return value

    def count(self) -> int:
        return int(self.prim("I", 4))

    def string(self) -> str:
        n = self.count()
        raw = self.data[self.at:self.at + n]
        self.at += n
        return raw.rstrip(b"\0").decode("utf-8", "replace")

    def value(self, kind: str, parent: str, defs: Mapping[str, Any]) -> Any:
        if kind in PRIMS:
            code, size = PRIMS[kind]
            return self.prim(code, size)
        if kind in ("string", "wstring"):
            return self.string()
        if kind in ("time", "duration"):           # ROS 1: two 32-bit numbers
            sec = self.prim("I" if kind == "time" else "i", 4)
            return sec + self.prim("I" if kind == "time" else "i", 4) * 1e-9
        name = _resolve(kind, parent, defs)
        return {field: self.field(sub, field, size, name, defs) for sub, field, size in defs[name]}

    def field(self, kind: str, name: str, size: int | None, parent: str, defs: Mapping[str, Any]) -> Any:
        if size is None:
            return self.value(kind, parent, defs)
        n = self.count() if size < 0 else size
        if kind in ("uint8", "byte", "char") and not self.cdr:
            raw = self.data[self.at:self.at + n]
            self.at += n
            return list(raw)
        return [self.value(kind, parent, defs) for _ in range(n)]


def flatten(value: Any, prefix: str, numbers: dict[str, float], dropped: set[str]) -> None:
    """Numeric leaves by dotted name; text leaves are named in ``dropped``."""
    if isinstance(value, Mapping):
        for key, sub in value.items():
            flatten(sub, f"{prefix}.{key}" if prefix else str(key), numbers, dropped)
    elif isinstance(value, (list, tuple)):
        for k, sub in enumerate(value):
            flatten(sub, f"{prefix}[{k}]", numbers, dropped)
    elif isinstance(value, bool):
        numbers[prefix] = float(value)
    elif isinstance(value, (int, float)):
        numbers[prefix] = float(value)
    elif value is not None:
        dropped.add(prefix)


class Topics:
    """Decoded messages gathered by topic: ``add(topic, t, numbers)``."""

    def __init__(self, wanted: list[str] | None, limit: int) -> None:
        self.wanted, self.limit, self.count = set(wanted) if wanted else None, limit, 0
        self.meta: dict[str, dict[str, Any]] = {}
        self.rows: dict[str, list[tuple[float, dict[str, float]]]] = {}

    def wants(self, topic: str) -> bool:
        return self.wanted is None or topic in self.wanted

    def declare(self, topic: str, kind: str, encoding: str) -> None:
        if self.wants(topic):
            self.meta.setdefault(topic, {"type": kind, "encoding": encoding, "dropped": set()})
            self.rows.setdefault(topic, [])

    def add(self, topic: str, t: float, value: Any) -> None:
        if not self.wants(topic):
            return
        self.count += 1
        if self.count > self.limit:
            raise Refusal(f"the log holds more than {self.limit:,} messages on the asked topics: name params.topics "
                          "or raise params.max_messages")
        numbers: dict[str, float] = {}
        flatten(value, "", numbers, self.meta[topic]["dropped"])
        self.rows[topic].append((t, numbers))


# --- MCAP ----------------------------------------------------------------------------------------------------

def _decompress(kind: str, data: bytes, size: int) -> bytes:
    if kind == "":
        return data
    if kind == "zstd":
        try:
            import zstandard  # noqa: PLC0415
        except ImportError:
            raise Absent("an MCAP chunk compressed with zstd needs the zstandard module, which this image lacks") from None
        return zstandard.ZstdDecompressor().decompress(data, max_output_size=size)
    if kind == "lz4":
        try:
            import lz4.frame  # noqa: PLC0415
        except ImportError:
            raise Absent("an MCAP chunk compressed with lz4 needs the lz4 module, which this image lacks") from None
        return lz4.frame.decompress(data)
    raise Failure(f"MCAP chunk compression {kind!r} is not zstd, lz4 or none")


class _Buf:
    def __init__(self, data: bytes) -> None:
        self.data, self.at = data, 0

    def take(self, code: str) -> Any:
        value = struct.unpack_from("<" + code, self.data, self.at)[0]
        self.at += struct.calcsize("<" + code)
        return value

    def raw(self, n: int) -> bytes:
        out = self.data[self.at:self.at + n]
        self.at += n
        return out

    def string(self) -> str:
        return self.raw(self.take("I")).decode("utf-8", "replace")

    def bytes32(self) -> bytes:
        return self.raw(self.take("I"))


def read_mcap(data: bytes, topics: Topics) -> dict[str, Any]:
    """Every message of an MCAP file into ``topics``; returns the header's profile and library."""
    if not data.startswith(MCAP_MAGIC):
        raise Failure("not an MCAP file: the magic bytes are absent")
    schemas: dict[int, tuple[str, str, bytes]] = {}
    channels: dict[int, tuple[str, int, str]] = {}
    decoders: dict[int, Any] = {}
    header: dict[str, Any] = {}

    def decoder(channel: int) -> Any:
        if channel not in decoders:
            topic, schema_id, encoding = channels[channel]
            name, schema_encoding, text = schemas.get(schema_id, ("", "", b""))
            if encoding == "json":
                decoders[channel] = lambda raw: json.loads(raw)
            elif encoding in ("ros1", "cdr") and schema_encoding in ("ros1msg", "ros2msg"):
                defs = definitions(text.decode("utf-8", "replace"), name)
                cdr = encoding == "cdr"
                decoders[channel] = lambda raw: Reader(raw, cdr).value(name, name, defs)
            else:
                raise Failure(f"topic {topic}: message encoding {encoding!r} with schema {schema_encoding!r} is not "
                              "json, ros1 (ros1msg) or cdr (ros2msg)")
        return decoders[channel]

    def records(buf: _Buf, end: int) -> None:
        while buf.at < end:
            op, length = buf.take("B"), buf.take("Q")
            body = _Buf(buf.raw(length))
            if op == 0x01:
                header.update(profile=body.string(), library=body.string())
            elif op == 0x03:
                sid, name, encoding = body.take("H"), body.string(), body.string()
                schemas[sid] = (name, encoding, body.bytes32())
            elif op == 0x04:
                cid, sid, topic, encoding = body.take("H"), body.take("H"), body.string(), body.string()
                channels[cid] = (topic, sid, encoding)
                topics.declare(topic, schemas.get(sid, ("",))[0], encoding)
            elif op == 0x05:
                cid, _sequence, log_time, _publish = body.take("H"), body.take("I"), body.take("Q"), body.take("Q")
                if cid not in channels:
                    raise Failure(f"a message names channel {cid} before the channel is defined")
                if topics.wants(channels[cid][0]):
                    topics.add(channels[cid][0], log_time * 1e-9, decoder(cid)(body.data[body.at:]))
            elif op == 0x06:
                body.take("Q"), body.take("Q")
                size, _crc, compression = body.take("Q"), body.take("I"), body.string()
                inner = _decompress(compression, body.raw(body.take("Q")), size)
                records(_Buf(inner), len(inner))
            elif op in (0x02, 0x0F):                  # footer, data end: the data section is over
                buf.at = end

    start = _Buf(data)
    start.at = len(MCAP_MAGIC)
    records(start, len(data) - len(MCAP_MAGIC))
    return {"profile": header.get("profile", ""), "library": header.get("library", "")}


def _record(op: int, body: bytes) -> bytes:
    return struct.pack("<BQ", op, len(body)) + body


def _s(text: str) -> bytes:
    raw = text.encode()
    return struct.pack("<I", len(raw)) + raw


def write_mcap(channels: list[tuple[str, dict[str, Any]]], messages: list[tuple[int, int, Any]]) -> bytes:
    """An MCAP file: ``channels`` [(topic, JSON schema)], ``messages`` [(channel index, log time ns, value)], each
    message JSON encoded. Plain records, no chunks, no summary (both optional in the format)."""
    out = [MCAP_MAGIC, _record(0x01, _s("") + _s("render-box log.write"))]
    for k, (topic, schema) in enumerate(channels, start=1):
        text = json.dumps(schema, sort_keys=True).encode()
        out.append(_record(0x03, struct.pack("<H", k) + _s(topic.strip("/").replace("/", ".")) + _s("jsonschema")
                           + struct.pack("<I", len(text)) + text))
        out.append(_record(0x04, struct.pack("<HH", k, k) + _s(topic) + _s("json") + struct.pack("<I", 0)))
    for seq, (channel, log_time, value) in enumerate(messages):
        data = json.dumps(value, separators=(",", ":")).encode()
        out.append(_record(0x05, struct.pack("<HIQQ", channel + 1, seq, log_time, log_time) + data))
    out.append(_record(0x0F, struct.pack("<I", 0)))
    out.append(_record(0x02, struct.pack("<QQI", 0, 0, 0)))
    out.append(MCAP_MAGIC)
    return b"".join(out)


# --- ROS 1 bag -----------------------------------------------------------------------------------------------

def _fields(raw: bytes) -> dict[str, bytes]:
    out, at = {}, 0
    while at < len(raw):
        n = struct.unpack_from("<I", raw, at)[0]
        key, _, value = raw[at + 4:at + 4 + n].partition(b"=")
        out[key.decode()] = value
        at += 4 + n
    return out


def read_bag(data: bytes, topics: Topics) -> dict[str, Any]:
    """Every message of a ROS 1 bag (format 2.0) into ``topics``."""
    if not data.startswith(BAG_MAGIC):
        raise Failure("not a ROS 1 bag of format 2.0: the first line is not #ROSBAG V2.0")
    connections: dict[int, tuple[str, str, dict[str, Any]]] = {}

    def walk(raw: bytes, at: int) -> None:
        while at + 8 <= len(raw):
            hlen = struct.unpack_from("<I", raw, at)[0]
            head = _fields(raw[at + 4:at + 4 + hlen])
            at += 4 + hlen
            dlen = struct.unpack_from("<I", raw, at)[0]
            body = raw[at + 4:at + 4 + dlen]
            at += 4 + dlen
            op = head.get("op", b"\0")[0]
            if op == 0x05:
                kind = head.get("compression", b"none").decode()
                if kind == "bz2":
                    body = bz2.decompress(body)
                elif kind != "none":
                    raise Absent(f"a bag chunk compressed with {kind} is not read here (none and bz2 are)")
                walk(body, 0)
            elif op == 0x07:
                conn = struct.unpack("<I", head["conn"])[0]
                if conn not in connections:
                    info = _fields(body)
                    kind = info.get("type", b"").decode()
                    topic = head.get("topic", info.get("topic", b"")).decode()
                    defs = definitions(info.get("message_definition", b"").decode("utf-8", "replace"), kind)
                    connections[conn] = (topic, kind, defs)
                    topics.declare(topic, kind, "ros1")
            elif op == 0x02:
                conn = struct.unpack("<I", head["conn"])[0]
                topic, kind, defs = connections[conn]
                if topics.wants(topic):
                    sec, nsec = struct.unpack("<II", head["time"])
                    topics.add(topic, sec + nsec * 1e-9, Reader(body, False).value(kind, kind, defs))

    walk(data, len(BAG_MAGIC))
    return {}


# --- PX4 ULog ------------------------------------------------------------------------------------------------

ULOG_TYPES = {"int8_t": ("b", 1), "uint8_t": ("B", 1), "int16_t": ("h", 2), "uint16_t": ("H", 2),
              "int32_t": ("i", 4), "uint32_t": ("I", 4), "int64_t": ("q", 8), "uint64_t": ("Q", 8),
              "float": ("f", 4), "double": ("d", 8), "bool": ("?", 1), "char": ("c", 1)}


def _ulog_value(formats: Mapping[str, list[tuple[str, str, int | None]]], name: str, raw: bytes, at: int) -> tuple[Any, int]:
    out: dict[str, Any] = {}
    for kind, field, size in formats[name]:
        n = 1 if size is None else size
        values = []
        for _ in range(n):
            if kind in ULOG_TYPES:
                code, width = ULOG_TYPES[kind]
                value = struct.unpack_from("<" + code, raw, at)[0]
                at += width
                values.append(value.decode("latin-1") if code == "c" else value)
            elif kind in formats:
                value, at = _ulog_value(formats, kind, raw, at)
                values.append(value)
            else:
                raise Failure(f"ULog format {name}: field type {kind} is not defined")
        if field.startswith("_padding"):
            continue
        if kind == "char" and size is not None:
            out[field] = "".join(values).rstrip("\0")
        else:
            out[field] = values[0] if size is None else values
    return out, at


def read_ulog(data: bytes, topics: Topics) -> dict[str, Any]:
    """Every logged message of a PX4 ULog into ``topics``; time is the message's own ``timestamp`` (µs)."""
    if not data.startswith(ULOG_MAGIC) or len(data) < 16:
        raise Failure("not a ULog file: the magic bytes are absent")
    formats: dict[str, list[tuple[str, str, int | None]]] = {}
    subscriptions: dict[int, str] = {}
    info: dict[str, str] = {}
    at = 16
    while at + 3 <= len(data):
        size, kind = struct.unpack_from("<HB", data, at)
        body = data[at + 3:at + 3 + size]
        at += 3 + size
        if kind == ord("F"):
            name, _, rest = body.decode("latin-1").partition(":")
            fields = []
            for part in filter(None, (piece.strip() for piece in rest.split(";"))):
                ftype, field = part.split(" ", 1)
                match = re.fullmatch(r"(.+)\[(\d+)\]", ftype)
                fields.append((match.group(1), field, int(match.group(2))) if match else (ftype, field, None))
            formats[name] = fields
        elif kind == ord("I") and body:
            klen = body[0]
            key = body[1:1 + klen].decode("latin-1")
            if key.startswith("char[") and key.split(" ", 1)[-1] in ("sys_name", "ver_hw", "ver_sw"):
                info[key.split(" ", 1)[-1]] = body[1 + klen:].decode("latin-1").rstrip("\0")
        elif kind == ord("A"):
            msg_id, name = struct.unpack_from("<H", body, 1)[0], body[3:].decode("latin-1")
            topic = name if body[0] == 0 else f"{name}_{body[0]}"
            subscriptions[msg_id] = (topic, name)
            topics.declare(topic, name, "ulog")
        elif kind == ord("D"):
            msg_id = struct.unpack_from("<H", body, 0)[0]
            if msg_id in subscriptions:
                topic, name = subscriptions[msg_id]
                if topics.wants(topic):
                    value, _ = _ulog_value(formats, name, body, 2)
                    topics.add(topic, float(value.get("timestamp", 0)) * 1e-6, value)
    return info


# --- log.read ------------------------------------------------------------------------------------------------

def _safe(topic: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]+", "_", topic.strip("/")) or "root"


def read(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``log.read``: ``out/series/<topic>.csv``, ``out/topics.json`` and ``out/report.json``."""
    _unknown(params, READ_PARAMS, "log.read")
    path = Path(str(params["log"]))
    data = path.read_bytes()
    topics = Topics(list(params.get("topics") or []) or None, int(params.get("max_messages", MESSAGES_MAX)))
    if data.startswith(MCAP_MAGIC):
        form, facts = "mcap", read_mcap(data, topics)
    elif data.startswith(BAG_MAGIC):
        form, facts = "rosbag1", read_bag(data, topics)
    elif data.startswith(ULOG_MAGIC):
        form, facts = "ulog", read_ulog(data, topics)
    elif data.startswith(b"SQLite format 3"):
        raise Refusal("a ROS 2 .db3 bag is an SQLite file: record or convert it to MCAP (ros2 bag convert), "
                      "which log.read reads")
    else:
        raise Refusal("params.log is not an MCAP file, a ROS 1 bag (2.0) or a PX4 ULog")
    missing = sorted((topics.wanted or set()) - set(topics.meta))
    if missing:
        raise Refusal(f"topic {missing[0]} is not in the log")
    out = Path("out")
    (out / "series").mkdir(parents=True, exist_ok=True)
    table, digest = [], hashlib.sha256()
    for topic in sorted(topics.meta):
        rows = topics.rows[topic]
        names = sorted({name for _, numbers in rows for name in numbers})
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(["t", *names])
        for t, numbers in rows:
            writer.writerow([repr(t), *(repr(numbers[name]) if name in numbers else "" for name in names)])
        text = buffer.getvalue()
        digest.update(topic.encode() + text.encode())
        (out / "series" / f"{_safe(topic)}.csv").write_text(text)
        times = [t for t, _ in rows]
        span = times[-1] - times[0] if len(times) > 1 else 0.0
        table.append({"topic": topic, "file": f"series/{_safe(topic)}.csv", "type": topics.meta[topic]["type"],
                      "encoding": topics.meta[topic]["encoding"], "messages": len(rows),
                      "t_start": times[0] if times else None, "t_end": times[-1] if times else None,
                      "rate_hz": (len(times) - 1) / span if span > 0 else None, "fields": names,
                      "dropped": sorted(topics.meta[topic]["dropped"])})
    (out / "topics.json").write_text(json.dumps({"kind": KIND_LOG, "form": form, "topics": table}, indent=1,
                                                sort_keys=True) + "\n")
    (out / "report.json").write_text(json.dumps({"kind": KIND_LOG, "form": form, "file": facts,
                                                 "messages": topics.count, "output_hash": digest.hexdigest()},
                                                indent=1, sort_keys=True) + "\n")
    return {"form": form, "topics": len(table), "messages": topics.count}


# --- log.write -----------------------------------------------------------------------------------------------

def _record_arrays(path: Path) -> dict[str, Any]:
    np = _np()
    with np.load(path) as columns:
        arrays = {name: np.array(columns[name]) for name in columns.files}
    if "steps" not in arrays:
        raise Refusal("params.record holds no steps array: give the rollouts.npz of env.rollout, demo.generate or "
                      "dataset.read")
    return arrays


def write(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``log.write``: ``out/log.mcap`` or ``out/log.hdf5`` and ``out/report.json``."""
    _unknown(params, WRITE_PARAMS, "log.write")
    np = _np()
    arrays = _record_arrays(Path(str(params["record"])))
    form, hz = params.get("form", "mcap"), float(params.get("hz", 20.0))
    if hz <= 0:
        raise Refusal("params.hz is the control rate, above 0")
    steps = arrays["steps"].astype(int)
    per_step = sorted(name for name, value in arrays.items() if value.ndim >= 2 and value.shape[0] == len(steps))
    out = Path("out")
    out.mkdir(exist_ok=True)
    if form == "hdf5":
        try:
            import h5py  # noqa: PLC0415
        except ImportError:
            raise Absent("log.write form hdf5 needs h5py, which this interpreter lacks") from None
        name = "log.hdf5"
        with h5py.File(out / name, "w") as handle:
            handle.attrs["kind"], handle.attrs["hz"] = KIND_WRITE, hz
            for key, value in sorted(arrays.items()):
                handle.create_dataset(key, data=value)
        messages = int(steps.sum())
    elif form == "mcap":
        channels = [(f"/episode/{key}", {"type": "object", "properties": {
            "episode": {"type": "integer"}, "step": {"type": "integer"},
            "data": {"type": "array", "items": {"type": "number"}}}}) for key in per_step]
        channels.append(("/episode/summary", {"type": "object"}))
        events, offset = [], 0
        for e, count in enumerate(steps):
            for k, key in enumerate(per_step):
                value = arrays[key][e]
                for t in range(min(count + (1 if key == "observations" and value.shape[0] > count else 0), value.shape[0])):
                    events.append((k, int(round((offset + t) / hz * 1e9)),
                                   {"episode": e, "step": t, "data": np.asarray(value[t], dtype=float).ravel().tolist()}))
            summary = {"episode": e, "steps": int(count)}
            for key in ("success", "diverged", "returns"):
                if key in arrays:
                    summary[key] = arrays[key][e].item()
            events.append((len(per_step), int(round((offset + max(count - 1, 0)) / hz * 1e9)), summary))
            offset += int(count) + 1
        events.sort(key=lambda row: row[1])
        name = "log.mcap"
        (out / name).write_bytes(write_mcap(channels, events))
        messages = len(events)
    else:
        raise Refusal("params.form is mcap or hdf5 (a .rrd log needs the Rerun SDK, which this image lacks)")
    blob = (out / name).read_bytes()
    report = {"kind": KIND_WRITE, "form": form, "file": name, "hz": hz, "episodes": len(steps), "messages": messages,
              "arrays": per_step, "sha256": hashlib.sha256(blob).hexdigest()}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True) + "\n")
    return {"form": form, "messages": messages}


# --- dataset.read --------------------------------------------------------------------------------------------

def hdf5_tree(path: Path) -> dict[str, Any]:
    """An HDF5 file as nested dicts of NumPy arrays (``@`` holds a group's attributes)."""
    try:
        import h5py  # noqa: PLC0415
    except ImportError:
        raise Absent("an HDF5 dataset needs h5py, which this interpreter lacks") from None
    np = _np()

    def walk(group: Any) -> dict[str, Any]:
        out: dict[str, Any] = {"@": {key: (value.decode() if isinstance(value, bytes) else value)
                                     for key, value in group.attrs.items()}}
        for key, item in group.items():
            out[key] = walk(item) if isinstance(item, h5py.Group) else np.asarray(item[()])
        return out

    with h5py.File(path, "r") as handle:
        return walk(handle)


def parquet_columns(blob: bytes) -> dict[str, list[Any]]:
    try:
        import pyarrow.parquet  # noqa: PLC0415
    except ImportError:
        raise Absent("a LeRobot dataset's Parquet tables need pyarrow, which this interpreter lacks") from None
    return pyarrow.parquet.read_table(io.BytesIO(blob)).to_pydict()


def _low_dim(group: Mapping[str, Any], order: list[str] | None, skipped: set[str], where: str) -> tuple[list[str], Any]:
    """The numeric per-step arrays of an observation group side by side: ``(names with widths, [T, O])``."""
    np = _np()
    names = [key for key in sorted(group) if key != "@" and not isinstance(group[key], Mapping)]
    pick = order if order else names
    columns, keys = [], []
    for key in pick:
        if key not in group:
            raise Refusal(f"params.obs_keys names {key}, which {where} does not hold (it holds {', '.join(names)})")
        value = np.asarray(group[key])
        if value.ndim > 2 or not np.issubdtype(value.dtype, np.number):
            skipped.add(key)
            continue
        value = value.reshape(len(value), -1).astype(float)
        columns.append(value)
        keys.append({"name": key, "dim": int(value.shape[1])})
    skipped.update(key for key in names if np.asarray(group[key]).ndim > 2)
    if not columns:
        raise Failure(f"{where} holds no low-dimensional observation (skipped: {', '.join(sorted(skipped)) or 'none'})")
    return keys, np.concatenate(columns, axis=1)


def episodes_robomimic(tree: Mapping[str, Any], order: list[str] | None) -> tuple[list[dict[str, Any]], list, set, dict]:
    data = tree.get("data")
    if not isinstance(data, Mapping):
        raise Failure("a robomimic file holds a data group")
    names = sorted((key for key in data if key.startswith("demo_")), key=lambda key: int(key.split("_")[1]))
    rows, keys, skipped = [], [], set()
    for name in names:
        demo = data[name]
        keys, obs = _low_dim(demo["obs"], order, skipped, f"{name}/obs")
        rows.append({"obs": obs, "actions": demo["actions"], "rewards": demo.get("rewards"),
                     "success": bool(_np().asarray(demo["dones"])[-1]) if "dones" in demo else None})
    meta = data.get("@", {})
    env = meta.get("env_args")
    return rows, keys, skipped, {"env_args": json.loads(env) if isinstance(env, str) else None}


def episodes_minari(tree: Mapping[str, Any], order: list[str] | None) -> tuple[list[dict[str, Any]], list, set, dict]:
    np = _np()
    names = sorted((key for key in tree if key.startswith("episode_")), key=lambda key: int(key.split("_")[1]))
    rows, keys, skipped = [], [], set()
    for name in names:
        episode = tree[name]
        obs = episode["observations"]
        if isinstance(obs, Mapping):
            keys, obs = _low_dim(obs, order, skipped, f"{name}/observations")
        else:
            obs = np.asarray(obs, dtype=float).reshape(len(obs), -1)
            keys = [{"name": "observations", "dim": int(obs.shape[1])}]
        ends = np.asarray(episode.get("terminations", [False]))
        rows.append({"obs": obs, "actions": episode["actions"], "rewards": episode.get("rewards"),
                     "success": bool(ends[-1]) if "terminations" in episode else None})
    return rows, keys, skipped, {}


def episodes_d4rl(tree: Mapping[str, Any], order: list[str] | None) -> tuple[list[dict[str, Any]], list, set, dict]:
    np = _np()
    obs = np.asarray(tree["observations"], dtype=float)
    obs = obs.reshape(len(obs), -1)
    ends = np.zeros(len(obs), dtype=bool)
    for key in ("terminals", "timeouts"):
        if key in tree:
            ends |= np.asarray(tree[key], dtype=bool)
    cuts = list(np.flatnonzero(ends) + 1)
    if not cuts or cuts[-1] != len(obs):
        cuts.append(len(obs))
    rows, start = [], 0
    terminals = np.asarray(tree.get("terminals", np.zeros(len(obs))), dtype=bool)
    for end in cuts:
        rows.append({"obs": obs[start:end], "actions": np.asarray(tree["actions"])[start:end],
                     "rewards": np.asarray(tree["rewards"])[start:end] if "rewards" in tree else None,
                     "success": bool(terminals[end - 1]) if "terminals" in tree else None})
        start = end
    return rows, [{"name": "observations", "dim": int(obs.shape[1])}], set(), {}


def episodes_lerobot(files: Mapping[str, bytes], order: list[str] | None, action_key: str) -> tuple[list, list, set, dict]:
    """A LeRobot dataset folder's files (``meta/info.json``, ``data/**.parquet``)."""
    np = _np()
    info = json.loads(files["meta/info.json"]) if "meta/info.json" in files else None
    if info is None:
        raise Failure("a LeRobot dataset holds meta/info.json")
    features = info.get("features", {})
    skipped = {name for name, spec in features.items() if spec.get("dtype") in ("video", "image")}
    columns: dict[str, list[Any]] = {}
    for name in sorted(path for path in files if path.startswith("data/") and path.endswith(".parquet")):
        for key, values in parquet_columns(files[name]).items():
            columns.setdefault(key, []).extend(values)
    if not columns:
        raise Failure("the LeRobot dataset holds no Parquet table under data/")
    state = [name for name in columns if name.startswith("observation.") and name not in skipped]
    pick = order or sorted(state)
    for name in [*pick, action_key, "episode_index"]:
        if name not in columns:
            raise Refusal(f"column {name} is not in the LeRobot tables (they hold {', '.join(sorted(columns))})")
    episode = np.asarray(columns["episode_index"], dtype=int)
    frame = np.asarray(columns.get("frame_index", range(len(episode))), dtype=int)
    stacked = {name: np.asarray([np.ravel(value) for value in columns[name]], dtype=float) for name in [*pick, action_key]}
    keys = [{"name": name, "dim": int(stacked[name].shape[1])} for name in pick]
    rows = []
    for e in sorted(set(episode.tolist())):
        where = np.flatnonzero(episode == e)
        where = where[np.argsort(frame[where], kind="stable")]
        reward = np.asarray(columns["next.reward"], dtype=float)[where] if "next.reward" in columns else None
        success = bool(np.asarray(columns["next.success"])[where][-1]) if "next.success" in columns else None
        rows.append({"obs": np.concatenate([stacked[name][where] for name in pick], axis=1),
                     "actions": stacked[action_key][where], "rewards": reward, "success": success})
    return rows, keys, skipped, {"fps": info.get("fps"), "robot_type": info.get("robot_type"),
                                 "codebase_version": info.get("codebase_version")}


def to_record(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Episodes as the record ``env.rollout`` saves: padded with NaN after each end; no invented success."""
    np = _np()
    if not rows:
        raise Failure("the dataset holds no episode")
    lengths = [len(np.asarray(row["actions"])) for row in rows]
    horizon = max(lengths)
    a = np.asarray(rows[0]["actions"]).reshape(lengths[0], -1).shape[1]
    o = np.asarray(rows[0]["obs"]).shape[1]
    n = len(rows)
    actions, rewards = np.full((n, horizon, a), np.nan), np.full((n, horizon), np.nan)
    observations = np.full((n, horizon + 1, o), np.nan)
    success, steps, returns = np.zeros(n, dtype=bool), np.array(lengths, dtype=np.int64), np.full(n, np.nan)
    for e, row in enumerate(rows):
        act = np.asarray(row["actions"], dtype=float).reshape(lengths[e], -1)
        obs = np.asarray(row["obs"], dtype=float)
        if act.shape[1] != a or obs.shape[1] != o:
            raise Failure(f"episode {e} has {act.shape[1]} action and {obs.shape[1]} observation numbers, episode 0 "
                          f"{a} and {o}")
        actions[e, :lengths[e]] = act
        observations[e, :len(obs)] = obs[:horizon + 1]
        if row.get("rewards") is not None:
            rewards[e, :lengths[e]] = np.asarray(row["rewards"], dtype=float)[:lengths[e]]
            returns[e] = float(np.nansum(rewards[e]))
        success[e] = bool(row.get("success"))
    known = all(row.get("success") is not None for row in rows)
    return {"steps": steps, "success": success, "diverged": np.zeros(n, dtype=bool), "returns": returns,
            "actions": actions, "rewards": rewards, "observations": observations}, known


def dataset(params: Mapping[str, Any], tools: Mapping[str, str]) -> dict[str, Any]:
    """``dataset.read``: ``out/rollouts.npz``, ``out/report.json``."""
    _unknown(params, DATASET_PARAMS, "dataset.read")
    np = _np()
    path = Path(str(params["dataset"]))
    suffix = path.suffix.lower()
    form = params.get("form")
    order = list(params.get("obs_keys") or []) or None
    if form == "rlds" or suffix in (".tfrecord", ".tfrecords"):
        raise Refusal("RLDS's TFRecord form needs TensorFlow Datasets, which this image lacks: read the "
                      "episodes there and write them as robomimic, Minari or LeRobot, which dataset.read reads")
    if suffix == ".zip":
        form = form or "lerobot"
        if form != "lerobot":
            raise Refusal("a .zip is read as a LeRobot dataset folder")
        with zipfile.ZipFile(path) as bundle:
            names = [name for name in bundle.namelist() if not name.endswith("/")]
            root = min((name[:-len("meta/info.json")] for name in names if name.endswith("meta/info.json")), key=len,
                       default="")
            files = {name[len(root):]: bundle.read(name) for name in names if name.startswith(root)
                     and (name.endswith(".parquet") or name.endswith("meta/info.json"))}
        rows, keys, skipped, facts = episodes_lerobot(files, order, str(params.get("action_key", "action")))
    elif suffix == ".npz":
        form = "record"
        arrays = _record_arrays(path)
        if "observations" not in arrays or "actions" not in arrays:
            raise Refusal("a record .npz for dataset.read holds observations and actions (env.rollout record states)")
        rows = [{"obs": arrays["observations"][e][~np.isnan(arrays["observations"][e]).any(axis=1)],
                 "actions": arrays["actions"][e][:int(arrays["steps"][e])],
                 "rewards": arrays["rewards"][e][:int(arrays["steps"][e])] if "rewards" in arrays else None,
                 "success": bool(arrays["success"][e]) if "success" in arrays else None}
                for e in range(len(arrays["steps"]))]
        keys, skipped, facts = [{"name": "observations", "dim": int(arrays["observations"].shape[2])}], set(), {}
    elif suffix in (".hdf5", ".h5"):
        tree = hdf5_tree(path)
        form = form or ("robomimic" if isinstance(tree.get("data"), Mapping) else
                        "minari" if any(key.startswith("episode_") for key in tree) else
                        "d4rl" if "observations" in tree and "actions" in tree else None)
        reader = {"robomimic": episodes_robomimic, "minari": episodes_minari, "d4rl": episodes_d4rl}.get(form)
        if reader is None:
            raise Refusal("the HDF5 file is not robomimic (data/demo_N), Minari (episode_N) or D4RL (flat "
                          "observations, actions): name params.form")
        rows, keys, skipped, facts = reader(tree, order)
    else:
        raise Refusal("params.dataset is a LeRobot .zip, a robomimic, Minari or D4RL .hdf5, or a record .npz")
    limit = int(params.get("max_episodes", EPISODES_MAX))
    if len(rows) > limit:
        raise Refusal(f"the dataset holds {len(rows)} episodes: at most params.max_episodes ({limit}) a call")
    arrays, known = to_record(rows)
    digest = hashlib.sha256()
    for name in sorted(arrays):
        digest.update(name.encode() + np.ascontiguousarray(arrays[name]).tobytes())
    out = Path("out")
    out.mkdir(exist_ok=True)
    np.savez_compressed(out / "rollouts.npz", **arrays)
    report = {"kind": KIND_DATASET, "form": form, "episodes": len(rows), "steps": int(arrays["steps"].sum()),
              "action_dim": int(arrays["actions"].shape[2]), "observation_keys": keys, "skipped": sorted(skipped),
              "success_known": known, "rewards_known": all(row.get("rewards") is not None for row in rows),
              "facts": facts, "output_hash": digest.hexdigest(), "recorded": "observations"}
    (out / "report.json").write_text(json.dumps(report, indent=1, sort_keys=True, default=str) + "\n")
    return {"form": form, "episodes": len(rows), "steps": report["steps"]}
