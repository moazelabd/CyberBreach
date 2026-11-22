# CyberBreach: Mainframe Execution Scheduler

OS course project (Team Real-Madrid). A cyberpunk-themed CPU scheduling simulator/game.
Implemented in **Python** (instead of x86 Assembly as in the original proposal).

## Algorithms (core)
FCFS, SJF, SRTF (preemptive), Priority. Ties are broken by FCFS (arrival, then input order).
Lower priority number = higher priority.

## Run
```
pip install -r requirements.txt
python gui_main.py      # desktop GUI (Tkinter)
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
gui/model.py             GUI state/logic (no tkinter, unit tested)
gui/gantt_layout.py     Gantt canvas layout math (no tkinter, unit tested)
gui/app.py               Tkinter window: script queue, presets, run, metrics table
scheduler/stepper.py     single-cycle stepper: PCB states + preemption log
scheduler/metrics.py     CT, TAT, WT, RT + averages
main.py                  demo: runs all algorithms and compares avg waiting time
tests/                   unit tests
```

## TODO
- GUI (Pygame/Tkinter) + Gantt chart

- Trace meter / ICE mechanics, S-Rank grading
- Extended: Round Robin, Preemptive Priority, HRRN, MLFQ
