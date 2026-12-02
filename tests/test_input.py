import pytest
from scheduler.input import parse_process
from scheduler.presets import PRESETS
from scheduler import ALGORITHMS, compute_metrics, averages


@pytest.mark.parametrize("args", [
    ("", "0", "3"), ("A", "-1", "3"), ("A", "0", "0"), ("A", "0", ""),
    ("A", "x", "3"), ("A", "0", "3", "0"),
])
def test_invalid(args):
    with pytest.raises(ValueError):
        parse_process(*args)


def test_valid():
    p = parse_process("A", "0", "3", "2")
    assert (p.arrival, p.burst, p.priority) == (0, 3, 2)


def test_presets_show_expected_tradeoffs():
    def wt(name, alg):
        procs = PRESETS[name][1]
        return averages(compute_metrics(procs, ALGORITHMS[alg](procs)))["WT"]
    assert wt("convoy", "SJF") < wt("convoy", "FCFS")
    assert wt("preemption", "SRTF") < wt("preemption", "FCFS")

    procs = PRESETS["starvation"][1]
    def routine_wt(alg):
        return compute_metrics(procs, ALGORITHMS[alg](procs))["Routine_Siphon.bin"]["WT"]
    assert routine_wt("Priority") > routine_wt("FCFS")
