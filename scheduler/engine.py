"""One entry point used by the CLI, the GUI and the website."""
from .algorithms import ALGORITHMS, EXTENDED, priority, srtf, preemptive_priority, round_robin

ALL_NAMES = list(ALGORITHMS) + list(EXTENDED)


def run_algorithm(name, procs, quantum=2, aging=False, cs_cost=0):
    """Return the Gantt for `name`.

    quantum  - time quantum for RR
    aging    - Dynamic Priority Aging (Priority only)
    cs_cost  - context-switch overhead cycles ("Realistic Kernel Mode"; SRTF and PrePriority)
    """
    if name not in ALL_NAMES:
        raise ValueError(f"Unknown algorithm '{name}'")
    if not procs:
        raise ValueError("Add at least one script first")
    if cs_cost < 0:
        raise ValueError("context-switch cost cannot be negative")
    if name == "Priority":
        return priority(procs, aging=aging)
    if name == "SRTF":
        return srtf(procs, cs_cost=cs_cost)
    if name == "PrePriority":
        return preemptive_priority(procs, cs_cost=cs_cost)
    if name == "RR":
        return round_robin(procs, q=quantum)
    return {**ALGORITHMS, **EXTENDED}[name](procs)
