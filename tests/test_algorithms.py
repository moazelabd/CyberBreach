from scheduler import Process, fcfs, sjf, srtf, priority, compute_metrics, averages

P = [Process("A", 0, 8, 3), Process("B", 1, 4, 2), Process("C", 2, 2, 1), Process("D", 3, 1, 5)]


def wt(alg):
    return averages(compute_metrics(P, alg(P)))["WT"]


def test_fcfs():
    assert [g[0] for g in fcfs(P)] == ["A", "B", "C", "D"]


def test_sjf_order():
    assert [g[0] for g in sjf(P)] == ["A", "D", "C", "B"]


def test_srtf_is_minimum_wt():
    assert wt(srtf) <= min(wt(fcfs), wt(sjf), wt(priority))


def test_priority_order():
    assert [g[0] for g in priority(P)] == ["A", "C", "B", "D"]


def test_idle_gap():
    g = fcfs([Process("A", 3, 2)])
    assert g[0] == ("IDLE", 0, 3)


def test_validation():
    import pytest
    with pytest.raises(ValueError):
        Process("X", 0, 0)
