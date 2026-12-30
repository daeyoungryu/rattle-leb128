"""Encode unsigned 32-bit integers into one canonical LEB128 stream."""

from __future__ import annotations

import os
import struct
import subprocess
import sys
from array import array
from collections.abc import Iterable
from pathlib import Path

_MAX_BYTES = 16 * 1024 * 1024


class InvalidInput(RuntimeError):
    """An input record failed validation in the worker."""


def _engine() -> Path:
    path = os.getenv("RATTLE_LEB128_BIN")

    if path:
        return Path(path).resolve()
    name = "_rattle_leb128_data"
    binary = Path(__file__).with_name(name) / "worker"
    if not binary.is_file():
        from importlib.metadata import distribution

        binary = Path(distribution("rattle-leb128").locate_file(name)) / "worker"
    return binary


def _send(request: bytearray) -> bytes:
    if not request:
        return b""
    binary = _engine()
    if not binary.is_file():
        raise FileNotFoundError("Install the wheel or set RATTLE_LEB128_BIN")
    run = subprocess.run(
        [str(binary)], check=False, input=request, capture_output=True, timeout=120
    )
    if run.returncode == 2:
        raise InvalidInput("Rattle worker failed with exit code 2")
    if run.returncode:
        raise RuntimeError(f"Rattle worker failed with exit code {run.returncode}")
    return run.stdout


def encode_unsigned(values: Iterable[int]) -> bytes:
    """Concatenate canonical unsigned LEB128 encodings in input order."""
    words = array("I")
    if words.itemsize != 4:
        raise RuntimeError("This platform requires a 32-bit unsigned int")
    limit = min(1_000_000, (_MAX_BYTES - 12) // 4)
    for value in values:
        if type(value) is not int:
            raise TypeError("Expected plain Python integers")
        if not 0 <= value <= 0xFFFFFFFF:
            raise ValueError("Expected unsigned 32-bit integers")
        if len(words) >= limit:
            raise ValueError("Split batches larger than 1,000,000 values or 16 MiB")
        words.append(value)
    if not words:
        return b""
    if sys.byteorder != "little":
        words.byteswap()
    request = bytearray(struct.pack("<III", 23, len(words), 0))
    request.extend(memoryview(words).cast("B"))
    try:
        stream = _send(request)
    except InvalidInput as exc:
        raise ValueError("Invalid unsigned word batch") from exc
    if not len(words) <= len(stream) <= 5 * len(words) or stream[-1] >= 128:
        raise RuntimeError("Invalid LEB128 stream length or terminator")
    return stream


__all__ = ["encode_unsigned"]
