
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List
import math


class ProcessState(Enum):
    NEW = "New"
    READY = "Ready"
    RUNNING = "Running"
    WAITING = "Waiting"
    SUSPENDED = "Suspended"
    TERMINATED = "Terminated"


@dataclass
class PCB:
    """
    Process Control Block.

    Stores the information associated with a process
    in the operating system simulator.
    """

    pid: int
    ppid: int
    name: str
    state: ProcessState = ProcessState.NEW
    priority: int = 1
    memory_size: float = 100
    threads: List[int] = field(default_factory=list)
    creation_time: datetime = field(default_factory=datetime.now)
    cpu_time: float = 0.0

    def __post_init__(self):
        """Validate PCB data immediately after initialization."""

        if (
            not isinstance(self.pid, int)
            or isinstance(self.pid, bool)
            or self.pid <= 0
        ):
            raise ValueError("PID must be a positive integer.")

        if (
            not isinstance(self.ppid, int)
            or isinstance(self.ppid, bool)
            or self.ppid < 0
        ):
            raise ValueError(
                "Parent PID must be a non-negative integer."
            )

        if not isinstance(self.name, str):
            raise ValueError("Process name must be text.")

        self.name = self.name.strip()

        if not self.name:
            raise ValueError("Process name cannot be empty.")

        if len(self.name) > 150:
            raise ValueError(
                "Process name cannot exceed 150 characters."
            )

        if not isinstance(self.state, ProcessState):
            raise ValueError("Invalid process state.")

        if (
            not isinstance(self.priority, int)
            or isinstance(self.priority, bool)
            or self.priority < 1
        ):
            raise ValueError(
                "Priority must be a positive integer."
            )

        if (
            not isinstance(self.memory_size, (int, float))
            or isinstance(self.memory_size, bool)
            or not math.isfinite(self.memory_size)
            or self.memory_size <= 0
        ):
            raise ValueError(
                "Memory size must be a positive finite number."
            )

        if not isinstance(self.threads, list):
            raise ValueError("Threads must be stored in a list.")

        for tid in self.threads:
            self._validate_tid(tid)

        if len(self.threads) != len(set(self.threads)):
            raise ValueError("Duplicate thread IDs are not allowed.")

        if not isinstance(self.creation_time, datetime):
            raise ValueError("Creation time must be a datetime value.")

        if (
            not isinstance(self.cpu_time, (int, float))
            or isinstance(self.cpu_time, bool)
            or not math.isfinite(self.cpu_time)
            or self.cpu_time < 0
        ):
            raise ValueError(
                "CPU time must be a non-negative finite number."
            )

    @staticmethod
    def _validate_tid(tid):
        """Validate a thread ID."""

        if (
            not isinstance(tid, int)
            or isinstance(tid, bool)
            or tid <= 0
        ):
            raise ValueError(
                "Thread ID must be a positive integer."
            )

    def add_thread(self, tid: int) -> None:
        """Associate a thread ID with this process."""

        self._validate_tid(tid)

        if tid not in self.threads:
            self.threads.append(tid)

    def remove_thread(self, tid: int) -> None:
        """Remove an associated thread ID."""

        self._validate_tid(tid)

        if tid in self.threads:
            self.threads.remove(tid)

    def set_state(self, new_state: ProcessState) -> None:
        """Update the process state."""

        if not isinstance(new_state, ProcessState):
            raise ValueError("Invalid process state.")

        self.state = new_state

    def add_cpu_time(self, time_used: float) -> None:
        """Add simulated CPU execution time."""

        if (
            not isinstance(time_used, (int, float))
            or isinstance(time_used, bool)
            or not math.isfinite(time_used)
            or time_used < 0
        ):
            raise ValueError(
                "CPU time increment must be a non-negative finite number."
            )

        self.cpu_time += time_used

    def get_info(self) -> dict:
        """Return a dictionary containing process information."""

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
