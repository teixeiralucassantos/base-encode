"""RFC 4648 Base32: groups input bits into 5-bit chunks (since 32 =
2^5), padding the final group with zero bits and the final string with
'=' characters out to a multiple of 8 output characters.

Base32 works on groups of 5 input bytes (40 bits = exactly 8 output
characters of 5 bits each) - the padding table below is RFC 4648's
own, derived from how many of those 5 input bytes are actually present
in a final, incomplete group.
"""

from __future__ import annotations

from .hex16 import EncodingError

__all__ = ["decode_base32", "encode_base32"]

_ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ234567"
_VALUE_OF = {c: i for i, c in enumerate(_ALPHABET)}

# For a final group with this many real input bytes (1-4), this many
# of the 8 output characters are real data - the rest are '=' padding.
_REAL_CHARS_FOR_TRAILING_BYTES = {0: 8, 1: 2, 2: 4, 3: 5, 4: 7, 5: 8}


def encode_base32(data: bytes) -> str:
    output = []
    for start in range(0, len(data), 5):
        chunk = data[start:start + 5]
        output.append(_encode_group(chunk))
    return "".join(output)


def _encode_group(chunk: bytes) -> str:
    # Right-pad the chunk's bits with zeros up to 40 bits (5 bytes),
    # then slice into eight 5-bit pieces - padding with zero bits (not
    # skipping them) is what keeps every character's meaning aligned
    # to a fixed bit position regardless of how short the final chunk is.
    bits = int.from_bytes(chunk, "big") << (8 * (5 - len(chunk)))
    characters = []
    for shift in range(35, -1, -5):
        characters.append(_ALPHABET[(bits >> shift) & 0b11111])
    real_chars = _REAL_CHARS_FOR_TRAILING_BYTES[len(chunk)]
    padded = "".join(characters[:real_chars]) + "=" * (8 - real_chars)
    return padded


def decode_base32(text: str) -> bytes:
    if len(text) % 8 != 0:
        raise EncodingError("base32 string length must be a multiple of 8")
    result = bytearray()
    for start in range(0, len(text), 8):
        result.extend(_decode_group(text[start:start + 8]))
    return bytes(result)


def _decode_group(group: str) -> bytes:
    stripped = group.rstrip("=")
    pad_count = len(group) - len(stripped)
    real_chars = len(stripped)
    trailing_bytes = {v: k for k, v in _REAL_CHARS_FOR_TRAILING_BYTES.items()}.get(real_chars)
    if trailing_bytes is None:
        raise EncodingError(f"invalid base32 padding: {real_chars} data characters")
    if pad_count > 0 and trailing_bytes == 0:
        raise EncodingError("a fully-padded group of all '=' is not valid base32")

    bits = 0
    for char in stripped:
        try:
            value = _VALUE_OF[char]
        except KeyError:
            raise EncodingError(f"invalid base32 character: {char!r}") from None
        bits = (bits << 5) | value
    # Pad the accumulated bits up to 40 total (as if the missing
    # characters had been zeros), then take only the real bytes.
    bits <<= 5 * (8 - real_chars)
    all_bytes = bits.to_bytes(5, "big")
    return all_bytes[:trailing_bytes]
