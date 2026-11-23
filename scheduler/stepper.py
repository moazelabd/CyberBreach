"""Single-cycle stepping over a finished schedule (the 'Bullet-Time' stepper).

Statuses: NOT_ARRIVED, READY, RUNNING, PREEMPTED, DONE.
PREEMPTED = started earlier, has work left, but is not on the CPU now.
"""


from .algorithms import SPECIAL


def timeline(gantt):
    """Expand (pid, start, end) segments into one pid per cycle."""
    cycles = []
    for pid, start, end in gantt:
        cycles.extend([pid] * (end - start))
    return cycles


class Stepper:
    def __init__(self, procs, gantt):
        self.procs = procs
        self.gantt = gantt
        self.cycles = timeline(gantt)
        self.t = 0

    @property
    def total(self):
        return len(self.cycles)

    @property
    def finished(self):
        return self.t >= self.total

    def step(self):
        """Advance one cycle. Returns the log lines produced by that cycle."""
        if self.finished:
            return []
        self.t += 1
        return self.events_at(self.t - 1)

    def reset(self):
        self.t = 0

    def events_at(self, c):
        """Log lines for cycle c: what ran, and who got preempted (with the exact cycle)."""
        pid = self.cycles[c]
        label = {"IDLE": "CPU idle", "CS": "context switch (overhead)"}.get(pid, f"{pid} running")
        lines = [f"cycle {c}: {label}"]
        if c > 0:
            prev = self.cycles[c - 1]
            if prev not in SPECIAL and prev != pid and self._remaining(prev, c) > 0:
                if pid == "IDLE":
                    lines.append(f"cycle {c}: {prev} suspended (CPU idle)")
                elif pid == "CS":
                    lines.append(f"cycle {c}: {prev} PREEMPTED (saving context)")
                else:
                    lines.append(f"cycle {c}: {prev} PREEMPTED by {pid}")
        return lines

    def _remaining(self, pid, t):
        burst = next(p.burst for p in self.procs if p.pid == pid)
        return burst - sum(1 for x in self.cycles[:t] if x == pid)

    def pcb_state(self):
        """Per-script state after self.t cycles: {pid: {status, remaining, executed}}."""
        running = self.cycles[self.t] if self.t < self.total else None
        state = {}
        for p in self.procs:
            executed = sum(1 for x in self.cycles[:self.t] if x == p.pid)
            remaining = p.burst - executed
            if remaining == 0:
                status = "DONE"
            elif running == p.pid:
                status = "RUNNING"
            elif executed > 0:
                status = "PREEMPTED"
            elif p.arrival <= self.t:
                status = "READY"
            else:
                status = "NOT_ARRIVED"
            state[p.pid] = {"status": status, "remaining": remaining, "executed": executed}
        return state
