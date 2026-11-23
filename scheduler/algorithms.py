"""CPU scheduling algorithms.

Every algorithm returns a Gantt list of (pid, start, end) segments.
Special pids: "IDLE" (nothing ready) and "CS" (context-switch overhead).
Ties are broken deterministically by arrival time, then input order (FCFS).
"""
from collections import deque
from fractions import Fraction

SPECIAL = ("IDLE", "CS")


def _order(procs):
    return {p.pid: i for i, p in enumerate(procs)}


def _gantt_add(gantt, pid, start, end):
    if gantt and gantt[-1][0] == pid and gantt[-1][2] == start:
        gantt[-1] = (pid, gantt[-1][1], end)
    else:
        gantt.append((pid, start, end))


def _non_preemptive(procs, key):
    """key(p, t) -> tuple; the ready script with the smallest key runs to completion."""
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
        p = min(ready, key=lambda x: key(x, t) + (x.arrival, order[x.pid]))
        _gantt_add(gantt, p.pid, t, t + p.burst)
        t += p.burst
        remaining.remove(p)
    return gantt


def _preemptive(procs, key, cs_cost=0, keep_running=False):
    """Cycle-by-cycle preemptive scheduler.

    key(p, remaining) -> tuple. With cs_cost > 0 every preemption (switching away
    from a script that still has work left) inserts a "CS" block of cs_cost cycles.
    keep_running=True makes a running script win ties (strictly better is required to preempt).
    """
    order = _order(procs)
    rem = {p.pid: p.burst for p in procs}
    t, gantt, last = 0, [], None
    while any(v > 0 for v in rem.values()):
        ready = [p for p in procs if p.arrival <= t and rem[p.pid] > 0]
        if not ready:
            nxt = min(p.arrival for p in procs if rem[p.pid] > 0)
            _gantt_add(gantt, "IDLE", t, nxt)
            t, last = nxt, None
            continue
        p = min(ready, key=lambda x: key(x, rem) +
                ((0 if x.pid == last else 1,) if keep_running else ()) +
                (x.arrival, order[x.pid]))
        if cs_cost and last and last != p.pid and rem[last] > 0:
            _gantt_add(gantt, "CS", t, t + cs_cost)
            t += cs_cost
        _gantt_add(gantt, p.pid, t, t + 1)
        rem[p.pid] -= 1
        t += 1
        last = p.pid
    return gantt


# --- the four core algorithms -------------------------------------------------

def fcfs(procs):
    return _non_preemptive(procs, lambda p, t: ())


def sjf(procs):
    return _non_preemptive(procs, lambda p, t: (p.burst,))


def priority(procs, aging=False, threshold=3):
    """Non-preemptive priority (lower number = more urgent).

    aging=True is the Anti-Starvation Protocol: every `threshold` cycles a script has
    waited since arrival, its effective priority number drops by 1 (never below 1).
    """
    if aging:
        return _non_preemptive(
            procs, lambda p, t: (max(1, p.priority - (t - p.arrival) // threshold),))
    return _non_preemptive(procs, lambda p, t: (p.priority,))


def srtf(procs, cs_cost=0):
    return _preemptive(procs, lambda p, rem: (rem[p.pid],), cs_cost)


ALGORITHMS = {"FCFS": fcfs, "SJF": sjf, "SRTF": srtf, "Priority": priority}


# --- extended kernel protocols ------------------------------------------------

def round_robin(procs, q=2):
    """Time-sliced: each ready script gets q cycles, then goes to the back of the queue.
    Scripts arriving during a slice are queued before the preempted one."""
    if q < 1:
        raise ValueError("time quantum must be >= 1")
    order = _order(procs)
    todo = sorted(procs, key=lambda p: (p.arrival, order[p.pid]))
    rem = {p.pid: p.burst for p in procs}
    queue, gantt, t, i = deque(), [], 0, 0

    def admit(upto):
        nonlocal i
        while i < len(todo) and todo[i].arrival <= upto:
            queue.append(todo[i])
            i += 1

    admit(0)
    while queue or i < len(todo):
        if not queue:
            _gantt_add(gantt, "IDLE", t, todo[i].arrival)
            t = todo[i].arrival
            admit(t)
            continue
        p = queue.popleft()
        run = min(q, rem[p.pid])
        _gantt_add(gantt, p.pid, t, t + run)
        t += run
        rem[p.pid] -= run
        admit(t)
        if rem[p.pid] > 0:
            queue.append(p)
    return gantt


def preemptive_priority(procs, cs_cost=0):
    """Zero-Day Interrupt Mode: a strictly more urgent arrival preempts the running script."""
    return _preemptive(procs, lambda p, rem: (p.priority,), cs_cost, keep_running=True)


def hrrn(procs):
    """Highest Response Ratio Next: (wait + burst) / burst, computed exactly with fractions."""
    return _non_preemptive(procs, lambda p, t: (-Fraction((t - p.arrival) + p.burst, p.burst),))


def mlfq(procs, quanta=(2, 4)):
    """Multilevel feedback queue: tier 1 RR q=2 -> tier 2 RR q=4 -> tier 3 FCFS.
    A script that uses its whole quantum is demoted; a new arrival in a higher tier
    preempts the running script (which goes to the back of its own tier)."""
    order = _order(procs)
    todo = sorted(procs, key=lambda p: (p.arrival, order[p.pid]))
    rem = {p.pid: p.burst for p in procs}
    levels = len(quanta) + 1
    queues = [deque() for _ in range(levels)]
    level = {p.pid: 0 for p in procs}
    gantt, t, i, running, used = [], 0, 0, None, 0

    def admit(upto):
        nonlocal i
        while i < len(todo) and todo[i].arrival <= upto:
            queues[0].append(todo[i])
            i += 1

    admit(0)
    while running or any(queues) or i < len(todo):
        if running and any(queues[:level[running.pid]]):
            queues[level[running.pid]].append(running)
            running = None
        if running is None:
            for lv in range(levels):
                if queues[lv]:
                    running, used = queues[lv].popleft(), 0
                    break
            else:
                _gantt_add(gantt, "IDLE", t, todo[i].arrival)
                t = todo[i].arrival
                admit(t)
                continue
        _gantt_add(gantt, running.pid, t, t + 1)
        rem[running.pid] -= 1
        used += 1
        t += 1
        admit(t)
        lv = level[running.pid]
        if rem[running.pid] == 0:
            running = None
        elif lv < len(quanta) and used >= quanta[lv]:
            level[running.pid] = lv + 1
            queues[lv + 1].append(running)
            running = None
    return gantt


EXTENDED = {"RR": round_robin, "PrePriority": preemptive_priority, "HRRN": hrrn, "MLFQ": mlfq}
