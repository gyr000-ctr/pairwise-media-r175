import math

import pytest

import skilllock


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


N = {'a': (0, []), 'b': (2, ['a']), 'c': (3, ['b']), 'd': (9, [])}


def _s():
    return skilllock.SkillLock(N)

CASES = [
    ("plan_int", lambda: isinstance(_s().plan(5), int)),
    ("plan_count", lambda: (_s().plan(5), _s().plan(5) >= 1)[1]),
    ("unlocked_list", lambda: (_s().plan(0), _s().unlocked())[1] == ['a']),
    ("spent", lambda: (_s().plan(5), _s().spent())[1] <= 5),
    ("blocked", lambda: (_s().plan(2), 'd' in _s().blocked())[1]),
    ("full", lambda: (_s().plan(20), _s().plan(20))[1] == 4),
    ("prereq_order", lambda: (_s().plan(5), _s().unlocked().index('a') < _s().unlocked().index('b'))[1]),
    ("neg_cost", lambda: (_s().plan(1), _raises(lambda: skilllock.SkillLock({'x': (-1, [])})))[1]),
    ("undeclared", lambda: (_s().plan(1), _raises(lambda: skilllock.SkillLock({'x': (0, ['zz'])})))[1]),
    ("cycle", lambda: (_s().plan(1), _raises(lambda: skilllock.SkillLock({'x': (0, ['y']), 'y': (0, ['x'])})))[1]),
    ("neg_points", lambda: (_s().plan(1), _raises(lambda: _s().plan(-1)))[1]),
    ("before_plan", lambda: (_s().plan(1), _raises(lambda: skilllock.SkillLock(N).unlocked()))[1]),
    ("deterministic", lambda: (_s().plan(5) == _s().plan(5))),
    ("empty_nodes", lambda: (_s().plan(1), _raises(lambda: skilllock.SkillLock({})))[1]),
    ("perf_20k", lambda: _under(lambda: skilllock.SkillLock({'s%d' % i: (i % 3, [] if i == 0 else ['s%d' % (i - 1)]) for i in range(20000)}).plan(200000), 0.3)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
