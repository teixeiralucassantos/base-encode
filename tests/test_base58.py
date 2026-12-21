import pytest

from base_encode.base58 import decode_base58, encode_base58
from base_encode.hex16 import EncodingError


class TestBase58:
    def test_empty(self):
        assert encode_base58(b"") == ""
        assert decode_base58("") == b""

    def test_known_bitcoin_test_vector(self):
        # A widely-cited base58 test vector.
        assert encode_base58(b"hello world") == "StV1DL6CwTryKyV"
        assert decode_base58("StV1DL6CwTryKyV") == b"hello world"

    def test_single_leading_zero_byte_becomes_a_single_one_character(self):
        """The core convention this project exists to get right: a
        leading zero byte must map to a leading '1', not disappear -
        a plain big-number conversion of b'\\x00' alone would give the
        number 0, which has no digits, and a naive implementation
        would encode it as an empty string indistinguishable from b''."""
        assert encode_base58(b"\x00") == "1"

    def test_multiple_leading_zero_bytes_become_that_many_ones(self):
        assert encode_base58(b"\x00\x00\x00") == "111"

    def test_leading_zero_followed_by_data_preserves_both(self):
        encoded = encode_base58(b"\x00hello")
        assert encoded.startswith("1")
        assert decode_base58(encoded) == b"\x00hello"

    def test_leading_zeros_distinguish_otherwise_equal_values(self):
        """Without correct leading-zero handling, b'\\x00abc' and
        b'abc' could collide to the same encoded string, since the
        leading zero byte contributes nothing to the integer value
        itself."""
        assert encode_base58(b"\x00abc") != encode_base58(b"abc")
        assert decode_base58(encode_base58(b"\x00abc")) == b"\x00abc"
        assert decode_base58(encode_base58(b"abc")) == b"abc"

    def test_roundtrip_all_byte_values(self):
        data = bytes(range(256))
        assert decode_base58(encode_base58(data)) == data

    def test_roundtrip_with_internal_zero_bytes(self):
        data = b"abc\x00\x00def"
        assert decode_base58(encode_base58(data)) == data

    def test_decode_rejects_invalid_character(self):
        # '0', 'O', 'I', 'l' are all deliberately excluded from the
        # Bitcoin base58 alphabet for visual clarity.
        with pytest.raises(EncodingError):
            decode_base58("0")
        with pytest.raises(EncodingError):
            decode_base58("O")
        with pytest.raises(EncodingError):
            decode_base58("I")
        with pytest.raises(EncodingError):
            decode_base58("l")

    def test_no_padding_characters_exist(self):
        """Unlike base32/64, base58 has no padding character at all -
        every character is meaningful data or a leading-zero marker."""
        for data in [b"a", b"ab", b"abc", b"abcd"]:
            assert "=" not in encode_base58(data)
