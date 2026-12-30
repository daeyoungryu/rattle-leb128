import random
from io import BytesIO
from itertools import repeat

import leb128
import pytest
from rattle_leb128 import encode_unsigned


def test_documented_examples():
    assert encode_unsigned([]) == b""
    assert encode_unsigned([0, 127, 128, 624485]) == bytes.fromhex(
        "00 7f 80 01 e5 8e 26"
    )
    assert encode_unsigned([4294967295]) == bytes.fromhex("ff ff ff ff 0f")


def test_boundaries():
    values = [0, 1, 4294967295]
    for shift in (7, 14, 21, 28):
        values.extend([(1 << shift) + delta for delta in (-1, 0, 1)])
    result = encode_unsigned(iter(values))
    assert type(result) is bytes
    assert result == b"".join((leb128.u.encode(x) for x in values))


def test_random_roundtrip_and_minimal_length():
    rng = random.Random(7013)
    values = [rng.getrandbits(rng.randint(0, 32)) for _ in range(8192)]
    stream = BytesIO(encode_unsigned(values))
    for value in values:
        decoded, width = leb128.u.decode_reader(stream)
        assert decoded == value
        assert width == max(1, (value.bit_length() + 6) // 7)
    assert stream.read() == b""


@pytest.mark.parametrize("bad", [True, False, None, "3", 3.0])
def test_reject_type(bad):
    with pytest.raises(TypeError):
        encode_unsigned([0, bad])


@pytest.mark.parametrize("bad", [-1, 2**32, 2**256])
def test_reject_range(bad):
    with pytest.raises(ValueError):
        encode_unsigned([0, bad])


def test_batch_limit():
    assert encode_unsigned(repeat(0, 1000000)) == bytes(1000000)
    with pytest.raises(ValueError):
        encode_unsigned(repeat(0, 1000001))


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_leb128 as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
