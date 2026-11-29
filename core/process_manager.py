
from core.pcb import PCB, ProcessState


class ProcessManager:
    """
    Manages the creation, tracking, suspension,
    resumption and termination of processes.
    """

    def __init__(self):
        self.processes = {}
        self.next_pid = 1001

    def create_process(
        self,
        name,
        ppid=0,
        priority=1,
        memory_size=100
    ):
        """Create a new process and return its PCB."""

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Process name cannot be empty.")

        if not isinstance(ppid, int) or isinstance(ppid, bool) or ppid < 0:
            raise ValueError("Parent PID must be a non-negative integer.")

        if not isinstance(priority, int) or isinstance(priority, bool) or priority < 1:
            raise ValueError("Priority must be a positive integer.")

        if not isinstance(memory_size, (int, float)) or isinstance(memory_size, bool) or memory_size <= 0:
            raise ValueError("Memory size must be positive.")

        pid = self.next_pid

        process = PCB(
            pid=pid,
            ppid=ppid,
            name=name.strip(),
            state=ProcessState.NEW,
            priority=priority,
            memory_size=memory_size
        )

        self.processes[pid] = process
        self.next_pid += 1

        return process

    def get_process(self, pid):
        """Retrieve a process using its PID."""

        return self.processes.get(pid)

    def get_all_processes(self):
        """Return all stored processes, including terminated ones."""

        return list(self.processes.values())

    def admit_process(self, pid):
        """Move a newly created process into the READY state."""

        process = self.get_process(pid)

        if process is None:
            raise ValueError(f"Process with PID {pid} does not exist.")

        if process.state != ProcessState.NEW:
            raise ValueError("Only new processes can be admitted.")

        process.set_state(ProcessState.READY)
        return True

    def suspend_process(self, pid):
        """Suspend a process that is currently active."""

        process = self.get_process(pid)

        if process is None:
            raise ValueError(f"Process with PID {pid} does not exist.")

        if process.state not in (
            ProcessState.READY,
            ProcessState.RUNNING,
            ProcessState.WAITING
        ):
            raise ValueError(
                f"Cannot suspend a process in {process.state.value} state."
            )

        process.set_state(ProcessState.SUSPENDED)
        return True

    def resume_process(self, pid):
        """Move a suspended process back to the READY state."""

        process = self.get_process(pid)

        if process is None:
            raise ValueError(f"Process with PID {pid} does not exist.")

        if process.state != ProcessState.SUSPENDED:
            raise ValueError("Only suspended processes can be resumed.")

        process.set_state(ProcessState.READY)
        return True

    def terminate_process(self, pid):
        """Terminate a process."""

        process = self.get_process(pid)

        if process is None:
            raise ValueError(f"Process with PID {pid} does not exist.")

        if process.state == ProcessState.TERMINATED:
            raise ValueError("Process is already terminated.")

        process.set_state(ProcessState.TERMINATED)
        return True

    def get_process_count(self):
        """Return the number of non-terminated processes."""

        return sum(
            1
            for process in self.processes.values()
            if process.state != ProcessState.TERMINATED
        )
