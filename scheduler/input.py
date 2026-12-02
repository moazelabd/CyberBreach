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
