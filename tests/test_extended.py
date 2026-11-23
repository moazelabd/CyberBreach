import pytest
from scheduler import (Process, srtf, priority, round_robin, preemptive_priority, hrrn, mlfq,
                       run_algorithm, compute_metrics, averages, ALL_NAMES)
from scheduler.presets import PRESETS


def segs(g):
    return [(p, s, e) for p, s, e in g]


def test_round_robin_known_schedule():
    P = [Process("A", 0, 5), Process("B", 1, 3), Process("C", 2, 1)]
    assert segs(round_robin(P, 2)) == [("A", 0, 2), ("B", 2, 4), ("C", 4, 5),
                                       ("A", 5, 7), ("B", 7, 8), ("A", 8, 9)]


def test_round_robin_rejects_bad_quantum():
    with pytest.raises(ValueError):
        round_robin([Process("A", 0, 1)], 0)


def test_round_robin_has_best_response_time():
    P = PRESETS["convoy"][1]
    rr = averages(compute_metrics(P, round_robin(P, 1)))["RT"]
    fc = averages(compute_metrics(P, run_algorithm("FCFS", P)))["RT"]
    assert rr < fc


def test_preemptive_priority_interrupts():
    P = [Process("A", 0, 5, 3), Process("B", 1, 2, 1)]
    assert segs(preemptive_priority(P)) == [("A", 0, 1), ("B", 1, 3), ("A", 3, 7)]


def test_preemptive_priority_equal_priority_does_not_preempt():
    P = [Process("A", 0, 4, 2), Process("B", 1, 2, 2)]
    assert segs(preemptive_priority(P)) == [("A", 0, 4), ("B", 4, 6)]


def test_hrrn_picks_highest_ratio():
    P = [Process("A", 0, 3), Process("B", 1, 6), Process("C", 2, 2)]
    assert [g[0] for g in hrrn(P)] == ["A", "C", "B"]


def test_hrrn_prevents_starvation_vs_sjf():
    # a long job waiting a long time eventually beats fresh short jobs
    P = [Process("L", 0, 1), Process("Long", 1, 6)] + [Process(f"s{i}", 2 + 2 * i, 2) for i in range(4)]
    order = [g[0] for g in hrrn(P)]
    assert order.index("Long") < order.index("s3")


def test_mlfq_demotion_and_preemption():
    assert segs(mlfq([Process("A", 0, 7)])) == [("A", 0, 7)]
    P = [Process("A", 0, 10), Process("B", 3, 1)]
    assert segs(mlfq(P)) == [("A", 0, 3), ("B", 3, 4), ("A", 4, 11)]


def test_aging_rescues_starving_script():
    P = [Process("Blocker", 0, 4, 1), Process("Routine", 1, 3, 5)] + \
        [Process(f"Alert{i}", 2 + i, 3, 1) for i in range(3)]
    plain = [g[0] for g in priority(P)]
    aged = [g[0] for g in priority(P, aging=True, threshold=2)]
    assert plain[-1] == "Routine"
    assert aged.index("Routine") < plain.index("Routine")


def test_cs_overhead_inserted_only_on_preemption():
    P = [Process("A", 0, 5), Process("B", 1, 1)]
    g = srtf(P, cs_cost=1)
    names = [x[0] for x in g]
    assert g == [("A", 0, 1), ("CS", 1, 2), ("B", 2, 3), ("A", 3, 7)]
    assert srtf(P) == [("A", 0, 1), ("B", 1, 2), ("A", 2, 6)]
    # finishing a script then starting the next costs nothing
    assert "CS" not in [x[0] for x in srtf([Process("A", 0, 2), Process("B", 0, 2)], cs_cost=1)]
    rows = compute_metrics(P, g)
    assert rows["A"]["CT"] == 7  # 6 cycles of work + 1 cycle of overhead


@pytest.mark.parametrize("name", ALL_NAMES)
def test_every_algorithm_is_complete_and_consistent(name):
    for key in PRESETS:
        P = PRESETS[key][1]
        g = run_algorithm(name, P)
        for p in P:  # every script gets exactly its burst
            assert sum(e - s for pid, s, e in g if pid == p.pid) == p.burst
        assert all(g[i][2] == g[i + 1][1] for i in range(len(g) - 1))  # no gaps/overlaps
        assert all(s >= next(p.arrival for p in P if p.pid == pid)
                   for pid, s, e in g if pid not in ("IDLE", "CS"))
