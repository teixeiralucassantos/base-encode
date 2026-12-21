"""RFC 4648 Base64: groups input bits into 6-bit chunks (2^6 = 64),
working in 3-input-byte (24-bit = 4 output characters) groups, with
the same zero-pad-then-slice strategy as base32's 5-byte groups.
"""

from __future__ import annotations

from .hex16 import EncodingError

__all__ = ["decode_base64", "encode_base64"]

_STANDARD_ALPHABET = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
)
_URLSAFE_ALPHABET = (
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
)

# For a final group with this many real input bytes (1 or 2), this
# many of the 4 output characters are real data.
_REAL_CHARS_FOR_TRAILING_BYTES = {0: 4, 1: 2, 2: 3, 3: 4}


def _alphabet(urlsafe: bool) -> str:
    return _URLSAFE_ALPHABET if urlsafe else _STANDARD_ALPHABET


def encode_base64(data: bytes, urlsafe: bool = False) -> str:
    alphabet = _alphabet(urlsafe)
    output = []
    for start in range(0, len(data), 3):
        output.append(_encode_group(data[start:start + 3], alphabet))
    return "".join(output)


def _encode_group(chunk: bytes, alphabet: str) -> str:
    bits = int.from_bytes(chunk, "big") << (8 * (3 - len(chunk)))
    characters = [alphabet[(bits >> shift) & 0b111111] for shift in (18, 12, 6, 0)]
    real_chars = _REAL_CHARS_FOR_TRAILING_BYTES[len(chunk)]
    return "".join(characters[:real_chars]) + "=" * (4 - real_chars)


def decode_base64(text: str, urlsafe: bool = False) -> bytes:
    alphabet = _alphabet(urlsafe)
    value_of = {c: i for i, c in enumerate(alphabet)}
    if len(text) % 4 != 0:
        raise EncodingError("base64 string length must be a multiple of 4")
    result = bytearray()
    for start in range(0, len(text), 4):
        result.extend(_decode_group(text[start:start + 4], value_of))
    return bytes(result)


def _decode_group(group: str, value_of: dict[str, int]) -> bytes:
    stripped = group.rstrip("=")
    pad_count = len(group) - len(stripped)
    real_chars = len(stripped)
    trailing_bytes = {v: k for k, v in _REAL_CHARS_FOR_TRAILING_BYTES.items()}.get(real_chars)
    if trailing_bytes is None:
        raise EncodingError(f"invalid base64 padding: {real_chars} data characters")
    if pad_count > 0 and trailing_bytes == 0:
        raise EncodingError("a fully-padded group of all '=' is not valid base64")

    bits = 0
    for char in stripped:
        try:
            value = value_of[char]
        except KeyError:
            raise EncodingError(f"invalid base64 character: {char!r}") from None
        bits = (bits << 6) | value
    bits <<= 6 * (4 - real_chars)
    all_bytes = bits.to_bytes(3, "big")
    return all_bytes[:trailing_bytes]
