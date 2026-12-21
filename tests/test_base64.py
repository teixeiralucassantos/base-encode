import base64 as stdlib_base64

import pytest

from base_encode.base64 import decode_base64, encode_base64
from base_encode.hex16 import EncodingError


class TestBase64:
    def test_empty(self):
        assert encode_base64(b"") == ""

    def test_matches_stdlib_for_every_padding_remainder(self):
        for data in [b"", b"f", b"fo", b"foo", b"foob", b"fooba", b"foobar"]:
            assert encode_base64(data) == stdlib_base64.b64encode(data).decode()

    def test_roundtrip_all_byte_values(self):
        data = bytes(range(256))
        assert decode_base64(encode_base64(data)) == data

    def test_urlsafe_variant_matches_stdlib(self):
        # Bytes 0xFB 0xFF produce '+' and '/' in standard base64,
        # which must become '-' and '_' in the URL-safe alphabet.
        data = bytes([0xFB, 0xFF, 0xFE])
        assert encode_base64(data, urlsafe=True) == stdlib_base64.urlsafe_b64encode(data).decode()
        assert "+" not in encode_base64(data, urlsafe=True)
        assert "/" not in encode_base64(data, urlsafe=True)

    def test_urlsafe_roundtrip(self):
        data = bytes(range(256))
        assert decode_base64(encode_base64(data, urlsafe=True), urlsafe=True) == data

    def test_output_length_is_always_a_multiple_of_four(self):
        for length in range(20):
            data = bytes(range(length))
            assert len(encode_base64(data)) % 4 == 0

    def test_decode_rejects_wrong_length(self):
        with pytest.raises(EncodingError):
            decode_base64("abc")

    def test_decode_rejects_invalid_character(self):
        with pytest.raises(EncodingError):
            decode_base64("!!!!")

    def test_standard_and_urlsafe_alphabets_are_not_interchangeable(self):
        data = bytes([0xFB, 0xFF, 0xFE])
        standard = encode_base64(data)
        with pytest.raises(EncodingError):
            decode_base64(standard, urlsafe=True)
