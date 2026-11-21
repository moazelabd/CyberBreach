from .process import Process


def parse_process(pid, arrival, burst, priority="5"):
    """Build a Process from raw strings; raises ValueError with a clear message."""
    pid = str(pid).strip()
    if not pid:
        raise ValueError("Script name is required")
    values = {}
    for name, raw in (("arrival", arrival), ("burst", burst), ("priority", priority)):
        raw = str(raw).strip()
        if raw == "":
            raise ValueError(f"{name} is required")
        try:
            values[name] = int(raw)
        except ValueError:
            raise ValueError(f"{name} must be a whole number, got '{raw}'")
    return Process(pid, values["arrival"], values["burst"], values["priority"])


def ask_processes(read=input):
    """Interactive CLI loop. Empty script name finishes input."""
    procs = []
    print("Enter scripts (leave name empty to finish). Lower priority number = more urgent.")
    while True:
        pid = read("Script name: ").strip()
        if not pid:
            if procs:
                return procs
            print("Add at least one script.")
            continue
        try:
            procs.append(parse_process(pid, read("  Arrival: "), read("  Burst: "),
                                       read("  Priority (1-5, default 5): ") or "5"))
        except ValueError as e:
            print(f"  Invalid input: {e}")
