"""Base58, Bitcoin's alphabet (digits and letters with the visually
ambiguous 0/O and I/l removed) - a true base conversion (treating the
whole byte string as one big number), not a bit-grouping scheme like
base32/64, since 58 isn't a power of two.

Leading zero *bytes* are the one thing a plain big-number conversion
loses: 0x00 converts to the number 0, and the number 0 has no digits
of its own, so a naive implementation would silently drop leading
zero bytes entirely. The Bitcoin convention (and the one used here)
is to represent each leading zero byte as a leading '1' (base58's
digit for zero) in the output, and to reverse that on decode - getting
this backwards is the single most common base58 bug, and it would
make `encode(b'\\x00abc')` and `encode(b'abc')` collide.
"""

from __future__ import annotations

from .hex16 import EncodingError

__all__ = ["decode_base58", "encode_base58"]

_ALPHABET = "123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz"
_VALUE_OF = {c: i for i, c in enumerate(_ALPHABET)}
_ZERO_DIGIT = _ALPHABET[0]


def encode_base58(data: bytes) -> str:
    if not data:
        return ""
    leading_zero_count = len(data) - len(data.lstrip(b"\x00"))
    number = int.from_bytes(data, "big")

    digits = []
    while number > 0:
        number, remainder = divmod(number, 58)
        digits.append(_ALPHABET[remainder])
    digits.reverse()

    # A string of all zero bytes has no digits at all from the loop
    # above (number was already 0) - in that case every byte is a
    # "leading zero," and the whole output is just that many '1's.
    return (_ZERO_DIGIT * leading_zero_count) + "".join(digits)


def decode_base58(text: str) -> bytes:
    if not text:
        return b""
    leading_zero_count = len(text) - len(text.lstrip(_ZERO_DIGIT))

    number = 0
    for char in text[leading_zero_count:]:
        try:
            value = _VALUE_OF[char]
        except KeyError:
            raise EncodingError(f"invalid base58 character: {char!r}") from None
        number = number * 58 + value

    if number == 0:
        body = b""
    else:
        byte_length = (number.bit_length() + 7) // 8
        body = number.to_bytes(byte_length, "big")
    return b"\x00" * leading_zero_count + body
