"""Base16/32/58/64 and LEB128 varint encoding, implemented from scratch."""

from .base32 import decode_base32, encode_base32
from .base58 import decode_base58, encode_base58
from .base64 import decode_base64, encode_base64
from .hex16 import EncodingError, decode_hex, encode_hex
from .varint import decode_varint, encode_varint

__version__ = "0.1.0"

__all__ = [
    "EncodingError",
    "decode_base32",
    "decode_base58",
    "decode_base64",
    "decode_hex",
    "decode_varint",
    "encode_base32",
    "encode_base58",
    "encode_base64",
    "encode_hex",
    "encode_varint",
]
