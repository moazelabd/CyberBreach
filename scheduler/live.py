"""Mid-Breach Hot-Swap mode: a live run where threats appear mid-execution and the
player may switch the scheduling policy at any cycle before the Trace Meter hits 100%.

Semantics of a swap: it takes effect at the next cycle. Preemptive policies re-decide
every cycle; non-preemptive ones let the running script finish first.
"""
from fractions import Fraction

POLICIES = ("FCFS", "SJF", "SRTF", "Priority", "PrePriority", "HRRN")
PREEMPTIVE = ("SRTF", "PrePriority")


class LiveSession:
    def __init__(self, procs, algorithm="FCFS", injections=None, wt_limit=5.0):
        self.procs = list(procs)
        self.injections = {c: list(v) for c, v in (injections or {}).items()}
        self.wt_limit = wt_limit
        self.t = 0
        self.rem = {p.pid: p.burst for p in self.procs}
        self.done_at = {}
        self.running = None
        self.timeline = []
        self.log = []
        self.algorithm = None
        self.set_algorithm(algorithm)
        self._inject()

    # -- control ----------------------------------------------------------
    def set_algorithm(self, name):
        if name not in POLICIES:
            raise ValueError(f"Live mode supports: {', '.join(POLICIES)}")
        if name != self.algorithm:
            self.algorithm = name
            self.log.append(f"cycle {self.t}: policy hot-swapped to {name}")

    def _inject(self):
        for p in self.injections.pop(self.t, []):
            if p.pid in self.rem:
                raise ValueError(f"duplicate script {p.pid}")
            self.procs.append(p)
            self.rem[p.pid] = p.burst
            self.log.append(f"cycle {self.t}: ALERT - {p.pid} injected (burst {p.burst}, priority {p.priority})")

    # -- state ------------------------------------------------------------
    @property
    def ready(self):
        return [p for p in self.procs if p.arrival <= self.t and self.rem[p.pid] > 0]

    def _waiting(self, p):
        if p.arrival > self.t:
            return 0
        executed = p.burst - self.rem[p.pid]
        return (self.done_at.get(p.pid, self.t) - p.arrival) - executed

    @property
    def avg_wait(self):
        arrived = [p for p in self.procs if p.arrival <= self.t]
        return sum(self._waiting(p) for p in arrived) / len(arrived) if arrived else 0.0

    @property
    def trace(self):
        return min(100, round(100 * self.avg_wait / self.wt_limit))

    @property
    def finished(self):
        return all(v == 0 for v in self.rem.values()) and not self.injections

    @property
    def lost(self):
        return self.trace >= 100

    @property
    def won(self):
        return self.finished and not self.lost

    # -- one cycle --------------------------------------------------------
    def _key(self, p):
        a = self.algorithm
        if a == "FCFS":
            return ()
        if a == "SJF":
            return (p.burst,)
        if a == "SRTF":
            return (self.rem[p.pid],)
        if a in ("Priority", "PrePriority"):
            return (p.priority,)
        return (-Fraction((self.t - p.arrival) + p.burst, p.burst),)  # HRRN

    def _pick(self):
        ready = self.ready
        if not ready:
            return None
        if self.running and self.rem[self.running.pid] > 0 and self.algorithm not in PREEMPTIVE + ("PrePriority",):
            return self.running
        order = {p.pid: i for i, p in enumerate(self.procs)}
        return min(ready, key=lambda p: self._key(p) +
                   (0 if self.running and p.pid == self.running.pid else 1,) +
                   (p.arrival, order[p.pid]))

    def step(self):
        """Advance one cycle. Returns this cycle's log lines."""
        if self.finished or self.lost:
            return []
        start = len(self.log)
        p = self._pick()
        if p is None:
            self.timeline.append("IDLE")
            self.running = None
        else:
            if self.running and self.running.pid != p.pid and self.rem[self.running.pid] > 0:
                self.log.append(f"cycle {self.t}: {self.running.pid} PREEMPTED by {p.pid}")
            self.running = p
            self.rem[p.pid] -= 1
            self.timeline.append(p.pid)
            if self.rem[p.pid] == 0:
                self.done_at[p.pid] = self.t + 1
        self.t += 1
        self._inject()
        if self.lost:
            self.log.append(f"cycle {self.t}: TRACE COMPLETE - firewall trace reached 100%")
        elif self.finished:
            self.log.append(f"cycle {self.t}: BREACH SUCCESSFUL - trace at {self.trace}%")
        return self.log[start:]
