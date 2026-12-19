"""Random rounds for the arcade game: random script bundles + judging the player's pick."""
import random

from .process import Process
from .algorithms import ALGORITHMS, EXTENDED
from .engine import run_algorithm
from .metrics import compute_metrics, averages
from .game import advise

OK_MARGIN = 0.5      # a pick within this many cycles of the best average WT still counts as fine
ICE_LIMIT = 3        # a Priority-1 script must start within this many cycles of arriving


def options_for(wave):
    """The four core algorithms; MLFQ joins from wave 4."""
    return list(ALGORITHMS) + (list(EXTENDED) if wave >= 4 else [])


def _random_bundle(rng, wave):
    n = min(4 + wave // 2, 7)
    spread = min(5 + wave, 9)
    procs = [Process(f"S{i + 1}", rng.randint(0, spread // 2 + 1), rng.randint(1, spread),
                     rng.randint(1, 5)) for i in range(n)]
    if rng.random() < 0.5:                      # often at least one critical script
        procs[rng.randrange(n)].priority = 1
    return procs


def _spread_ok(procs, wave):
    """One clear best, and the other options clearly worse in different amounts."""
    wts = sorted(averages(compute_metrics(procs, run_algorithm(n, procs)))["WT"]
                 for n in options_for(wave))
    distinct = len({round(w, 1) for w in wts})
    return wts[1] - wts[0] >= 0.5 and wts[-1] - wts[0] >= 1.5 and distinct >= min(4, len(wts))


def _best_is_safe(procs, wave):
    """The best algorithm must not cause an ICE strike: a perfect pick should never be punished."""
    runs = {n: compute_metrics(procs, run_algorithm(n, procs)) for n in options_for(wave)}
    wt = {n: averages(r)["WT"] for n, r in runs.items()}
    low = min(wt.values())
    return all(not any(p.priority == 1 and runs[n][p.pid]["RT"] > ICE_LIMIT for p in procs)
               for n in wt if abs(wt[n] - low) < 1e-9)


def make_round(wave=1, seed=None):
    """A random bundle of scripts with ONE clearly best algorithm and clearly different others.
    Later waves are bigger and more spread out."""
    rng = random.Random(seed)
    procs = _random_bundle(rng, wave)
    for _ in range(600):
        if _spread_ok(procs, wave) and _best_is_safe(procs, wave):
            break
        procs = _random_bundle(rng, wave)
    return procs


def judge(procs, choice, wave=1):
    opts = options_for(wave)
    if choice not in opts:
        raise ValueError(f"Unknown option '{choice}'")
    runs = {}
    for name in opts:
        g = run_algorithm(name, procs)
        rows = compute_metrics(procs, g)
        runs[name] = (g, rows, averages(rows)["WT"])
    best_wt = min(r[2] for r in runs.values())
    best = [n for n, r in runs.items() if abs(r[2] - best_wt) < 1e-9]
    g, rows, wt = runs[choice]
    delta = wt - best_wt
    verdict = "perfect" if delta < 1e-9 else "ok" if delta <= OK_MARGIN else "bad"
    ice = [p.pid for p in procs if p.priority == 1 and rows[p.pid]["RT"] > ICE_LIMIT]
    return {"choice": choice, "avg_wt": wt, "best": best, "best_wt": best_wt, "delta": delta,
            "verdict": verdict, "ice": ice, "gantt": g, "best_gantt": runs[best[0]][0],
            "options": {n: round(r[2], 2) for n, r in runs.items()}}


def hint(procs):
    a = advise(procs)
    return {"recommended": a["recommended"], "message": a["message"], "notes": a["notes"]}
