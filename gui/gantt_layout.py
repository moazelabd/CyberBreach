"""Pure layout math for the Gantt canvas (no tkinter, unit tested)."""

from scheduler.algorithms import SPECIAL

SPECIAL_COLORS = {"IDLE": "#555555", "CS": "#ff8c00"}
PALETTE = ["#00ff9c", "#ff2e88", "#00b7ff", "#ffd166", "#b388ff", "#ff8a65", "#4dd0e1", "#aed581"]


def layout_gantt(gantt, width, row_height=28, left=170, top=10, right=20, upto=None):
    """Turn (pid, start, end) segments into drawable rectangles.

    Returns (rects, ticks, total_height, labels):
      rects  - list of dicts: pid, x0, y0, x1, y1, color, start, end
      ticks  - list of (x, time) for the time axis
      labels - list of (y_center, pid) for the row names
    One row per script (IDLE last, grey). With `upto` only the first `upto`
    cycles are drawn, but rows and scale still use the full schedule.
    """
    end_time = gantt[-1][2]
    pids = []
    for pid, _, _ in gantt:
        if pid not in SPECIAL and pid not in pids:
            pids.append(pid)
    for special in SPECIAL:  # IDLE row, then CS (context-switch overhead) row, only if present
        if any(p == special for p, _, _ in gantt):
            pids.append(special)
    row = {pid: i for i, pid in enumerate(pids)}
    scale = (width - left - right) / end_time

    rects = []
    for pid, start, end in gantt:
        if upto is not None:
            if start >= upto:
                continue
            end = min(end, upto)
        y0 = top + row[pid] * row_height
        rects.append({
            "pid": pid, "start": start, "end": end,
            "x0": left + start * scale, "x1": left + end * scale,
            "y0": y0, "y1": y0 + row_height - 6,
            "color": SPECIAL_COLORS.get(pid) or PALETTE[row[pid] % len(PALETTE)],
        })
    labels = [(top + i * row_height + (row_height - 6) / 2, pid) for i, pid in enumerate(pids)]
    ticks = [(left + t * scale, t) for t in range(end_time + 1)]
    height = top + len(pids) * row_height + 30
    return rects, ticks, height, labels
