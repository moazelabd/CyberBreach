"""Game layer: Firewall Trace Meter, ICE, S-Rank grading, Smart Advisor, Bottleneck Autopsy."""
from .algorithms import ALGORITHMS
from .compare import compare_all, best_algorithms
from .metrics import compute_metrics, averages

BADGE = "S-RANK // GHOST PROTOCOL"


def evaluate(procs, gantt, wt_limit, ice_limit):
    """Score a finished run against the two mainframe defenses.

    Trace Meter: 100 * average waiting time / wt_limit (capped at 100).
    ICE: every Priority-1 script that has not started within ice_limit cycles of arriving
    (response time) triggers lockdown.
    """
    rows = compute_metrics(procs, gantt)
    avg_wt = averages(rows)["WT"]
    trace = min(100, round(100 * avg_wt / wt_limit))
    ice = [p.pid for p in procs if p.priority == 1 and rows[p.pid]["RT"] > ice_limit]
    return {"trace": trace, "avg_wt": avg_wt, "ice": ice,
            "trace_failed": trace >= 100, "passed": trace < 100 and not ice}


def grade(procs, chosen_avg_wt):
    """S-Rank when the player's average waiting time equals the minimum over the four core algorithms."""
    results = compare_all(procs)
    best = min(r["avg"]["WT"] for r in results.values())
    if abs(chosen_avg_wt - best) < 1e-9:
        return {"rank": "S", "badge": BADGE, "best_wt": best}
    ratio = best / chosen_avg_wt if chosen_avg_wt else 1
    rank = "A" if ratio >= 0.8 else "B" if ratio >= 0.6 else "C"
    return {"rank": rank, "badge": None, "best_wt": best}


def advise(procs):
    """AI Tactical Co-Pilot: pick the policy with the lowest average waiting time and explain why."""
    results = compare_all(procs)
    best = best_algorithms(results)
    wt = {n: r["avg"]["WT"] for n, r in results.items()}
    notes = []
    if wt[best[0]] > 0 and wt["FCFS"] >= 1.3 * wt[best[0]] and len(procs) > 2:
        long_job = max(procs, key=lambda p: p.burst)
        notes.append(f"Convoy effect detected: {long_job.pid} ({long_job.burst} cycles) "
                     f"holds the thread while shorter scripts queue behind it.")
    crit = [p.pid for p in procs if p.priority == 1]
    if crit:
        notes.append(f"Critical Priority-1 threat(s): {', '.join(crit)} - "
                     f"ICE lockdown risk if they wait too long (consider Priority Scheduling).")
    if len({p.burst for p in procs}) > 1:
        bursts = [p.burst for p in procs]
        mean = sum(bursts) / len(bursts)
        var = sum((b - mean) ** 2 for b in bursts) / len(bursts)
        notes.append(f"Burst-time variance is {var:.1f} "
                     f"({'high: shortest-first policies pay off' if var >= 4 else 'low'}).")
    return {"recommended": best[0], "tied": best, "avg_wt": wt[best[0]], "notes": notes,
            "message": f"Recommended: {best[0]} (average waiting time {wt[best[0]]:.2f})"}


def autopsy(procs, algorithm="FCFS", pid=None, gantt=None):
    """Bottleneck Autopsy for one script (default: the one that waited longest).

    Reports how long it waited, who blocked it, and how much the average waiting
    time would drop under the best core algorithm.
    """
    gantt = gantt or ALGORITHMS[algorithm](procs)
    rows = compute_metrics(procs, gantt)
    pid = pid or max(rows, key=lambda k: rows[k]["WT"])
    arrival = rows[pid]["arrival"]
    running = {}
    for p, s, e in gantt:
        for c in range(s, e):
            running[c] = p
    blockers = {}
    for c in range(arrival, rows[pid]["CT"]):
        who = running.get(c)
        if who not in (pid, "IDLE", None):
            blockers[who] = blockers.get(who, 0) + 1
    results = compare_all(procs)
    cur = averages(rows)["WT"]
    best = best_algorithms(results)[0]
    best_wt = results[best]["avg"]["WT"]
    cut = round(100 * (cur - best_wt) / cur) if cur > 0 and best_wt < cur else 0
    top = sorted(blockers.items(), key=lambda kv: -kv[1])
    text = (f"{pid} waited {rows[pid]['WT']} cycles"
            + (f", blocked by {', '.join(f'{k} ({v})' for k, v in top)}" if top else "")
            + (f". {best} would cut the average waiting time by {cut}% ({cur:.2f} -> {best_wt:.2f})."
               if cut else ". No core algorithm does better on average waiting time."))
    return {"pid": pid, "wait": rows[pid]["WT"], "blockers": dict(top), "best": best,
            "reduction_pct": cut, "text": text}
