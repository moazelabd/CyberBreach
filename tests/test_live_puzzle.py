import pytest
from scheduler import Process
from scheduler.live import LiveSession
from scheduler.puzzle import attempt, LEVELS


def run(s, swap_at=None, to=None):
    while not (s.finished or s.lost):
        if swap_at is not None and s.t == swap_at:
            s.set_algorithm(to)
        s.step()
    return s


def mission():
    base = [Process("Bulk.exe", 0, 6, 4), Process("Ping.sh", 1, 1, 5), Process("Scan.py", 2, 2, 4)]
    inj = {3: [Process("Anti_Trace.py", 3, 3, 1)], 5: [Process("Wipe.sh", 5, 1, 5)]}
    return base, inj


def test_injection_happens_mid_run_and_is_logged():
    base, inj = mission()
    s = run(LiveSession(base, "FCFS", inj, wt_limit=100))
    assert any("ALERT - Anti_Trace.py injected" in l for l in s.log)
    assert "Anti_Trace.py" in s.done_at and s.finished


def test_hot_swap_changes_outcome_and_is_logged():
    base, inj = mission()
    stay = run(LiveSession(base, "FCFS", inj, wt_limit=100))
    swap = run(LiveSession(base, "FCFS", inj, wt_limit=100), swap_at=3, to="SRTF")
    assert any("hot-swapped to SRTF" in l for l in swap.log)
    assert swap.avg_wait < stay.avg_wait


def test_preemption_only_for_preemptive_policy():
    base = [Process("Long", 0, 6, 3)]
    inj = {2: [Process("Urgent", 2, 1, 1)]}
    fc = run(LiveSession(base, "FCFS", inj, wt_limit=100))
    assert not any("PREEMPTED" in l for l in fc.log)
    pp = run(LiveSession(base, "PrePriority", inj, wt_limit=100))
    assert any("Long PREEMPTED by Urgent" in l for l in pp.log)


def test_trace_meter_loss_stops_the_run():
    base, inj = mission()
    s = run(LiveSession(base, "FCFS", inj, wt_limit=1.0))
    assert s.lost and not s.won and s.step() == []


def test_win_requires_finishing_below_100():
    base, inj = mission()
    s = run(LiveSession(base, "SRTF", inj, wt_limit=100))
    assert s.won and s.trace < 100


def test_invalid_policy():
    with pytest.raises(ValueError):
        LiveSession([Process("A", 0, 1)]).set_algorithm("RR")


def test_puzzle_without_decoys_fails_and_with_decoys_wins():
    assert attempt(1, [])["success"] is False
    ok = attempt(1, [(2, 2), (3, 2)])
    assert ok["valid"] and ok["success"] and ok["purge_ct"] == 13
    assert attempt(2, [(3, 3), (4, 3)])["success"]


def test_puzzle_validates_decoys():
    assert not attempt(1, [(0, 1)] * 3)["valid"]
    assert not attempt(1, [(0, 3)])["valid"]
    assert not attempt(1, [(-1, 1)])["valid"]


def test_one_decoy_is_not_enough_on_level_1():
    best = max(attempt(1, [(a, 2)])["purge_ct"] for a in range(0, 6))
    assert best < LEVELS[1]["target"]
