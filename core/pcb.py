
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from typing import List


class ProcessState(Enum):
    """
    Represents the possible states of a process
    in the operating system simulator.
    """

    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    SUSPENDED = "Suspended"
    TERMINATED = "Terminated"


@dataclass
class PCB:
    """
    Process Control Block (PCB).

    Stores all essential information about a process.
    """

    pid: int
    ppid: int
    name: str

    state: ProcessState = ProcessState.NEW
    priority: int = 1
    memory_size: int = 100

    threads: List[int] = field(default_factory=list)

    creation_time: datetime = field(default_factory=datetime.now)
    cpu_time: float = 0.0

    def add_thread(self, tid: int) -> None:
        """Add a thread ID to this process."""
        if tid not in self.threads:
            self.threads.append(tid)

    def remove_thread(self, tid: int) -> None:
        """Remove a thread ID from this process."""
        if tid in self.threads:
            self.threads.remove(tid)

    def set_state(self, new_state: ProcessState) -> None:
        """Update the process state."""
        if not isinstance(new_state, ProcessState):
            raise ValueError("Invalid process state.")

        self.state = new_state

    def add_cpu_time(self, time_used: float) -> None:
        """Record simulated CPU execution time."""
        if time_used < 0:
            raise ValueError("CPU time cannot be negative.")

        self.cpu_time += time_used

    def get_info(self) -> dict:
        """Return process information as a dictionary."""
        return {
            "pid": self.pid,
            "ppid": self.ppid,
            "name": self.name,
            "state": self.state.value,
            "priority": self.priority,
            "memory_size": self.memory_size,
            "threads": self.threads.copy(),
            "creation_time": self.creation_time,
            "cpu_time": self.cpu_time
        }
