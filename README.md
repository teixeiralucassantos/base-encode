# base-encode

Base16 (hex), Base32, Base58, and Base64 (standard and URL-safe), plus
LEB128 unsigned varint encoding - every one implemented from scratch
at the bit level, not delegated to `binascii`/`base64`/`bytes.hex()`.

## Decisions worth knowing

- **Base32 and Base64 both work by zero-padding a short final group up
  to its full bit width, then slicing into fixed-size pieces**, rather
  than special-casing each possible remainder. Base32 groups 5 input
  bytes (40 bits) into eight 5-bit characters; Base64 groups 3 input
  bytes (24 bits) into four 6-bit characters. The actual padding
  character (`'='`) count for each remainder comes from RFC 4648's own
  table, and both encoders are checked directly against Python's
  stdlib `base64` module across every possible remainder (0 through 4
  leftover bytes for Base32, 0 through 2 for Base64), not just a
  couple of hand-picked examples.
- **Base58 is a true base conversion (treat the whole byte string as
  one big integer), not a bit-grouping scheme** - 58 isn't a power of
  two, so there's no way to slice fixed-width bit groups the way
  Base32/64 do. This makes leading zero *bytes* a special case: a
  plain big-number conversion of a leading zero byte contributes
  nothing to the integer's value, so naively converting `b'\x00abc'`
  and `b'abc'` would produce the exact same digits and silently
  collide. The fix (and the Bitcoin convention this follows): count
  leading zero bytes separately and represent each one as a leading
  `'1'` (base58's digit for zero) in the output, reversed on decode -
  directly tested, including the specific collision it prevents.
- **Varint is self-delimiting**: each byte's top bit says whether
  another byte follows, so several varints can be packed back-to-back
  in one buffer with no length prefix needed at all, and
  `decode_varint` returns `(value, bytes_consumed)` precisely so a
  caller can decode a whole sequence of them in a loop.
- **Two implementation bugs were found and fixed while smoke-testing
  against the stdlib**, before any test was written: `_REAL_CHARS_FOR_TRAILING_BYTES`
  was initially missing the entry for a *complete* final group (5
  bytes for Base32, 3 for Base64 - zero leftover, meaning no padding
  at all), causing a `KeyError` the moment a multiple-of-5 (or -3)
  length input was encoded. Both dicts now have an explicit entry for
  the full-group case.

## Usage

```python
from base_encode import encode_base58, decode_base58, encode_varint, decode_varint

encode_base58(b"\x00" + some_hash)  # leading zero byte -> leading '1'
encode_varint(300)                   # b'\xac\x02'
```

## Tests

`pytest` (43 tests) plus an end-to-end demo: encoding a real SHA-256
digest in all four bases and round-tripping each, a simulated
Bitcoin-style address with a genuine leading zero byte, and several
varint-packed fields decoded back out of one buffer in sequence.

- `test_matches_stdlib_for_every_padding_remainder` (both Base32 and
  Base64) is the direct regression coverage for the padding-table
  bugs found during smoke-testing.
- `test_leading_zeros_distinguish_otherwise_equal_values` is the
  direct regression coverage for the base58 leading-zero-byte
  collision this project's whole base58 design exists to prevent.
- `test_exactly_128_needs_two_bytes` pins down the varint continuation
  boundary at exactly 7 data bits per byte, not 8.

## Known limitations

- Base58 here uses the Bitcoin alphabet specifically (no 0/O/I/l); no
  support for other base58 variants (Flickr, Ripple) with different
  orderings.
- Varint only supports unsigned, non-negative integers - no ZigZag
  encoding for efficiently representing negative numbers.
- No streaming API: every function takes and returns a complete
  `bytes`/`str` value, not a file-like or iterator interface.
