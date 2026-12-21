import base64 as stdlib_base64

import pytest

from base_encode.base32 import decode_base32, encode_base32
from base_encode.hex16 import EncodingError


class TestBase32:
    def test_empty(self):
        assert encode_base32(b"") == ""

    def test_matches_stdlib_for_every_padding_remainder(self):
        """Base32 groups 5 input bytes at a time, so the padding
        logic has five distinct cases (0-4 leftover bytes in the
        final group) - checked against the stdlib's own b32encode
        for every one of them."""
        for data in [b"", b"f", b"fo", b"foo", b"foob", b"fooba", b"foobar"]:
            assert encode_base32(data) == stdlib_base64.b32encode(data).decode()

    def test_roundtrip_all_byte_values(self):
        data = bytes(range(256))
        assert decode_base32(encode_base32(data)) == data

    def test_output_length_is_always_a_multiple_of_eight(self):
        for length in range(20):
            data = bytes(range(length))
            assert len(encode_base32(data)) % 8 == 0

    def test_decode_rejects_wrong_length(self):
        with pytest.raises(EncodingError):
            decode_base32("ABC")

    def test_decode_rejects_invalid_character(self):
        with pytest.raises(EncodingError):
            decode_base32("!!!!!!!!")

    def test_decode_rejects_all_padding_group(self):
        with pytest.raises(EncodingError):
            decode_base32("========")
