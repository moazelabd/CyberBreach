from .algorithms import ALGORITHMS, EXTENDED
from .engine import run_algorithm
from .metrics import compute_metrics, averages


def compare_all(procs, algorithms=None, extended=False, quantum=2):
    """Run every algorithm on the same task set.

    Returns {name: {"gantt", "rows", "avg"}} where avg has TAT, WT, RT.
    extended=True adds the Extended Protocols overlay (RR, PrePriority, HRRN, MLFQ).
    """
    names = list(algorithms) if algorithms else list(ALGORITHMS) + (list(EXTENDED) if extended else [])
    out = {}
    for name in names:
        gantt = run_algorithm(name, procs, quantum=quantum)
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
