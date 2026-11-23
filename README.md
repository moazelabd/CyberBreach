# CyberBreach: Mainframe Execution Scheduler

OS course project (Team Real-Madrid): a cyberpunk-themed CPU scheduling simulator and game.
You are an operator inside a compromised mainframe with a **single CPU thread**; schedule the
incoming scripts before the **Firewall Trace Meter** (average waiting time) hits 100% and without
letting a Priority-1 script wait long enough to trigger an **ICE lockdown**.

Implemented in **Python** (instead of x86 Assembly as in the original proposal).

## Run

```
pip install -r requirements.txt
python gui_main.py      # desktop GUI (Tkinter, comes with Python on Windows)
python main.py          # terminal version
python live_main.py     # Mid-Breach Hot-Swap mission in the terminal
python run_web.py       # companion website at http://127.0.0.1:5000
python -m pytest        # tests
```

## What is implemented

**Core algorithms:** FCFS, SJF, SRTF (preemptive), Priority (lower number = more urgent,
optional **Dynamic Priority Aging** / Anti-Starvation Protocol). Ties are broken by FCFS
(arrival, then input order).

**Extended kernel protocols:** Round Robin (configurable quantum q), Preemptive Priority
("Zero-Day Interrupt"), HRRN (exact fractions), MLFQ (RR q=2 -> RR q=4 -> FCFS, with demotion).

**Metrics:** per-script CT, TAT, WT, RT plus averages. Input validation rejects negatives,
zero burst, empty fields, non-numbers and duplicate names.

**Game layer:**
- Firewall Trace Meter (average waiting time vs the mission limit) and ICE lockdown
  (a Priority-1 script that does not start within the ICE limit).
- Missions: convoy effect, SRTF preemption, starvation, and **dual hazard** where no single
  core algorithm survives both defenses.
- **S-Rank** (`S-RANK // GHOST PROTOCOL`) when your policy reaches the minimum average waiting time.
- **AI Tactical Co-Pilot**: recommends a policy and explains convoy effects / priority spikes.
- **Bottleneck Autopsy**: click a Gantt block to see who blocked it and how much a better
  algorithm would cut the average waiting time.
- **Realistic Kernel Mode**: +1 cycle context-switch block on every preemption.
- **Single-cycle stepper** (Pause / Step +1 / Play) with a live PCB table
  (READY / RUNNING / PREEMPTED / DONE, remaining burst) and an event log with exact preemption cycles.
- **Mid-Breach Hot-Swap** (`scheduler/live.py`): threats are injected mid-run and you swap policy
  on the fly.
- **Reverse-Hack puzzles** (`scheduler/puzzle.py`): the algorithm is locked; inject decoy
  scripts to delay the hostile purge.

**Frontends:** Tkinter desktop GUI, terminal, and a Flask website that runs the same Python
engine (no duplicated logic).

Not implemented: audio feedback, the x86 Assembly core, WebAssembly, leaderboard / mission sharing.

## Structure

```
scheduler/process.py      Process + validation
scheduler/algorithms.py   FCFS / SJF / SRTF / Priority(+aging) + RR / PrePriority / HRRN / MLFQ
scheduler/engine.py       run_algorithm(): one entry point for CLI, GUI and web
scheduler/metrics.py      CT, TAT, WT, RT + averages
scheduler/compare.py      run everything on the same tasks + comparison table
scheduler/game.py         trace meter, ICE, S-Rank, advisor, autopsy
scheduler/presets.py      scenarios and mission limits
scheduler/stepper.py      single-cycle stepper and PCB states
scheduler/live.py         hot-swap mode
scheduler/puzzle.py       reverse-hack levels
scheduler/input.py        input parsing + validation, CLI input loop
scheduler/gantt.py        Gantt PNG (matplotlib)
gui/                      Tkinter app, model (no tkinter), Gantt layout math
web/                      Flask API + single-page UI
tests/                    unit tests
```
