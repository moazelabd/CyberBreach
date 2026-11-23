"""Gantt chart rendering (matplotlib). Works headless: saves PNG files."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .algorithms import SPECIAL


def plot_gantt(gantt, title="Gantt chart", path=None):
    """Draw a Gantt chart from (pid, start, end) segments.

    IDLE segments are drawn grey; a thread switch between two scripts
    (preemption or normal hand-over) is marked with a dashed line.
    Saves to `path` if given and returns the figure.
    """
    pids = []
    for pid, _, _ in gantt:
        if pid not in SPECIAL and pid not in pids:
            pids.append(pid)
    extra = [s for s in SPECIAL if any(g[0] == s for g in gantt)]
    row = {pid: i for i, pid in enumerate(pids + extra)}
    colors = plt.get_cmap("tab10")

    fig, ax = plt.subplots(figsize=(max(6, gantt[-1][2] * 0.5), 0.6 * len(row) + 1.5))
    for pid, start, end in gantt:
        if pid in SPECIAL:
            ax.barh(row[pid], end - start, left=start, edgecolor="black",
                    color="lightgrey" if pid == "IDLE" else "orange")
        else:
            ax.barh(row[pid], end - start, left=start, color=colors(row[pid] % 10), edgecolor="black")
    for (a, _, e1), (b, s2, _) in zip(gantt, gantt[1:]):
        if a not in SPECIAL and b not in SPECIAL and e1 == s2:
            ax.axvline(s2, color="black", linestyle="--", linewidth=0.5)

    labels = pids + extra
    ax.set_yticks(range(len(labels)))
    ax.set_yticklabels(labels)
    ax.invert_yaxis()
    ax.set_xlabel("CPU cycles")
    ax.set_xticks(range(0, gantt[-1][2] + 1))
    ax.set_title(title)
    fig.tight_layout()
    if path:
        fig.savefig(path, dpi=120)
    return fig
