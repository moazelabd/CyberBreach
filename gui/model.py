"""GUI state and logic with no tkinter dependency (so it can be unit tested)."""
from scheduler.input import parse_process
from scheduler.presets import PRESETS, MISSIONS
from scheduler.engine import run_algorithm, ALL_NAMES
from scheduler.compare import AUTO, pick_best
from scheduler.metrics import compute_metrics, averages
from scheduler.game import evaluate, grade, advise, autopsy


class TaskTable:
    """The list of scripts the player has queued, plus the current mission limits."""

    def __init__(self):
        self.procs = []
        self.mission = None  # key into MISSIONS, or None for custom scripts

    def add(self, pid, arrival, burst, priority="5"):
        """Validate raw strings and add a script. Raises ValueError with a clear message."""
        proc = parse_process(pid, arrival, burst, priority)
        if any(p.pid == proc.pid for p in self.procs):
            raise ValueError(f"A script named '{proc.pid}' already exists")
        self.procs.append(proc)
        self.mission = None
        return proc

    def remove(self, pid):
        self.procs = [p for p in self.procs if p.pid != pid]
        self.mission = None

    def clear(self):
        self.procs = []
        self.mission = None

    def load_preset(self, key):
        self.procs = list(PRESETS[key][1])
        self.mission = key if key in MISSIONS else None

    def run(self, algorithm, aging=False, cs_cost=0):
        """Run one algorithm (or AUTO = the best core one). Returns (gantt, rows, avg); self.chosen = name used."""
        if algorithm == AUTO:
            algorithm = pick_best(self.procs, aging=aging, cs_cost=cs_cost,
                                  mission=MISSIONS.get(self.mission))
        self.chosen = algorithm
        gantt = run_algorithm(algorithm, self.procs, aging=aging, cs_cost=cs_cost)
        rows = compute_metrics(self.procs, gantt)
        return gantt, rows, averages(rows)

    def score(self, gantt, avg):
        """Trace meter + ICE (if a mission is loaded) and S-Rank. Returns a dict."""
        out = {"mission": None, "rank": grade(self.procs, avg["WT"])}
        if self.mission:
            m = MISSIONS[self.mission]
            out["mission"] = evaluate(self.procs, gantt, m["wt_limit"], m["ice_limit"])
        return out

    def advice(self):
        if not self.procs:
            raise ValueError("Add at least one script first")
        return advise(self.procs)

    def autopsy(self, gantt, pid):
        return autopsy(self.procs, pid=pid, gantt=gantt)


__all__ = ["TaskTable", "ALL_NAMES", "AUTO"]
