# rattle-leb128

Encode many unsigned 32-bit integers as one canonical LEB128 byte stream.
Each integer uses one to five bytes. The high bit marks a following group.
No count, separators or length headers are added.

```python
from rattle_leb128 import encode_unsigned

assert encode_unsigned([0, 127, 128, 624485]) == bytes.fromhex("00 7f 80 01 e5 8e 26")
```

Pass an iterable of at most 1,000,000 plain Python integers from 0 through
4,294,967,295. Booleans, negative values and wider integers are rejected.
An empty input returns empty bytes. Signed encoding and decoding are outside
this API. The checked helper covers flagging individual seven-bit groups.
Tests compare stream bytes and decode the result with the reference library.

The benchmark concatenates `leb128.u.encode` results into a byte stream for
8 and 200,000 values with a fixed random seed. The generator alternates
between 7, 14, 21, 28 and 32 random bits to exercise different output lengths.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

The compiler checks 3 local postconditions in `main.rt`. The contracts apply to the annotated helpers. Tests cover the surrounding algorithm, Python conversion and worker protocol. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

Run `python -I bench.py` after installing the test dependencies to compare the reference and installed worker on both bundled inputs. Each timed call includes the Python adapter and process startup.

This standalone distribution uses the binary protocol of [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
