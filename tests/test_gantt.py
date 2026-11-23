from scheduler import Process, srtf, fcfs
from scheduler.gantt import plot_gantt
from scheduler.presets import PRESETS


def test_plot_saves_png(tmp_path):
    out = tmp_path / "g.png"
    plot_gantt(srtf(PRESETS["preemption"][1]), "SRTF", str(out))
    assert out.exists() and out.stat().st_size > 1000


def test_plot_with_idle(tmp_path):
    out = tmp_path / "idle.png"
    plot_gantt(fcfs([Process("A", 3, 2)]), "idle", str(out))
    assert out.exists()


def test_plot_with_context_switch(tmp_path):
    P = [Process("A", 0, 5), Process("B", 1, 1)]
    out = tmp_path / "cs.png"
    plot_gantt(srtf(P, cs_cost=1), "cs", str(out))
    assert out.exists()
