"""Mid-Breach Hot-Swap mission in the terminal.

Press Enter to advance one cycle, or type a policy name to hot-swap it:
FCFS, SJF, SRTF, Priority, PrePriority, HRRN.  Type q to quit.
"""
from scheduler import Process
from scheduler.live import LiveSession, POLICIES

BASE = [Process("Bulk_Download.exe", 0, 6, 4), Process("Quick_Ping.sh", 1, 1, 5),
        Process("Port_Scan.py", 2, 2, 4)]
THREATS = {3: [Process("Anti_Trace.py", 3, 3, 1)], 6: [Process("Counter_Trace.py", 6, 2, 1)],
           8: [Process("Wipe_Logs.sh", 8, 1, 5)]}


def bar(pct, width=30):
    n = round(width * pct / 100)
    return "[" + "#" * n + "." * (width - n) + f"] {pct}%"


def main():
    s = LiveSession(BASE, "FCFS", THREATS, wt_limit=4.0)
    print(__doc__)
    while not (s.finished or s.lost):
        running = s.timeline[-1] if s.timeline else "-"
        print(f"\ncycle {s.t:>2} | policy {s.algorithm:<11} | last ran {running:<20} | "
              f"trace {bar(s.trace)}")
        cmd = input("Enter = step, policy name = hot-swap, q = quit > ").strip()
        if cmd == "q":
            return
        if cmd:
            try:
                s.set_algorithm(cmd)
            except ValueError as e:
                print(" ", e)
                continue
        for line in s.step():
            print(" ", line)
    print("\nBREACH SUCCESSFUL" if s.won else "\nTRACE COMPLETE - MISSION FAILED")
    print(f"Final trace {s.trace}%, average waiting time {s.avg_wait:.2f}")


if __name__ == "__main__":
    main()
