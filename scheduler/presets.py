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

# A mission = a preset task set plus its hazard limits.
#   wt_limit  - average waiting time at which the Firewall Trace Meter hits 100%
#   ice_limit - max cycles a Priority-1 script may wait before ICE locks the mainframe down
DUAL = [Process("Bulk_Download.exe", 0, 4, 4), Process("Quick_Ping.sh", 1, 1, 5),
        Process("Port_Scan.py", 2, 2, 4), Process("Anti_Trace.py", 3, 4, 1),
        Process("Wipe_Logs.sh", 4, 1, 5), Process("Key_Siphon.bin", 4, 2, 3),
        Process("Log_Scrub.py", 5, 1, 5)]

PRESETS["dual_hazard"] = ("Dual hazard: trace meter AND ICE (no single core algorithm survives)", DUAL)

MISSIONS = {
    "convoy": {"wt_limit": 6.0, "ice_limit": 99},
    "preemption": {"wt_limit": 5.0, "ice_limit": 99},
    "starvation": {"wt_limit": 5.0, "ice_limit": 5},
    "dual_hazard": {"wt_limit": 5.0, "ice_limit": 2},
}
