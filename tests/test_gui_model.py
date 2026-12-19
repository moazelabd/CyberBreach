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


def test_extended_options_flow_through():
    t = TaskTable()
    t.load_preset("preemption")
    assert "CS" in [x[0] for x in t.run("SRTF", cs_cost=1)[0]]


def test_score_with_mission_and_srank():
    t = TaskTable()
    t.load_preset("dual_hazard")
    g, _, avg = t.run("SRTF")
    s = t.score(g, avg)
    assert s["mission"]["ice"] == ["Anti_Trace.py"] and not s["mission"]["passed"]
    assert s["rank"]["rank"] == "S"  # SRTF is the minimum-waiting-time core algorithm
    g, _, avg = t.run("MLFQ")
    assert t.score(g, avg)["mission"]["passed"]


def test_custom_scripts_have_no_mission_but_still_rank():
    t = TaskTable()
    t.add("A", "0", "5")
    t.add("B", "1", "1")
    g, _, avg = t.run("FCFS")
    s = t.score(g, avg)
    assert s["mission"] is None and s["rank"]["rank"] in "SABC"


def test_advice_and_autopsy_through_model():
    t = TaskTable()
    with pytest.raises(ValueError):
        t.advice()
    t.load_preset("convoy")
    assert t.advice()["recommended"] == "SRTF"
    g, _, _ = t.run("FCFS")
    assert t.autopsy(g, "Ping.sh")["wait"] == 9


def test_auto_runs_best_algorithm():
    from gui.model import TaskTable, AUTO
    t = TaskTable(); t.load_preset("preemption")
    gantt, rows, avg = t.run(AUTO)
    assert t.chosen == "SRTF"
    assert avg["WT"] == t.run("SRTF")[2]["WT"]


def test_auto_survives_every_mission():
    from gui.model import TaskTable, AUTO
    from scheduler.presets import MISSIONS
    for key in MISSIONS:
        t = TaskTable(); t.load_preset(key)
        gantt, rows, avg = t.run(AUTO)
        assert t.score(gantt, avg)["mission"]["passed"], (key, t.chosen)
    t = TaskTable(); t.load_preset("dual_hazard"); t.run(AUTO)
    assert t.chosen == "MLFQ"
