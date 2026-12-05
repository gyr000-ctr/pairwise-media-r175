import math

import pytest

import questlog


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


Q = {'q1': (['kill'], []), 'q2': (['kill', 'loot'], ['q1']), 'q3': (['loot'], ['q2'])}


def _q():
    return questlog.QuestLog(Q)

CASES = [
    ("advance_list", lambda: isinstance(_q().advance('kill', 1), list)),
    ("q1_done", lambda: (_q().advance('kill', 1), 'q1' in _q().done())[1]),
    ("available_grows", lambda: (_q().advance('kill', 1), 'q2' in _q().available())[1]),
    ("locked_before", lambda: 'q2' in _q().available()),
    ("progress_int", lambda: (_q().advance('kill', 1), isinstance(_q().progress('q2'), int))[1]),
    ("chain_complete", lambda: (_q().advance('kill', 1), _q().advance('loot', 1), 'q2' in _q().done())[2]),
    ("unknown_goal", lambda: (_q().advance('kill', 1), _raises(lambda: _q().advance('zz', 1)))[1]),
    ("bad_n", lambda: (_q().advance('kill', 1), _raises(lambda: _q().advance('kill', 0)))[1]),
    ("cycle", lambda: (_q().progress('q1'), _raises(lambda: questlog.QuestLog({'a': (['g'], ['b']), 'b': (['g'], ['a'])})))[1]),
    ("empty_quests", lambda: (_q().progress('q1'), _raises(lambda: questlog.QuestLog({})))[1]),
    ("done_sorted", lambda: (_q().advance('kill', 1), _q().done() == sorted(_q().done()))[1]),
    ("available_list", lambda: (_q().advance('kill', 1), isinstance(_q().available(), list))[1]),
    ("unknown_quest", lambda: (_q().advance('kill', 1), _raises(lambda: _q().progress('zz')))[1]),
    ("deterministic", lambda: (_q().advance('kill', 1) == _q().advance('kill', 1))),
    ("perf_200k", lambda: _under(lambda: [_q().advance('kill', 1) for _ in range(200000)], 0.3)),]


@pytest.mark.parametrize("name,check", CASES, ids=[c[0] for c in CASES])
def test_spec(name, check):
    assert check() is True
