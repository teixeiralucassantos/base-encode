import pytest

from base_encode.hex16 import EncodingError, decode_hex, encode_hex


class TestHex:
    def test_empty(self):
        assert encode_hex(b"") == ""
        assert decode_hex("") == b""

    def test_known_values(self):
        assert encode_hex(b"\x00\xff") == "00ff"
        assert decode_hex("00ff") == b"\x00\xff"

    def test_roundtrip_all_byte_values(self):
        data = bytes(range(256))
        assert decode_hex(encode_hex(data)) == data

    def test_matches_stdlib(self):
        data = b"hello world"
        assert encode_hex(data) == data.hex()

    def test_decode_accepts_uppercase(self):
        assert decode_hex("00FF") == b"\x00\xff"

    def test_odd_length_refused(self):
        with pytest.raises(EncodingError):
            decode_hex("abc")

    def test_invalid_digit_refused(self):
        with pytest.raises(EncodingError):
            decode_hex("zz")
