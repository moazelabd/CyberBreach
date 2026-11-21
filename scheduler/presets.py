from .process import Process

PRESETS = {
    "convoy": (
        "Convoy Effect (FCFS): a long script blocks short ones",
        [Process("Brute_Force.exe", 0, 10, 3), Process("Ping.sh", 1, 1, 3),
         Process("Scan.py", 2, 2, 3), Process("Siphon.bin", 3, 1, 3)],
    ),
    "preemption": (
        "SRTF preemption: short scripts interrupt the running one",
        [Process("Decrypt_Vault.sh", 0, 8, 3), Process("Bypass.exe", 1, 4, 3),
         Process("Anti_Trace.py", 2, 2, 3), Process("Wipe_Logs.sh", 3, 1, 3)],
    ),
    "starvation": (
        "Starvation (Priority): low-priority script keeps waiting",
        [Process("Blocker.exe", 0, 4, 1), Process("Routine_Siphon.bin", 1, 3, 5),
         Process("Anti_Trace_1.py", 2, 3, 1), Process("Anti_Trace_2.py", 3, 3, 1),
         Process("Anti_Trace_3.py", 4, 3, 2)],
    ),
}
