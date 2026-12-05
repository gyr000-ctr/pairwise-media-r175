import math

import pytest

import aggroreset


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


def _a():
    return aggroreset.AggroReset(0.5)

CASES = [
    ("add_float", lambda: isinstance(_a().add('x', 4.0), float)),
    ("top_tuple", lambda: (_a().add('x', 4.0), _a().top(1))[1] == [('x', 4.0)]),
    ("top_order", lambda: (_a().add('a', 1.0), _a().add('b', 3.0), [n for n, _ in _a().top(2)])[2] == ['b', 'a']),
    ("soft_shrinks", lambda: (_a().add('a', 4.0), _a().soft_reset(), _a().top(1)[0][1] < 4.0)[2]),
    ("soft_count", lambda: (_a().add('a', 4.0), _a().add('b', 2.0), _a().soft_reset())[2] == 2),
    ("hard_clears", lambda: (_a().add('a', 4.0), _a().hard_reset(), _a().top(1))[2] == []),
    ("top_k", lambda: (_a().add('a', 1.0), len(_a().top(9)))[1] == 1),
    ("empty_source", lambda: (_a().add('a', 1.0), _raises(lambda: _a().add('', 1.0)))[1]),
    ("bad_amount", lambda: (_a().add('a', 1.0), _raises(lambda: _a().add('b', 0.0)))[1]),
    ("bad_ratio", lambda: (_a().top(1), _raises(lambda: aggroreset.AggroReset(1.5)))[1]),
    ("bad_k", lambda: (_a().add('a', 1.0), _raises(lambda: _a().top(-1)))[1]),
    ("soft_monotone", lambda: (_a().add('a', 8.0), _a().soft_reset(), _a().soft_reset(), _a().top(1)[0][1] < 8.0)[3]),
    ("hard_after_soft", lambda: (_a().add('a', 1.0), _a().soft_reset(), _a().hard_reset(), _a().top(1))[3] == []),
    ("deterministic", lambda: (_a().add('a', 1.0) == _a().add('a', 1.0))),
    ("perf_100k", lambda: _under(lambda: [(_a().add('s%d' % (i % 100), 1.0), _a().soft_reset()) for i in range(100000)], 0.25)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
