"""'Reverse-Hack' sandbox puzzles: the mainframe's algorithm is locked; the player may only
inject decoy scripts (arrival + burst) to delay the hostile purge."""
from .process import Process
from .engine import run_algorithm
from .metrics import compute_metrics

LEVELS = {
    1: {"title": "SJF is watching: pad the queue with tiny decoys",
        "algorithm": "SJF", "purge": "Purge.exe", "target": 12, "max_decoys": 2, "max_burst": 2,
        "procs": [Process("Base_Sync.sh", 0, 4, 3), Process("Purge.exe", 1, 5, 1)]},
    2: {"title": "FCFS queue: get in line before the purge",
        "algorithm": "FCFS", "purge": "Purge.exe", "target": 14, "max_decoys": 2, "max_burst": 3,
        "procs": [Process("Base_Sync.sh", 0, 6, 3), Process("Purge.exe", 5, 3, 1)]},
}


def attempt(level, decoys):
    """decoys: list of (arrival, burst). Returns {valid, error, purge_ct, success, gantt}."""
    cfg = LEVELS[level]
    if len(decoys) > cfg["max_decoys"]:
        return {"valid": False, "error": f"at most {cfg['max_decoys']} decoys"}
    procs = list(cfg["procs"])
    for i, (arrival, burst) in enumerate(decoys, 1):
        if arrival < 0 or not 1 <= burst <= cfg["max_burst"]:
            return {"valid": False,
                    "error": f"decoy {i}: arrival >= 0 and burst between 1 and {cfg['max_burst']}"}
        procs.append(Process(f"Decoy_{i}", arrival, burst, 5))
    gantt = run_algorithm(cfg["algorithm"], procs)
    ct = compute_metrics(procs, gantt)[cfg["purge"]]["CT"]
    return {"valid": True, "error": None, "purge_ct": ct, "success": ct >= cfg["target"],
            "gantt": gantt}
