from .algorithms import ALGORITHMS, EXTENDED
from .engine import run_algorithm
from .metrics import compute_metrics, averages


AUTO = "Auto (Best)"


def pick_best(procs, aging=False, cs_cost=0):
    """Name of the core algorithm with the lowest average waiting time (ties: first in FCFS, SJF, SRTF, Priority order)."""
    best, low = None, None
    for name in ALGORITHMS:
        wt = averages(compute_metrics(procs, run_algorithm(name, procs, aging=aging, cs_cost=cs_cost)))["WT"]
        if low is None or wt < low - 1e-9:
            best, low = name, wt
    return best


def compare_all(procs, algorithms=None, extended=False):
    """Run every algorithm on the same task set.

    Returns {name: {"gantt", "rows", "avg"}} where avg has TAT, WT, RT.
    extended=True adds the Extended Protocols overlay (MLFQ).
    """
    names = list(algorithms) if algorithms else list(ALGORITHMS) + (list(EXTENDED) if extended else [])
    out = {}
    for name in names:
        gantt = run_algorithm(name, procs)
        rows = compute_metrics(procs, gantt)
        out[name] = {"gantt": gantt, "rows": rows, "avg": averages(rows)}
    return out


def best_algorithms(results, metric="WT"):
    """Names of all algorithms tied for the lowest average of `metric`."""
    low = min(r["avg"][metric] for r in results.values())
    return [n for n, r in results.items() if abs(r["avg"][metric] - low) < 1e-9]


def comparison_table(results):
    lines = [f"{'Algorithm':<10}{'Avg TAT':>9}{'Avg WT':>9}{'Avg RT':>9}"]
    best = best_algorithms(results)
    for name, r in results.items():
        a = r["avg"]
        mark = "  <- best WT" if name in best else ""
        lines.append(f"{name:<10}{a['TAT']:>9.2f}{a['WT']:>9.2f}{a['RT']:>9.2f}{mark}")
    return "\n".join(lines)
