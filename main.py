import os

from scheduler import Process, ALGORITHMS, compute_metrics, averages
from scheduler.engine import run_algorithm
from scheduler.presets import PRESETS, MISSIONS
from scheduler.input import ask_processes
from scheduler.gantt import plot_gantt
from scheduler.compare import compare_all, best_algorithms, comparison_table
from scheduler.game import evaluate, grade, advise, autopsy

SAMPLE = [
    Process("Firewall_Bypass.exe", 0, 8, 3),
    Process("Decrypt_Vault.sh", 1, 4, 2),
    Process("Anti_Trace.py", 2, 2, 1),
    Process("Data_Siphon.bin", 3, 1, 5),
]


def show(name, procs, gantt):
    rows = compute_metrics(procs, gantt)
    avg = averages(rows)
    print(f"\n=== {name} ===")
    print("Gantt:", " | ".join(f"{p}[{s}-{e}]" for p, s, e in gantt))
    print(f"{'Script':22}{'AT':>4}{'BT':>4}{'CT':>5}{'TAT':>5}{'WT':>5}{'RT':>5}")
    for pid, r in rows.items():
        print(f"{pid:22}{r['arrival']:>4}{r['burst']:>4}{r['CT']:>5}{r['TAT']:>5}{r['WT']:>5}{r['RT']:>5}")
    print(f"Avg TAT={avg['TAT']:.2f}  Avg WT={avg['WT']:.2f}  Avg RT={avg['RT']:.2f}")
    return avg


def choose_scenario():
    print("Choose a mission:")
    keys = list(PRESETS)
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {PRESETS[k][0]}")
    print(f"  {len(keys) + 1}. Custom scripts (manual input)")
    print(f"  {len(keys) + 2}. Default sample")
    choice = input("> ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(keys):
        key = keys[int(choice) - 1]
        return PRESETS[key][1], key
    if choice == str(len(keys) + 1):
        return ask_processes(), None
    return SAMPLE, None


if __name__ == "__main__":
    procs, mission = choose_scenario()

    print("\n--- AI Tactical Co-Pilot ---")
    advice = advise(procs)
    print(advice["message"])
    for note in advice["notes"]:
        print(" *", note)

    for name in ALGORITHMS:
        show(name, procs, run_algorithm(name, procs))

    results = compare_all(procs, extended=True)
    print("\n=== Comparison (core + extended protocols) ===")
    print(comparison_table(results))
    print("Best (min avg waiting time):", ", ".join(best_algorithms(results)))

    print("\nPlay it yourself? Pick an algorithm to score "
          f"({', '.join(results)}), or press Enter to skip.")
    pick = input("> ").strip()
    if pick in results:
        r = results[pick]
        g = grade(procs, r["avg"]["WT"])
        print(f"\nYou chose {pick}: average waiting time {r['avg']['WT']:.2f} -> RANK {g['rank']}"
              + (f"  {g['badge']}" if g["badge"] else ""))
        if mission:
            m = MISSIONS[mission]
            ev = evaluate(procs, r["gantt"], m["wt_limit"], m["ice_limit"])
            print(f"Firewall Trace: {ev['trace']}%   ICE: "
                  + (("LOCKDOWN on " + ", ".join(ev["ice"])) if ev["ice"] else "clear"))
            print("BREACH SUCCESSFUL" if ev["passed"] else "MISSION FAILED")
        print("\nBottleneck Autopsy:", autopsy(procs, gantt=r["gantt"])["text"])

    if input("\nSave Gantt charts as PNG in ./output? (y/N) ").strip().lower() == "y":
        os.makedirs("output", exist_ok=True)
        for name, r in results.items():
            path = f"output/gantt_{name}.png"
            plot_gantt(r["gantt"], f"{name} - Gantt", path)
            print("saved", path)
