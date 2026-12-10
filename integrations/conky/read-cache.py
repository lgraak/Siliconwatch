#!/usr/bin/env python3
"""Discover or render selected telemetry from the same-user SiliconWatch API."""

import argparse
import json
import math
import os
from pathlib import Path
import socket
import stat
import struct
import time

MAX_RESPONSE = 1024 * 1024
MAX_CONFIG = 32 * 1024
MAX_ROWS = 128
MAX_PANEL_OUTPUT = 65534  # Leave room for a newline and Conky's terminator.


def read_config(path):
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        info = os.fstat(stream.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_CONFIG:
            raise ValueError("Expected a regular panel configuration of at most 32 KiB")
        data = stream.read(MAX_CONFIG + 1)
    if len(data) > MAX_CONFIG:
        raise ValueError("Panel configuration exceeds 32 KiB")
    config = json.loads(data)
    if not isinstance(config, dict) or len(config) > MAX_ROWS or not all(
        isinstance(value, str) for value in config.values()
    ):
        raise ValueError("Expected a JSON object of up to 128 labels and sensor IDs")
    return config


def snapshot():
    uid = os.getuid()
    root = Path(os.environ["XDG_RUNTIME_DIR"])
    if not uid or uid != os.geteuid() or not root.is_absolute() or ".." in root.parts:
        raise ValueError("Invalid runtime directory or user")
    channel = root / "siliconwatch"
    endpoint = channel / "api.sock"
    for path in [*reversed(root.parents), root, channel, endpoint]:
        info = path.lstat()
        mode = stat.S_IMODE(info.st_mode)
        if path == endpoint:
            valid = stat.S_ISSOCK(info.st_mode) and info.st_uid == uid and mode == 0o600
        elif path in (root, channel) or path.parent == Path("/tmp"):
            valid = stat.S_ISDIR(info.st_mode) and info.st_uid == uid and mode == 0o700
        else:
            valid = stat.S_ISDIR(info.st_mode) and info.st_uid in (0, uid) and (
                not mode & 0o022 or (path == Path("/tmp") and info.st_uid == 0 and mode == 0o1777)
            )
        if not valid:
            raise ValueError("Invalid socket path ownership or permissions")
    deadline = time.monotonic() + 2.0
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as conn:
        conn.settimeout(2.0)
        conn.connect(str(endpoint))
        peer = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("iII"))
        if struct.unpack("iII", peer)[1] != uid:
            raise ValueError("Unexpected peer")
        conn.sendall(b'{"api_version":1,"method":"get_snapshot"}\n')
        data = bytearray()
        while len(data) <= MAX_RESPONSE:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError("SiliconWatch response deadline expired")
            conn.settimeout(remaining)
            chunk = conn.recv(min(16384, MAX_RESPONSE + 1 - len(data)))
            if not chunk:
                break
            data.extend(chunk)
            if data.endswith(b"\n"):
                break
    if len(data) > MAX_RESPONSE or not data.endswith(b"\n") or data.count(b"\n") != 1:
        raise ValueError("Invalid response frame")
    response = json.loads(data)
    if response["api_version"] != 1 or response["ok"] is not True:
        raise ValueError("API unavailable")
    return response["result"]


def inventory(result):
    observation = result["observation"]
    return observation["snapshot"]["sensors"] if observation else []


def clean(value):
    return "".join(character if character.isprintable() else "?" for character in value)


def render(result, selected):
    rows = {}
    for sensor in inventory(result):
        identity = sensor["identity"]["candidate"]
        if identity:
            rows.setdefault(identity, []).append(sensor)
    observation = result["observation"]
    if not selected:
        return "SiliconWatch: select sensor IDs with --list"
    lines = []
    size = 0
    for name, identity in selected.items():
        name = clean(name)
        sensors = rows.get(identity, [])
        if len(sensors) != 1:
            line = f"{name}: unavailable"
        elif observation["freshness"]["state"] == "stale":
            line = f"{name}: stale"
        elif result["service_current"] is not True:
            line = f"{name}: unavailable"
        else:
            sensor = sensors[0]
            value = sensor["value"]
            unit = sensor["unit"]
            status = sensor["status"]
            if status == "ok" and type(value) in (int, float) and math.isfinite(value) and unit:
                age = int(observation["freshness"]["upper_ns"]) / 1e9
                budget = int(result["stale_after_ns"]) / 1e9
                line = (
                    f"{name}: {value:.6g} {clean(unit)} "
                    f"(last refresh: age bound {age:.2f}s, limit {budget:.2f}s)"
                )
            else:
                state = status.replace("_", " ") if status != "ok" else "unavailable"
                line = f"{name}: {clean(state)}"
        size += len(line.encode("utf-8")) + bool(lines)
        if size > MAX_PANEL_OUTPUT:
            return "SiliconWatch: panel output exceeds 64 KiB"
        lines.append(line)
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="List sensors and their candidate IDs as JSON")
    parser.add_argument("--config", type=Path, help="JSON object mapping panel labels to sensor IDs")
    args = parser.parse_args()
    try:
        config = read_config(args.config) if args.config else {}
    except (OSError, ValueError) as error:
        parser.error(str(error))
    try:
        result = snapshot()
        if args.list:
            print(json.dumps([
                {
                    "label": row["label"], "device": row["device"], "attribute": row["attribute"],
                    "id": row["identity"]["candidate"], "unit": row["unit"], "status": row["status"],
                }
                for row in inventory(result)
            ], ensure_ascii=False, indent=2))
        else:
            print(render(result, config))
    except (KeyError, OSError, ValueError, TypeError, OverflowError):
        if args.list:
            parser.exit(1, "SiliconWatch cache is unavailable\n")
        print("SiliconWatch: daemon unavailable")


if __name__ == "__main__":
    main()
