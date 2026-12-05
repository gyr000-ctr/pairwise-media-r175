import math

import pytest

import hitconfirmchain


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


def _h():
    return hitconfirmchain.HitConfirmChain(2, 4, 2)

CASES = [
    ("input_list", lambda: isinstance(_h().input('a', 0), list)),
    ("confirm_fires", lambda: (_h().input('a', 0), _h().confirm(5))[1] == 'a'),
    ("consumed_one", lambda: (_h().input('a', 0), _h().confirm(5), _h().consumed('a'))[2] == 1),
    ("repeat_rejected", lambda: (_h().input('a', 0), _h().confirm(5), _h().confirm(6))[2] is None),
    ("second_segment", lambda: (_h().input('a', 0), _h().confirm(5), _h().input('a', 7), _h().confirm(9))[3] == 'a'),
    ("segments_exhausted", lambda: (_h().input('a', 0), _h().confirm(5), _h().input('a', 7), _h().confirm(9), _h().input('a', 11), _h().confirm(13))[5] is None),
    ("total_chain", lambda: (_h().input('a', 0), _h().confirm(5), _h().input('a', 7), _h().confirm(9), _h().chain())[4] == 2),
    ("buffered_grows", lambda: (_h().input('a', 0), _h().input('b', 1), len(_h().buffered()))[2] >= 1),
    ("empty_action", lambda: (_h().input('a', 0), _raises(lambda: _h().input('', 1)))[1]),
    ("negative_frame", lambda: (_h().input('a', 0), _raises(lambda: _h().input('b', -1)))[1]),
    ("frame_regress", lambda: (_h().input('a', 5), _raises(lambda: _h().input('b', 1)))[1]),
    ("bad_buffer", lambda: (_h().input('a', 0), _raises(lambda: hitconfirmchain.HitConfirmChain(2, 0, 2)))[1]),
    ("bad_segments", lambda: (_h().input('a', 0), _raises(lambda: hitconfirmchain.HitConfirmChain(2, 4, 0)))[1]),
    ("deterministic", lambda: (_h().input('a', 0) == _h().input('a', 0))),
    ("perf_200k", lambda: _under(lambda: [(_h().input('a%d' % i, float(i)), _h().confirm(float(i))) for i in range(200000)], 0.2)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
