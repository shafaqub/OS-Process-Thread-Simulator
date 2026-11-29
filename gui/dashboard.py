
import tkinter as tk
from tkinter import ttk

from core.process_manager import ProcessManager
from core.pcb import ProcessState


class Dashboard(ttk.Frame):
    """
    Main dashboard displaying process statistics
    and a summary of recently created processes.
    """

    def __init__(self, parent, process_manager):
        super().__init__(parent, padding=20)

        self.process_manager = process_manager
        self.stat_labels = {}

        self.create_widgets()
        self.refresh_dashboard()

    def create_widgets(self):
        """Create dashboard heading, statistic cards and process table."""

        # Dashboard heading
        heading_frame = ttk.Frame(self)
        heading_frame.pack(fill="x", pady=(0, 20))

        ttk.Label(
            heading_frame,
            text="System Dashboard",
            font=("Arial", 22, "bold")
        ).pack(side="left")

        ttk.Button(
            heading_frame,
            text="Refresh",
            command=self.refresh_dashboard
        ).pack(side="right")

        ttk.Label(
            self,
            text="Overview of process activity and system statistics.",
            font=("Arial", 10)
        ).pack(anchor="w", pady=(0, 15))

        # Statistics cards
        cards_frame = ttk.Frame(self)
        cards_frame.pack(fill="x", pady=(0, 20))

        statistics = [
            ("Total Processes", "total"),
            ("Active Processes", "active"),
            ("New", "new"),
            ("Ready", "ready"),
            ("Running", "running"),
            ("Waiting", "waiting"),
            ("Suspended", "suspended"),
            ("Terminated", "terminated")
        ]

        for index, (title, key) in enumerate(statistics):
            row = index // 4
            column = index % 4

            card = ttk.LabelFrame(
                cards_frame,
                text=title,
                padding=15
            )

            card.grid(
                row=row,
                column=column,
                padx=7,
                pady=7,
                sticky="nsew"
            )

            value_label = ttk.Label(
                card,
                text="0",
                font=("Arial", 22, "bold")
            )

            value_label.pack(anchor="center")

            self.stat_labels[key] = value_label

        for column in range(4):
            cards_frame.columnconfigure(column, weight=1)

        # Recent processes section
        recent_frame = ttk.LabelFrame(
            self,
            text="Recent Processes",
            padding=10
        )

        recent_frame.pack(fill="both", expand=True)

        columns = (
            "pid",
            "name",
            "state",
            "priority",
            "memory"
        )

        self.recent_table = ttk.Treeview(
            recent_frame,
            columns=columns,
            show="headings",
            height=10
        )

        headings = {
            "pid": "PID",
            "name": "Process Name",
            "state": "State",
            "priority": "Priority",
            "memory": "Memory (MB)"
        }

        widths = {
            "pid": 100,
            "name": 220,
            "state": 150,
            "priority": 120,
            "memory": 150
        }

        for column in columns:
            self.recent_table.heading(
                column,
                text=headings[column]
            )

            self.recent_table.column(
                column,
                width=widths[column],
                anchor="center"
            )

        self.recent_table.pack(
            fill="both",
            expand=True
        )

        # State colors
        self.recent_table.tag_configure(
            "ready",
            foreground="green"
        )

        self.recent_table.tag_configure(
            "running",
            foreground="blue"
        )

        self.recent_table.tag_configure(
            "waiting",
            foreground="orange"
        )

        self.recent_table.tag_configure(
            "suspended",
            foreground="purple"
        )

        self.recent_table.tag_configure(
            "terminated",
            foreground="red"
        )

    def refresh_dashboard(self):
        """Retrieve current process data and update dashboard statistics."""

        processes = self.process_manager.get_all_processes()

        # Count processes in each state
        state_counts = {
            state: 0
            for state in ProcessState
        }

        for process in processes:
            state_counts[process.state] += 1

        # Update statistic cards
        statistics = {
            "total": len(processes),
            "active": self.process_manager.get_process_count(),
            "new": state_counts[ProcessState.NEW],
            "ready": state_counts[ProcessState.READY],
            "running": state_counts[ProcessState.RUNNING],
            "waiting": state_counts[ProcessState.WAITING],
            "suspended": state_counts[ProcessState.SUSPENDED],
            "terminated": state_counts[ProcessState.TERMINATED]
        }

        for key, value in statistics.items():
            self.stat_labels[key].config(text=str(value))

        # Clear previous table entries
        for item in self.recent_table.get_children():
            self.recent_table.delete(item)

        # Display the five most recently created processes
        recent_processes = sorted(
            processes,
            key=lambda process: process.pid,
            reverse=True
        )[:5]

        for process in recent_processes:
            self.recent_table.insert(
                "",
                "end",
                iid=str(process.pid),
                values=(
                    process.pid,
                    process.name,
                    process.state.value,
                    process.priority,
                    process.memory_size
                ),
                tags=(process.state.name.lower(),)
            )
