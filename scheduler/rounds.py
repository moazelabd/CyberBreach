"""Random rounds for the arcade game: random script bundles, a random OBJECTIVE, and judging the player's pick.

Every round has an objective, so the winning algorithm changes from round to round:
  wt  lowest average waiting time           (SRTF is provably optimal here)
  cs  same, but preemption costs 1 cycle    (SRTF pays it, so SJF often wins)
  rt  lowest average response time          (MLFQ's short quanta win; MLFQ joins at wave 4)
  p1  lowest response time of Priority-1 scripts (Priority serves them first)
"""
import random

from .process import Process
from .algorithms import ALGORITHMS, EXTENDED
from .engine import run_algorithm
from .metrics import compute_metrics, averages

OK_MARGIN = 0.5      # a pick within this many units of the best value still counts as fine
ICE_LIMIT = 3        # a Priority-1 script must start within this many cycles of arriving

OBJECTIVES = {
    "wt": {"text": "Lowest average WAITING time", "unit": "average waiting"},
    "cs": {"text": "REALISTIC KERNEL: every preemption costs 1 cycle (SRTF pays it). Lowest average WAITING time",
           "unit": "average waiting (with switch cost)"},
    "rt": {"text": "Lowest average RESPONSE time (how soon every script first gets the CPU)",
           "unit": "average response"},
    "p1": {"text": "Lowest average RESPONSE time of the Priority-1 (critical) scripts",
           "unit": "Priority-1 response"},
}


def options_for(wave):
    """The four core algorithms; MLFQ joins from wave 4."""
    return list(ALGORITHMS) + (list(EXTENDED) if wave >= 4 else [])


def _pick_objective(rng, wave):
    keys, weights = (["wt", "cs", "p1"], [3, 4, 4]) if wave < 4 else (["wt", "cs", "p1", "rt"], [2, 3, 3, 4])
    return rng.choices(keys, weights)[0]


def _random_bundle(rng, wave, need_p1=False):
    n = min(4 + wave // 2, 7)
    spread = min(5 + wave, 9)
    procs = [Process(f"S{i + 1}", rng.randint(0, spread // 2 + 1), rng.randint(1, spread),
                     rng.randint(1, 5)) for i in range(n)]
    if need_p1 or rng.random() < 0.5:           # often at least one critical script
        procs[rng.randrange(n)].priority = 1
    return procs


def _runs(procs, wave, objective):
    """{algorithm: (gantt, rows, value)} where value is the number the objective minimises."""
    runs = {}
    for name in options_for(wave):
        g = run_algorithm(name, procs, cs_cost=1 if objective == "cs" else 0)
        rows = compute_metrics(procs, g)
        if objective == "rt":
            value = averages(rows)["RT"]
        elif objective == "p1":
            p1 = [r["RT"] for r in rows.values() if r["priority"] == 1]
            value = sum(p1) / len(p1) if p1 else 0.0
        else:
            value = averages(rows)["WT"]
        runs[name] = (g, rows, value)
    return runs


def _ice(procs, rows):
    return [p.pid for p in procs if p.priority == 1 and rows[p.pid]["RT"] > ICE_LIMIT]


def _round_ok(procs, wave, objective):
    """One clear best, the others clearly worse, and the best never causes an ICE strike."""
    runs = _runs(procs, wave, objective)
    vals = sorted(r[2] for r in runs.values())
    if not (vals[1] - vals[0] >= 0.5 and vals[-1] - vals[0] >= 1.5):
        return False
    if objective in ("wt", "cs") and len({round(v, 1) for v in vals}) < min(4, len(vals)):
        return False
    low = vals[0]
    return all(not _ice(procs, runs[n][1]) for n in runs if abs(runs[n][2] - low) < 1e-9)


def make_round_full(wave=1, seed=None):
    """{'procs': [...], 'objective': key}: random scripts with ONE clearly best algorithm for the objective."""
    rng = random.Random(seed)
    objective = _pick_objective(rng, wave)
    procs = _random_bundle(rng, wave, need_p1=objective == "p1")
    for i in range(700):
        if i == 450:                            # this objective is hard to satisfy for this bundle size: fall back
            objective = "wt"
        if _round_ok(procs, wave, objective):
            break
        procs = _random_bundle(rng, wave, need_p1=objective == "p1")
    return {"procs": procs, "objective": objective}


def make_round(wave=1, seed=None):
    return make_round_full(wave, seed)["procs"]


def judge(procs, choice, wave=1, objective="wt"):
    opts = options_for(wave)
    if choice not in opts:
        raise ValueError(f"Unknown option '{choice}'")
    if objective not in OBJECTIVES:
        raise ValueError(f"Unknown objective '{objective}'")
    runs = _runs(procs, wave, objective)
    best_val = min(r[2] for r in runs.values())
    best = [n for n, r in runs.items() if abs(r[2] - best_val) < 1e-9]
    g, rows, val = runs[choice]
    delta = val - best_val
    verdict = "perfect" if delta < 1e-9 else "ok" if delta <= OK_MARGIN else "bad"
    return {"choice": choice, "avg_wt": val, "best": best, "best_wt": best_val, "delta": delta,
            "verdict": verdict, "ice": _ice(procs, rows), "gantt": g, "best_gantt": runs[best[0]][0],
            "objective": objective, "unit": OBJECTIVES[objective]["unit"],
            "options": {n: round(r[2], 2) for n, r in runs.items()}}


WHY = {
    "wt": "SRTF is optimal for average waiting time when switching is free.",
    "cs": "Every preemption wastes a cycle, so fewer switches can beat SRTF.",
    "rt": "Short time slices let every script start early.",
    "p1": "Critical scripts should be served before everything else.",
}


def hint(procs, wave=1, objective="wt"):
    runs = _runs(procs, wave, objective)
    best_val = min(r[2] for r in runs.values())
    best = [n for n, r in runs.items() if abs(r[2] - best_val) < 1e-9][0]
    return {"recommended": best,
            "message": f"Try {best}: {best_val:.2f} {OBJECTIVES[objective]['unit']}. {WHY[objective]}",
            "notes": []}
