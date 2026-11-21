import os
from scheduler import Process, ALGORITHMS, compute_metrics, averages
from scheduler.presets import PRESETS
from scheduler.gantt import plot_gantt
from scheduler.compare import compare_all, best_algorithms, comparison_table
from scheduler.input import ask_processes

SAMPLE = [
    Process("Firewall_Bypass.exe", 0, 8, 3),
    Process("Decrypt_Vault.sh", 1, 4, 2),
    Process("Anti_Trace.py", 2, 2, 1),
    Process("Data_Siphon.bin", 3, 1, 5),
]


def show(name, procs):
    gantt = ALGORITHMS[name](procs)
    rows = compute_metrics(procs, gantt)
    avg = averages(rows)
    print(f"\n=== {name} ===")
    print("Gantt:", " | ".join(f"{p}[{s}-{e}]" for p, s, e in gantt))
    print(f"{'Script':22}{'AT':>4}{'BT':>4}{'CT':>5}{'TAT':>5}{'WT':>5}{'RT':>5}")
    for pid, r in rows.items():
        print(f"{pid:22}{r['arrival']:>4}{r['burst']:>4}{r['CT']:>5}{r['TAT']:>5}{r['WT']:>5}{r['RT']:>5}")
    print(f"Avg TAT={avg['TAT']:.2f}  Avg WT={avg['WT']:.2f}  Avg RT={avg['RT']:.2f}")
    return avg["WT"]


def choose_scenario():
    print("Choose a mission:")
    keys = list(PRESETS)
    for i, k in enumerate(keys, 1):
        print(f"  {i}. {PRESETS[k][0]}")
    print(f"  {len(keys) + 1}. Custom scripts (manual input)")
    print(f"  {len(keys) + 2}. Default sample")
    choice = input("> ").strip()
    if choice.isdigit() and 1 <= int(choice) <= len(keys):
        return PRESETS[keys[int(choice) - 1]][1]
    if choice == str(len(keys) + 1):
        return ask_processes()
    return SAMPLE


if __name__ == "__main__":
    procs = choose_scenario()
    for name in ALGORITHMS:
        show(name, procs)
    results = compare_all(procs)
    print("\n=== Comparison ===")
    print(comparison_table(results))
    print("Best (min avg waiting time):", ", ".join(best_algorithms(results)))
    if input("\nSave Gantt charts as PNG in ./output? (y/N) ").strip().lower() == "y":
        os.makedirs("output", exist_ok=True)
        for name, r in results.items():
            path = f"output/gantt_{name}.png"
            plot_gantt(r["gantt"], f"{name} - Gantt", path)
            print("saved", path)
