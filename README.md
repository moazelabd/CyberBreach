# CyberBreach: Mainframe Execution Scheduler

OS course project (Team Real-Madrid). A cyberpunk-themed CPU scheduling simulator/game.
Implemented in **Python** (instead of x86 Assembly as in the original proposal).

## Algorithms (core)
FCFS, SJF, SRTF (preemptive), Priority. Ties are broken by FCFS (arrival, then input order).
Lower priority number = higher priority.

## Run
```
pip install -r requirements.txt
python main.py          # pick a preset mission or enter custom scripts
python -m pytest
```

## Structure
```
scheduler/process.py     Process + input validation
scheduler/algorithms.py  FCFS / SJF / SRTF / Priority -> Gantt segments
scheduler/presets.py     convoy / preemption / starvation scenarios
scheduler/input.py       input parsing + validation, CLI input loop
scheduler/compare.py     run all algorithms on the same tasks + comparison table
scheduler/gantt.py       Gantt chart PNG (matplotlib)
scheduler/metrics.py     CT, TAT, WT, RT + averages
main.py                  demo: runs all algorithms and compares avg waiting time
tests/                   unit tests
```

## TODO
- GUI (Pygame/Tkinter) + Gantt chart

- Trace meter / ICE mechanics, S-Rank grading
- Extended: Round Robin, Preemptive Priority, HRRN, MLFQ
