from scheduler import Process, ALGORITHMS, compute_metrics, averages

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


if __name__ == "__main__":
    results = {name: show(name, SAMPLE) for name in ALGORITHMS}
    best = min(results, key=results.get)
    print(f"\nBest (min avg waiting time): {best} -> {results[best]:.2f}")
