"""leb128.u.encode on 8 or 200,000 unsigned integers across five widths."""

from random import Random

import leb128


def inputs(small: bool):
    rng = Random(7828)
    widths = (7, 14, 21, 28, 32)
    return [rng.getrandbits(widths[i % 5]) for i in range(8 if small else 200_000)]


def reference(data):
    stream = bytearray()
    for value in data:
        stream.extend(leb128.u.encode(value))
    return bytes(stream)


if __name__ == "__main__":
    from statistics import median
    from time import perf_counter_ns

    import pytest
    from rattle_leb128 import encode_unsigned

    for small in (True, False):
        data = inputs(small)
        expected = reference(data)
        funcs = [reference, encode_unsigned] + [
            globals()[key] for key in ["other", "baseline"] if key in globals()
        ]
        times = {f.__name__: [] for f in funcs}
        for i in range(13):
            for f in funcs if i % 2 else reversed(funcs):
                t = perf_counter_ns()
                answer = f(data)
                ms = (perf_counter_ns() - t) / 1e6
                if answer != expected:
                    assert answer == pytest.approx(expected, abs=1e-12, rel=1e-12)
                if i:
                    times[f.__name__].append(ms)
        print(
            "small" if small else "large",
            "median ms",
            {key: median(vals) for key, vals in times.items()},
        )
