import pytest
from gui.model import TaskTable


def test_add_and_duplicate():
    t = TaskTable()
    t.add("A", "0", "3", "2")
    assert len(t.procs) == 1
    with pytest.raises(ValueError):
        t.add("A", "1", "2")


def test_invalid_input_not_added():
    t = TaskTable()
    with pytest.raises(ValueError):
        t.add("A", "0", "0")
    assert t.procs == []


def test_remove_clear_preset():
    t = TaskTable()
    t.load_preset("convoy")
    n = len(t.procs)
    t.remove(t.procs[0].pid)
    assert len(t.procs) == n - 1
    t.clear()
    assert t.procs == []


def test_run_returns_metrics_and_requires_tasks():
    t = TaskTable()
    with pytest.raises(ValueError):
        t.run("FCFS")
    t.load_preset("preemption")
    gantt, rows, avg = t.run("SRTF")
    assert gantt and set(avg) == {"TAT", "WT", "RT"} and len(rows) == len(t.procs)
