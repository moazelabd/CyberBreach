from scheduler import Process, fcfs, srtf
from gui.gantt_layout import layout_gantt
from scheduler.presets import PRESETS


def test_rect_count_matches_segments_and_within_width():
    g = srtf(PRESETS["preemption"][1])
    rects, ticks, height, labels = layout_gantt(g, 800)
    assert len(rects) == len(g)
    assert all(0 < r["x0"] < r["x1"] <= 800 for r in rects)
    assert len(ticks) == g[-1][2] + 1 and len(labels) == 4


def test_same_script_same_row_and_color():
    g = srtf(PRESETS["preemption"][1])
    rects = layout_gantt(g, 800)[0]
    first = [r for r in rects if r["pid"] == g[0][0]]
    assert len(first) >= 2 and len({(r["y0"], r["color"]) for r in first}) == 1


def test_idle_row_is_grey_and_last():
    rects, _, _, labels = layout_gantt(fcfs([Process("A", 3, 2)]), 600)
    assert labels[-1][1] == "IDLE"
    assert [r for r in rects if r["pid"] == "IDLE"][0]["color"] == "#555555"


def test_upto_clips_but_keeps_scale():
    g = srtf(PRESETS["preemption"][1])
    full = layout_gantt(g, 800)
    part = layout_gantt(g, 800, upto=3)
    assert max(r["end"] for r in part[0]) == 3
    assert len(part[3]) == len(full[3])
    assert layout_gantt(g, 800, upto=0)[0] == []


def test_cs_row_is_orange_and_after_scripts():
    P = [Process("A", 0, 5), Process("B", 1, 1)]
    rects, _, _, labels = layout_gantt(srtf(P, cs_cost=1), 600)
    assert labels[-1][1] == "CS"
    assert [r for r in rects if r["pid"] == "CS"][0]["color"] == "#ff8c00"
