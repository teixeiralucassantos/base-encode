import pytest

from base_encode.hex16 import EncodingError
from base_encode.varint import decode_varint, encode_varint


class TestVarint:
    def test_zero(self):
        assert encode_varint(0) == b"\x00"
        assert decode_varint(b"\x00") == (0, 1)

    def test_fits_in_one_byte_below_128(self):
        # 127 = 0b01111111 fits entirely in the 7 data bits of one
        # byte with the continuation bit clear.
        assert encode_varint(127) == b"\x7f"
        assert len(encode_varint(127)) == 1

    def test_exactly_128_needs_two_bytes(self):
        """128 = 0b10000000 needs a second byte even though it 'looks
        small' - the continuation bit boundary is at 7 bits, not 8,
        so 128 is the smallest value that overflows a single byte."""
        encoded = encode_varint(128)
        assert len(encoded) == 2
        assert decode_varint(encoded) == (128, 2)

    def test_known_protobuf_example(self):
        # 300 is a standard worked example from the protobuf varint docs.
        assert encode_varint(300) == bytes([0xAC, 0x02])

    def test_roundtrip_many_values(self):
        for value in [0, 1, 2, 63, 64, 127, 128, 129, 255, 256, 16383, 16384,
                      2**20, 2**32 - 1, 2**32, 2**63, 2**64]:
            encoded = encode_varint(value)
            decoded, consumed = decode_varint(encoded)
            assert decoded == value
            assert consumed == len(encoded)

    def test_continuation_bit_set_on_every_byte_but_the_last(self):
        encoded = encode_varint(300)
        assert all(byte & 0b1000_0000 for byte in encoded[:-1])
        assert not (encoded[-1] & 0b1000_0000)

    def test_negative_value_refused(self):
        with pytest.raises(EncodingError):
            encode_varint(-1)

    def test_decode_at_an_offset_inside_a_larger_buffer(self):
        buffer = b"\xff\xff" + encode_varint(300)
        value, consumed = decode_varint(buffer, offset=2)
        assert value == 300
        assert consumed == len(encode_varint(300))

    def test_decode_several_varints_back_to_back(self):
        values = [1, 300, 70000, 0, 127, 128]
        buffer = b"".join(encode_varint(v) for v in values)
        position = 0
        decoded = []
        for _ in values:
            value, consumed = decode_varint(buffer, position)
            decoded.append(value)
            position += consumed
        assert decoded == values
        assert position == len(buffer)

    def test_truncated_varint_raises(self):
        # A byte with the continuation bit set, but nothing after it.
        with pytest.raises(EncodingError):
            decode_varint(b"\x80")
