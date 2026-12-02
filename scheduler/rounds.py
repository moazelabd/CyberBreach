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


def make_round(wave=1, seed=None):
    """A random bundle of scripts. Later waves are bigger and more spread out."""
    rng = random.Random(seed)
    n = min(3 + wave // 2, 6)
    spread = min(4 + wave, 9)
    procs = []
    for i in range(n):
        procs.append(Process(f"S{i + 1}", rng.randint(0, spread // 2 + 1),
                             rng.randint(1, spread), rng.randint(1, 5)))
    if rng.random() < 0.5:                      # often at least one critical script
        procs[rng.randrange(n)].priority = 1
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
