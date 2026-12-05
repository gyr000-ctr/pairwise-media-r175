import math

import pytest

import lootsplitq

def _raises(fn):
    try:
        fn()
    except Exception:
        return True
    return False


def _under(fn, limit):
    import time
    t0 = time.perf_counter()
    fn()
    return (time.perf_counter() - t0) <= limit


W = [1.0, 1.0, 1.0]


def _l():
    return lootsplitq.LootSplitQ(10, 2)

CASES = [
    ('split_list', lambda: isinstance(_l().split(W), list)),
    ('split_len', lambda: (_l().split(W), len(_l().split(W)))[1] == 3),
    ('unit_multiple', lambda: (_l().split(W), all(v % 2 == 0 for v in _l().split(W)))[1]),
    ('check_true', lambda: (_l().split(W), _l().check())[1] is True),
    ('remainder_small', lambda: (_l().split(W), _l().remainder() < 2)[1]),
    ('remainder_nonneg', lambda: (_l().split(W), _l().remainder())[1] >= 0),
    ('sum_conserved', lambda: (_l().split(W), sum(_l().split(W)) + _l().remainder())[1] == 10),
    ('quotas_float', lambda: isinstance(_l().quotas(W)[0], float)),
    ('quotas_sum', lambda: abs(sum(_l().quotas(W)) - 10.0) < 1e-9),
    ('uneven', lambda: (_l().split([3.0, 1.0]), _l().split([3.0, 1.0]))[1] == [6, 4]),
    ('all_zero', lambda: (_l().split(W), _raises(lambda: _l().split([0.0, 0.0])))[1]),
    ('negative_weight', lambda: (_l().split(W), _raises(lambda: _l().split([-1.0, 2.0])))[1]),
    ('bad_total', lambda: (_l().split(W), _raises(lambda: lootsplitq.LootSplitQ(1, 2)))[1]),
    ('bad_unit', lambda: (_l().split(W), _raises(lambda: lootsplitq.LootSplitQ(10, 0)))[1]),
    ('perf_200k', lambda: _under(lambda: _l().split([1.0] * 200000), 0.2)),
]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
