"""GUI state and logic with no tkinter dependency (so it can be unit tested)."""
from scheduler.input import parse_process
from scheduler.presets import PRESETS
from scheduler.algorithms import ALGORITHMS
from scheduler.metrics import compute_metrics, averages


class TaskTable:
    """The list of scripts the player has queued."""

    def __init__(self):
        self.procs = []

    def add(self, pid, arrival, burst, priority="5"):
        """Validate raw strings and add a script. Raises ValueError with a clear message."""
        proc = parse_process(pid, arrival, burst, priority)
        if any(p.pid == proc.pid for p in self.procs):
            raise ValueError(f"A script named '{proc.pid}' already exists")
        self.procs.append(proc)
        return proc

    def remove(self, pid):
        self.procs = [p for p in self.procs if p.pid != pid]

    def clear(self):
        self.procs = []

    def load_preset(self, key):
        self.procs = list(PRESETS[key][1])

    def run(self, algorithm):
        """Run one algorithm. Returns (gantt, rows, avg)."""
        if not self.procs:
            raise ValueError("Add at least one script first")
        gantt = ALGORITHMS[algorithm](self.procs)
        rows = compute_metrics(self.procs, gantt)
        return gantt, rows, averages(rows)
