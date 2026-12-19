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
python run_web.py       # website at http://127.0.0.1:5000  (menu at /, simulator at /simulator, arcade game at /game)
python -m pytest        # tests
```

## What is implemented

**Core algorithms:** FCFS, SJF, SRTF (preemptive), Priority (lower number = more urgent,
optional **Dynamic Priority Aging** / Anti-Starvation Protocol). Ties are broken by FCFS
(arrival, then input order).

**Extra protocol:** MLFQ (RR q=2 -> RR q=4 -> FCFS, with demotion), needed by the Dual Hazard mission.

**Metrics:** per-script CT, TAT, WT, RT plus averages. Input validation rejects negatives,
zero burst, empty fields, non-numbers and duplicate names.

**Simulator game layer (`/simulator`):**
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

**Arcade game (`/game`):** a real-time shooter built on the same scheduling engine.
- Script bundles fall from the top at random (new random tasks every round, never fixed missions).
  Each script has **HP** that grows with its difficulty (more tasks, longer bursts, a Priority-1 task),
  so you shoot it down with rapid-fire lasers (hold Space or the mouse).
- When a script is destroyed, a **decision popup with a countdown** asks which algorithm gives the
  lowest average waiting time. Rounds are generated so one algorithm is clearly best and the others
  are clearly worse (checked by `scheduler/rounds.py`).
- Wrong pick or timeout raises the **Trace**; a Priority-1 script that waits too long gives an **ICE
  strike**. 100% Trace or 3 strikes ends the run. Scripts that reach the bottom also raise the Trace.
- **3 hints** (the Advisor), a **combo multiplier**, and **waves** that get faster; MLFQ joins the
  options from wave 4.
- **Changing objectives:** every round has its own goal, so the best algorithm is not always the same
  (SRTF is optimal for waiting time, but with a context-switch cost SJF often wins, MLFQ wins on
  response time, and Priority wins when the goal is the critical scripts).
- **Boss wave** every 5th wave: a huge script with more tasks, 3x HP and 3x points, plus a guaranteed power-up.
- **Enemy types:** Priority-1 scripts glow red with an ICE-risk tag; FAST scripts are small, quick, low-HP and worth +50%.
- **Upgrades** after every wave (pick 1 of 3): rapid fire, power shots, triple cannon, longer timers, Trace patch, ICE repair.
- **Power-ups** dropped by destroyed scripts: Shield (blocks one ICE strike), 2x score, +10s timer, +1 hint.
- **Animated CPU replay** of the Gantt chart (your pick vs the best algorithm) after every decision.
- **Pause** with Esc (also when the tab loses focus).
- **Sound effects** (Web Audio, mute with `M`) and a **high-score board** (saved in the browser).

**Frontends:** Tkinter desktop GUI and a Flask website that runs the same Python
engine (no duplicated logic).

Not implemented: the x86 Assembly core, WebAssembly, online leaderboard / mission sharing.

## Structure

```
scheduler/process.py      Process + validation
scheduler/algorithms.py   FCFS / SJF / SRTF / Priority(+aging) + MLFQ
scheduler/engine.py       run_algorithm(): one entry point for GUI and web
scheduler/metrics.py      CT, TAT, WT, RT + averages
scheduler/compare.py      run everything on the same tasks + comparison table
scheduler/game.py         trace meter, ICE, S-Rank, advisor, autopsy
scheduler/presets.py      scenarios and mission limits
scheduler/stepper.py      single-cycle stepper and PCB states
scheduler/rounds.py       random round generator + judging for the arcade game
scheduler/input.py        input parsing + validation
gui/                      Tkinter app, model (no tkinter), Gantt layout math
web/                      Flask API + pages (home.html, index.html simulator, game.html arcade)
tests/                    unit tests
```
