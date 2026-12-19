from .algorithms import ALGORITHMS, EXTENDED
from .engine import run_algorithm
from .metrics import compute_metrics, averages


AUTO = "Auto (Best)"


def pick_best(procs, aging=False, cs_cost=0, mission=None):
    """Algorithm Auto should run.

    No mission: the core algorithm with the lowest average waiting time.
    With a mission ({"wt_limit", "ice_limit"}): MLFQ is also considered, and an algorithm that
    survives BOTH defenses (Trace < 100% and no ICE lockdown) beats any that does not; among
    equals the lowest average waiting time wins. Ties keep the FCFS, SJF, SRTF, Priority order.
    """
    from .game import evaluate
    names = list(ALGORITHMS) + (list(EXTENDED) if mission else [])
    best, best_key = None, None
    for name in names:
        g = run_algorithm(name, procs, aging=aging, cs_cost=cs_cost)
        wt = averages(compute_metrics(procs, g))["WT"]
        failed = 0
        if mission:
            failed = 0 if evaluate(procs, g, mission["wt_limit"], mission["ice_limit"])["passed"] else 1
        key = (failed, wt)
        if best_key is None or key[0] < best_key[0] or (key[0] == best_key[0] and key[1] < best_key[1] - 1e-9):
            best, best_key = name, key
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
