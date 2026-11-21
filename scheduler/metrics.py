def compute_metrics(procs, gantt):
    """Per-process CT, TAT, WT, RT from a Gantt chart."""
    rows = {}
    for p in procs:
        segs = [(s, e) for pid, s, e in gantt if pid == p.pid]
        first, ct = segs[0][0], segs[-1][1]
        tat = ct - p.arrival
        rows[p.pid] = {
            "arrival": p.arrival, "burst": p.burst, "priority": p.priority,
            "CT": ct, "TAT": tat, "WT": tat - p.burst, "RT": first - p.arrival,
        }
    return rows


def averages(rows):
    n = len(rows)
    return {k: sum(r[k] for r in rows.values()) / n for k in ("TAT", "WT", "RT")}
