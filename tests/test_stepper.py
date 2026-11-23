from scheduler import Process, fcfs, srtf
from scheduler.stepper import Stepper, timeline
from scheduler.presets import PRESETS

P = PRESETS["preemption"][1]  # Decrypt(0,8) Bypass(1,4) Anti(2,2) Wipe(3,1)


def make(alg=srtf, procs=P):
    return Stepper(procs, alg(procs))


def test_timeline_length_is_total_burst():
    assert len(timeline(srtf(P))) == sum(p.burst for p in P)


def test_step_advances_and_finishes():
    s = make()
    for _ in range(s.total):
        s.step()
    assert s.finished and s.step() == []
    assert all(v["status"] == "DONE" and v["remaining"] == 0 for v in s.pcb_state().values())


def test_srtf_preemption_logged_at_exact_cycle():
    s = make()
    log = []
    while not s.finished:
        log += s.step()
    assert "cycle 1: Decrypt_Vault.sh PREEMPTED by Bypass.exe" in log
    assert "cycle 2: Bypass.exe PREEMPTED by Anti_Trace.py" in log


def test_pcb_states_midway():
    s = make()
    s.step()  # cycle 0 done, cycle 1 will run Bypass
    st = s.pcb_state()
    assert st["Decrypt_Vault.sh"] == {"status": "PREEMPTED", "remaining": 7, "executed": 1}
    assert st["Bypass.exe"]["status"] == "RUNNING"
    assert st["Anti_Trace.py"]["status"] == "NOT_ARRIVED"


def test_non_preemptive_never_preempts():
    s = make(fcfs)
    log = []
    while not s.finished:
        log += s.step()
        assert all(v["status"] != "PREEMPTED" for v in s.pcb_state().values())
    assert not any("PREEMPTED" in l for l in log)


def test_reset_and_idle():
    s = make(fcfs, [Process("A", 2, 1)])
    assert s.step() == ["cycle 0: CPU idle"]
    s.reset()
    assert s.t == 0


def test_context_switch_blocks_are_stepped_and_logged():
    P = [Process("A", 0, 5), Process("B", 1, 1)]
    s = Stepper(P, srtf(P, cs_cost=1))
    log = []
    while not s.finished:
        log += s.step()
    assert "cycle 1: context switch (overhead)" in log
    assert "cycle 1: A PREEMPTED (saving context)" in log
    assert not any("PREEMPTED by CS" in l for l in log)
