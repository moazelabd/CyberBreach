from dataclasses import dataclass


@dataclass
class Process:
    """A hacking script (process) in the mainframe queue."""
    pid: str
    arrival: int
    burst: int
    priority: int = 5  # lower number = higher priority (1 = critical)

    def __post_init__(self):
        if not str(self.pid).strip():
            raise ValueError("pid is required")
        if self.arrival < 0:
            raise ValueError(f"{self.pid}: arrival time cannot be negative")
        if self.burst <= 0:
            raise ValueError(f"{self.pid}: burst time must be greater than 0")
        if self.priority < 1:
            raise ValueError(f"{self.pid}: priority must be >= 1")
