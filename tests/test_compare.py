from scheduler import Process
from scheduler.compare import compare_all, best_algorithms, comparison_table
from scheduler.presets import PRESETS


def test_compare_all_has_every_algorithm():
    r = compare_all(PRESETS["convoy"][1])
    assert set(r) == {"FCFS", "SJF", "SRTF", "Priority"}
    assert all({"TAT", "WT", "RT"} <= set(v["avg"]) for v in r.values())


def test_srtf_is_best_on_preemption_preset():
    assert "SRTF" in best_algorithms(compare_all(PRESETS["preemption"][1]))


def test_ties_return_all_best():
    # one script: every algorithm gives the same result
    assert len(best_algorithms(compare_all([Process("A", 0, 3)]))) == 4


def test_table_marks_best():
    t = comparison_table(compare_all(PRESETS["convoy"][1]))
    assert "best WT" in t and "FCFS" in t


def test_auto_picks_lowest_wt():
    from scheduler.compare import pick_best
    from scheduler.presets import PRESETS
    procs = PRESETS["preemption"][1]
    best = pick_best(procs)
    assert best in best_algorithms(compare_all(procs))
