"""CPU scheduling algorithms.

Every algorithm returns a Gantt list of (pid, start, end) segments.
Idle time is reported as pid "IDLE".
Ties are broken deterministically by arrival time, then input order (FCFS).
"""


def _order(procs):
    return {p.pid: i for i, p in enumerate(procs)}


def _gantt_add(gantt, pid, start, end):
    if gantt and gantt[-1][0] == pid and gantt[-1][2] == start:
        gantt[-1] = (pid, gantt[-1][1], end)
    else:
        gantt.append((pid, start, end))


def _non_preemptive(procs, key):
    order = _order(procs)
    remaining = sorted(procs, key=lambda p: (p.arrival, order[p.pid]))
    t, gantt = 0, []
    while remaining:
        ready = [p for p in remaining if p.arrival <= t]
        if not ready:
            nxt = min(p.arrival for p in remaining)
            _gantt_add(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        p = min(ready, key=lambda x: key(x) + (x.arrival, order[x.pid]))
        _gantt_add(gantt, p.pid, t, t + p.burst)
        t += p.burst
        remaining.remove(p)
    return gantt


def fcfs(procs):
    return _non_preemptive(procs, lambda p: ())


def sjf(procs):
    return _non_preemptive(procs, lambda p: (p.burst,))


def priority(procs):
    return _non_preemptive(procs, lambda p: (p.priority,))


def srtf(procs):
    order = _order(procs)
    rem = {p.pid: p.burst for p in procs}
    t, gantt = 0, []
    while any(v > 0 for v in rem.values()):
        ready = [p for p in procs if p.arrival <= t and rem[p.pid] > 0]
        if not ready:
            nxt = min(p.arrival for p in procs if rem[p.pid] > 0)
            _gantt_add(gantt, "IDLE", t, nxt)
            t = nxt
            continue
        p = min(ready, key=lambda x: (rem[x.pid], x.arrival, order[x.pid]))
        _gantt_add(gantt, p.pid, t, t + 1)
        rem[p.pid] -= 1
        t += 1
    return gantt


ALGORITHMS = {"FCFS": fcfs, "SJF": sjf, "SRTF": srtf, "Priority": priority}
