import pytest
from scheduler import Process, run_algorithm, compute_metrics, averages
from scheduler.compare import compare_all, best_algorithms
from scheduler.game import evaluate, grade, advise, autopsy, BADGE
from scheduler.presets import PRESETS, MISSIONS


def play(key, algo, **kw):
    P = PRESETS[key][1]
    g = run_algorithm(algo, P, **kw)
    m = MISSIONS[key]
    return P, g, evaluate(P, g, m["wt_limit"], m["ice_limit"])


def test_trace_meter_scales_with_waiting_time():
    _, _, good = play("convoy", "SRTF")
    _, _, bad = play("convoy", "FCFS")
    assert good["trace"] < bad["trace"] and good["passed"] and bad["trace_failed"]


def test_trace_is_capped_at_100():
    P = [Process("A", 0, 50), Process("B", 0, 50)]
    r = evaluate(P, run_algorithm("FCFS", P), wt_limit=1, ice_limit=99)
    assert r["trace"] == 100


def test_ice_triggers_on_slow_priority1():
    _, _, r = play("dual_hazard", "SRTF")
    assert r["ice"] == ["Anti_Trace.py"] and not r["passed"]


def test_dual_hazard_no_core_algorithm_survives_but_mlfq_does():
    survivors = [a for a in ("FCFS", "SJF", "SRTF", "Priority")
                 if play("dual_hazard", a)[2]["passed"]]
    assert survivors == []
    assert play("dual_hazard", "MLFQ")[2]["passed"]


def test_srtf_beats_trace_priority_beats_ice():
    assert play("dual_hazard", "SRTF")[2]["trace"] < 100
    assert play("dual_hazard", "Priority")[2]["ice"] == []
    assert play("dual_hazard", "Priority")[2]["trace_failed"]


def test_srank_only_for_minimum_waiting_time():
    P = PRESETS["preemption"][1]
    best = averages(compute_metrics(P, run_algorithm("SRTF", P)))["WT"]
    g = grade(P, best)
    assert g["rank"] == "S" and g["badge"] == BADGE
    worse = averages(compute_metrics(P, run_algorithm("FCFS", P)))["WT"]
    assert grade(P, worse)["rank"] != "S" and grade(P, worse)["badge"] is None


def test_advisor_matches_benchmark_and_explains():
    P = PRESETS["convoy"][1]
    a = advise(P)
    assert a["recommended"] == best_algorithms(compare_all(P))[0] == "SRTF"
    assert any("Convoy effect" in n for n in a["notes"])
    assert any("Priority-1" in n for n in advise(PRESETS["dual_hazard"][1])["notes"])


def test_autopsy_identifies_blocker_and_improvement():
    P = PRESETS["convoy"][1]
    a = autopsy(P, "FCFS")
    assert a["pid"] == "Siphon.bin" and a["wait"] == 10
    assert a["blockers"]["Brute_Force.exe"] == 7
    assert a["best"] == "SRTF" and a["reduction_pct"] > 50
    one = autopsy(P, "FCFS", pid="Ping.sh")
    assert one["pid"] == "Ping.sh" and one["wait"] == 9


def test_autopsy_when_already_best():
    P = PRESETS["convoy"][1]
    assert autopsy(P, "SRTF")["reduction_pct"] == 0
    assert "No core algorithm" in autopsy(P, "SRTF")["text"]


def test_extended_overlay_in_comparison():
    r = compare_all(PRESETS["convoy"][1], extended=True)
    assert set(r) == {"FCFS", "SJF", "SRTF", "Priority", "MLFQ"}


def test_perfect_pick_never_causes_ice():
    from scheduler.rounds import make_round_full, judge
    for wave in (1, 3, 6):
        for i in range(40):
            r = make_round_full(wave, f"t{i}")
            for b in judge(r["procs"], "FCFS", wave, r["objective"])["best"]:
                assert not judge(r["procs"], b, wave, r["objective"])["ice"]


def test_objectives_change_the_winner():
    from scheduler.rounds import make_round_full, judge
    seen = {}
    for i in range(80):
        for wave in (1, 5):
            r = make_round_full(wave, f"o{i}")
            seen.setdefault(r["objective"], set()).update(judge(r["procs"], "FCFS", wave, r["objective"])["best"])
            for b in judge(r["procs"], "FCFS", wave, r["objective"])["best"]:
                assert not judge(r["procs"], b, wave, r["objective"])["ice"]
    assert set(seen) == {"wt", "cs", "rt", "p1"}
    assert seen["wt"] == {"SRTF"} and "MLFQ" in seen["rt"] and "SJF" in seen["cs"] and "Priority" in seen["p1"]
