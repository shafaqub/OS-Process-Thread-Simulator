
import math

from core.pcb import PCB, ProcessState


class ProcessManager:
    """
    Manages process creation, retrieval, admission,
    suspension, resumption and termination.
    """

    MAX_PROCESS_NAME_LENGTH = 150

    def __init__(self):
        self.processes = {}
        self.next_pid = 1001

    def _validate_pid(self, pid):
        """Validate a process ID."""

        if not isinstance(pid, int) or isinstance(pid, bool) or pid <= 0:
            raise ValueError("PID must be a positive integer.")

    def _get_existing_process(self, pid):
        """Validate a PID and retrieve its process."""

        self._validate_pid(pid)

        process = self.processes.get(pid)

        if process is None:
            raise ValueError(f"Process with PID {pid} does not exist.")

        return process

    def create_process(
        self,
        name,
        ppid=0,
        priority=1,
        memory_size=100
    ):
        """Validate and create a new process."""

        # Validate process name
        if not isinstance(name, str):
            raise ValueError("Process name must be text.")

        name = name.strip()

        if not name:
            raise ValueError("Process name cannot be empty.")

        if len(name) > self.MAX_PROCESS_NAME_LENGTH:
            raise ValueError(
                f"Process name cannot exceed "
                f"{self.MAX_PROCESS_NAME_LENGTH} characters."
            )

        # Validate parent PID
        if (
            not isinstance(ppid, int)
            or isinstance(ppid, bool)
            or ppid < 0
        ):
            raise ValueError(
                "Parent PID must be a non-negative integer."
            )

        # Zero means that the process has no parent.
        if ppid != 0:
            parent = self._get_existing_process(ppid)

            if parent.state == ProcessState.TERMINATED:
                raise ValueError(
                    "Cannot create a process under a terminated parent."
                )

        # Validate priority
        if (
            not isinstance(priority, int)
            or isinstance(priority, bool)
            or priority < 1
        ):
            raise ValueError(
                "Priority must be a positive integer."
            )

        # Validate memory size
        if (
            not isinstance(memory_size, (int, float))
            or isinstance(memory_size, bool)
            or not math.isfinite(memory_size)
            or memory_size <= 0
        ):
            raise ValueError(
                "Memory size must be a positive finite number."
            )

        # Create process only after all validation succeeds
        pid = self.next_pid

        process = PCB(
            pid=pid,
            ppid=ppid,
            name=name,
            state=ProcessState.NEW,
            priority=priority,
            memory_size=memory_size
        )

        self.processes[pid] = process
        self.next_pid += 1

        return process

    def get_process(self, pid):
        """
        Retrieve a process by PID.

        Returns None if the PID is invalid or not registered.
        """

        if (
            not isinstance(pid, int)
            or isinstance(pid, bool)
            or pid <= 0
        ):
            return None

        return self.processes.get(pid)

    def get_all_processes(self):
        """Return all registered process records."""

        return list(self.processes.values())

    def admit_process(self, pid):
        """Move a NEW process into the READY state."""

        process = self._get_existing_process(pid)

        if process.state != ProcessState.NEW:
            raise ValueError(
                "Only NEW processes can be admitted."
            )

        process.set_state(ProcessState.READY)

        return True

    def suspend_process(self, pid):
        """Suspend an eligible process."""

        process = self._get_existing_process(pid)

        if process.state not in (
            ProcessState.READY,
            ProcessState.RUNNING,
            ProcessState.WAITING
        ):
            raise ValueError(
                f"Cannot suspend a process in "
                f"{process.state.value} state."
            )

        process.set_state(ProcessState.SUSPENDED)

        return True

    def resume_process(self, pid):
        """Resume a suspended process into READY state."""

        process = self._get_existing_process(pid)

        if process.state != ProcessState.SUSPENDED:
            raise ValueError(
                "Only SUSPENDED processes can be resumed."
            )

        process.set_state(ProcessState.READY)

        return True

    def terminate_process(self, pid):
        """Terminate a process permanently."""

        process = self._get_existing_process(pid)

        if process.state == ProcessState.TERMINATED:
            raise ValueError(
                "Process is already terminated."
            )

        process.set_state(ProcessState.TERMINATED)

        return True

    def get_process_count(self):
        """Return the number of active processes."""

        return sum(
            1
            for process in self.processes.values()
            if process.state != ProcessState.TERMINATED
        )

    def get_total_process_count(self):
        """Return all registered processes, including terminated ones."""

        return len(self.processes)
