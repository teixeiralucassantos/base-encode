"""Base16 (hexadecimal), implemented bit by bit rather than delegating
to ``bytes.hex()`` - the whole point of this project is understanding
how every one of these encodings actually works at the bit level."""

from __future__ import annotations

__all__ = ["EncodingError", "decode_hex", "encode_hex"]

_DIGITS = "0123456789abcdef"
_VALUE_OF = {c: i for i, c in enumerate(_DIGITS)}
_VALUE_OF.update({c.upper(): i for i, c in enumerate(_DIGITS)})


class EncodingError(ValueError):
    pass


def encode_hex(data: bytes) -> str:
    return "".join(_DIGITS[byte >> 4] + _DIGITS[byte & 0x0F] for byte in data)


def decode_hex(text: str) -> bytes:
    if len(text) % 2 != 0:
        raise EncodingError("hex string must have an even number of digits")
    result = bytearray()
    for i in range(0, len(text), 2):
        pair = text[i:i + 2]
        try:
            high, low = _VALUE_OF[pair[0]], _VALUE_OF[pair[1]]
        except KeyError:
            raise EncodingError(f"invalid hex digit in {pair!r}") from None
        result.append((high << 4) | low)
    return bytes(result)
