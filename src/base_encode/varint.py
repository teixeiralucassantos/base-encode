"""Unsigned LEB128 varint encoding: each output byte carries 7 bits of
the number, little-endian (least significant group first), with the
top bit of each byte (the continuation bit) set on every byte except
the last. This is what lets a varint self-delimit inside a longer
byte stream without a separate length prefix - decoding just keeps
reading bytes until it sees one with the continuation bit clear.
"""

from __future__ import annotations

from .hex16 import EncodingError

__all__ = ["decode_varint", "encode_varint"]


def encode_varint(value: int) -> bytes:
    if value < 0:
        raise EncodingError("varint encoding only supports non-negative integers")
    if value == 0:
        return b"\x00"
    output = bytearray()
    while value > 0:
        group = value & 0b0111_1111
        value >>= 7
        if value > 0:
            group |= 0b1000_0000  # more bytes follow
        output.append(group)
    return bytes(output)


def decode_varint(data: bytes, offset: int = 0) -> tuple[int, int]:
    """Decode one varint starting at ``offset``. Returns
    ``(value, bytes_consumed)`` so the caller can decode several
    varints back-to-back in one buffer without needing to know their
    lengths in advance."""
    value = 0
    shift = 0
    position = offset
    while True:
        if position >= len(data):
            raise EncodingError("truncated varint: ran out of bytes before a stop byte")
        byte = data[position]
        value |= (byte & 0b0111_1111) << shift
        position += 1
        if not (byte & 0b1000_0000):
            break
        shift += 7
    return value, position - offset
