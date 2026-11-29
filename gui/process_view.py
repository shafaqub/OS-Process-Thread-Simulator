
import tkinter as tk
from tkinter import ttk, messagebox


class ProcessView(ttk.Frame):
    """
    Improved graphical interface for process management.

    Features:
    - Process creation with input validation
    - Process search and state filtering
    - Process lifecycle operations
    - Process details popup
    - Automatic dashboard refresh
    """

    def __init__(self, parent, process_manager, on_process_change=None):
        super().__init__(parent, padding=18)

        self.process_manager = process_manager
        self.on_process_change = on_process_change

        self.search_var = tk.StringVar()
        self.state_filter_var = tk.StringVar(value="All States")
        self.status_var = tk.StringVar(value="Ready")

        self.configure_styles()
        self.create_widgets()
        self.refresh_processes()

    # --------------------------------------------------
    # STYLES
    # --------------------------------------------------

    def configure_styles(self):
        style = ttk.Style(self)

        style.configure(
            "PageTitle.TLabel",
            font=("Segoe UI", 21, "bold")
        )

        style.configure(
            "Description.TLabel",
            font=("Segoe UI", 10)
        )

        style.configure(
            "SectionTitle.TLabel",
            font=("Segoe UI", 11, "bold")
        )

        style.configure(
            "Primary.TButton",
            font=("Segoe UI", 9, "bold"),
            padding=(12, 7)
        )

        style.configure(
            "Action.TButton",
            font=("Segoe UI", 9),
            padding=(10, 6)
        )

        style.configure(
            "Treeview",
            font=("Segoe UI", 9),
            rowheight=30
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            padding=8
        )

    # --------------------------------------------------
    # MAIN GUI
    # --------------------------------------------------

    def create_widgets(self):

        # Page heading
        heading_frame = ttk.Frame(self)
        heading_frame.pack(fill="x", pady=(0, 15))

        ttk.Label(
            heading_frame,
            text="Process Management",
            style="PageTitle.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            heading_frame,
            text="Create, monitor, search and manage operating system processes.",
            style="Description.TLabel"
        ).pack(anchor="w", pady=(4, 0))

        self.create_form()
        self.create_search_section()
        self.create_action_buttons()
        self.create_process_table()

        # Status bar
        status_frame = ttk.Frame(self)
        status_frame.pack(fill="x", pady=(8, 0))

        ttk.Label(
            status_frame,
            textvariable=self.status_var,
            foreground="gray"
        ).pack(side="left")

        self.count_label = ttk.Label(
            status_frame,
            text="Active: 0 | Total: 0 | Showing: 0",
            font=("Segoe UI", 9, "bold")
        )
        self.count_label.pack(side="right")

    # --------------------------------------------------
    # INPUT VALIDATION
    # --------------------------------------------------

    @staticmethod
    def validate_integer_input(value):
        """
        Allow only non-negative whole numbers.
        Empty input is allowed while the user is typing.
        """

        return value == "" or value.isdigit()

    @staticmethod
    def validate_memory_input(value):
        """
        Allow positive decimal numbers.
        Examples: 100, 256, 12.5
        """

        if value == "":
            return True

        if value.count(".") > 1:
            return False

        return all(
            character.isdigit() or character == "."
            for character in value
        )

    @staticmethod
    def validate_name_input(value):
        """Prevent process names exceeding 150 characters."""

        return len(value) <= 150

    # --------------------------------------------------
    # PROCESS CREATION FORM
    # --------------------------------------------------

    def create_form(self):

        form = ttk.LabelFrame(
            self,
            text="Create New Process",
            padding=14
        )
        form.pack(fill="x", pady=(0, 14))

        integer_validation = (
            self.register(self.validate_integer_input),
            "%P"
        )

        memory_validation = (
            self.register(self.validate_memory_input),
            "%P"
        )

        name_validation = (
            self.register(self.validate_name_input),
            "%P"
        )

        # Process name
        ttk.Label(form, text="Process Name").grid(
            row=0, column=0, sticky="w", padx=6, pady=5
        )

        self.name_entry = ttk.Entry(
            form,
            width=22,
            validate="key",
            validatecommand=name_validation
        )
        self.name_entry.grid(
            row=1, column=0, sticky="ew", padx=6, pady=5
        )

        # Parent PID
        ttk.Label(form, text="Parent PID").grid(
            row=0, column=1, sticky="w", padx=6, pady=5
        )

        self.ppid_entry = ttk.Entry(
            form,
            width=13,
            validate="key",
            validatecommand=integer_validation
        )
        self.ppid_entry.insert(0, "0")
        self.ppid_entry.grid(
            row=1, column=1, sticky="ew", padx=6, pady=5
        )

        # Priority
        ttk.Label(form, text="Priority").grid(
            row=0, column=2, sticky="w", padx=6, pady=5
        )

        self.priority_entry = ttk.Entry(
            form,
            width=13,
            validate="key",
            validatecommand=integer_validation
        )
        self.priority_entry.insert(0, "1")
        self.priority_entry.grid(
            row=1, column=2, sticky="ew", padx=6, pady=5
        )

        # Memory
        ttk.Label(form, text="Memory (MB)").grid(
            row=0, column=3, sticky="w", padx=6, pady=5
        )

        self.memory_entry = ttk.Entry(
            form,
            width=13,
            validate="key",
            validatecommand=memory_validation
        )
        self.memory_entry.insert(0, "100")
        self.memory_entry.grid(
            row=1, column=3, sticky="ew", padx=6, pady=5
        )

        # Buttons
        button_frame = ttk.Frame(form)
        button_frame.grid(
            row=1, column=4, padx=(12, 5), pady=5
        )

        ttk.Button(
            button_frame,
            text="Create Process",
            style="Primary.TButton",
            command=self.create_process
        ).pack(fill="x")

        ttk.Button(
            button_frame,
            text="Clear Form",
            command=self.clear_form
        ).pack(fill="x", pady=(5, 0))

        for column in range(4):
            form.columnconfigure(column, weight=1)

        self.name_entry.bind(
            "<Return>",
            lambda event: self.create_process()
        )

    def clear_form(self):
        """Reset form fields to their default values."""

        self.name_entry.delete(0, tk.END)

        self.ppid_entry.delete(0, tk.END)
        self.ppid_entry.insert(0, "0")

        self.priority_entry.delete(0, tk.END)
        self.priority_entry.insert(0, "1")

        self.memory_entry.delete(0, tk.END)
        self.memory_entry.insert(0, "100")

        self.name_entry.focus_set()

        self.status_var.set("Form cleared.")

    def create_process(self):
        """Validate form data and create a process."""

        try:
            name = self.name_entry.get().strip()

            if not name:
                raise ValueError("Please enter a process name.")

            ppid_text = self.ppid_entry.get().strip()
            priority_text = self.priority_entry.get().strip()
            memory_text = self.memory_entry.get().strip()

            if not ppid_text:
                raise ValueError("Parent PID cannot be empty.")

            if not priority_text:
                raise ValueError("Priority cannot be empty.")

            if not memory_text or memory_text == ".":
                raise ValueError("Please enter a valid memory size.")

            ppid = int(ppid_text)
            priority = int(priority_text)
            memory_size = float(memory_text)

            if memory_size.is_integer():
                memory_size = int(memory_size)

            process = self.process_manager.create_process(
                name=name,
                ppid=ppid,
                priority=priority,
                memory_size=memory_size
            )

            messagebox.showinfo(
                "Process Created",
                f"Process created successfully!\n\n"
                f"Name: {process.name}\n"
                f"PID: {process.pid}\n"
                f"Parent PID: {process.ppid}\n"
                f"Priority: {process.priority}\n"
                f"Memory: {process.memory_size} MB\n"
                f"Initial State: {process.state.value}"
            )

            self.clear_form()
            self.refresh_processes()
            self.notify_process_change()

            self.status_var.set(
                f"Successfully created process {process.pid}."
            )

        except ValueError as error:
            messagebox.showerror(
                "Invalid Process Information",
                str(error)
            )
            self.status_var.set("Process creation failed.")

    # --------------------------------------------------
    # SEARCH AND FILTER
    # --------------------------------------------------

    def create_search_section(self):

        search_frame = ttk.LabelFrame(
            self,
            text="Search and Filter Processes",
            padding=10
        )
        search_frame.pack(fill="x", pady=(0, 14))

        ttk.Label(
            search_frame,
            text="Search by PID or Name:"
        ).pack(side="left", padx=(5, 8))

        self.search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=30
        )
        self.search_entry.pack(side="left", padx=5)

        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_processes()
        )

        ttk.Label(
            search_frame,
            text="Process State:"
        ).pack(side="left", padx=(20, 8))

        states = [
            "All States",
            "New",
            "Ready",
            "Running",
            "Waiting",
            "Suspended",
            "Terminated"
        ]

        self.state_filter = ttk.Combobox(
            search_frame,
            textvariable=self.state_filter_var,
            values=states,
            state="readonly",
            width=16
        )
        self.state_filter.pack(side="left", padx=5)

        self.state_filter.bind(
            "<<ComboboxSelected>>",
            lambda event: self.refresh_processes()
        )

        ttk.Button(
            search_frame,
            text="Clear Search",
            command=self.clear_search
        ).pack(side="right", padx=5)

    def clear_search(self):
        """Clear search text and reset state filter."""

        self.search_var.set("")
        self.state_filter_var.set("All States")
        self.refresh_processes()

    # --------------------------------------------------
    # PROCESS TABLE
    # --------------------------------------------------

    def create_process_table(self):

        table_frame = ttk.LabelFrame(
            self,
            text="Process List",
            padding=10
        )
        table_frame.pack(fill="both", expand=True)

        columns = (
            "pid",
            "ppid",
            "name",
            "state",
            "priority",
            "memory",
            "threads",
            "cpu_time"
        )

        self.process_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12,
            selectmode="browse"
        )

        headings = {
            "pid": "PID",
            "ppid": "PPID",
            "name": "Process Name",
            "state": "State",
            "priority": "Priority",
            "memory": "Memory (MB)",
            "threads": "Threads",
            "cpu_time": "CPU Time"
        }

        widths = {
            "pid": 75,
            "ppid": 75,
            "name": 170,
            "state": 105,
            "priority": 80,
            "memory": 110,
            "threads": 85,
            "cpu_time": 100
        }

        for column in columns:
            self.process_table.heading(
                column,
                text=headings[column]
            )

            self.process_table.column(
                column,
                width=widths[column],
                minwidth=60,
                anchor="center"
            )

        # State colors
        self.process_table.tag_configure(
            "new",
            foreground="#64748B"
        )

        self.process_table.tag_configure(
            "ready",
            foreground="#15803D"
        )

        self.process_table.tag_configure(
            "running",
            foreground="#2563EB"
        )

        self.process_table.tag_configure(
            "waiting",
            foreground="#C2410C"
        )

        self.process_table.tag_configure(
            "suspended",
            foreground="#7E22CE"
        )

        self.process_table.tag_configure(
            "terminated",
            foreground="#DC2626"
        )

        # Scrollbars
        vertical_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.process_table.yview
        )

        horizontal_scrollbar = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.process_table.xview
        )

        self.process_table.configure(
            yscrollcommand=vertical_scrollbar.set,
            xscrollcommand=horizontal_scrollbar.set
        )

        self.process_table.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        vertical_scrollbar.grid(
            row=0,
            column=1,
            sticky="ns"
        )

        horizontal_scrollbar.grid(
            row=1,
            column=0,
            sticky="ew"
        )

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.process_table.bind(
            "<Double-1>",
            lambda event: self.view_details()
        )

    # --------------------------------------------------
    # PROCESS ACTIONS
    # --------------------------------------------------

    def create_action_buttons(self):

        action_frame = ttk.LabelFrame(
            self,
            text="Process State Controls",
            padding=10
        )
        action_frame.pack(
            fill="x",
            side="bottom",
            pady=(10, 5)
        )

        buttons = [
            ("Admit (NEW → READY)", self.admit_process),
            ("Suspend", self.suspend_process),
            ("Resume", self.resume_process),
            ("Terminate", self.terminate_process),
            ("View Details", self.view_details)
        ]

        for text, command in buttons:
            ttk.Button(
                action_frame,
                text=text,
                style="Action.TButton",
                command=command
            ).pack(side="left", padx=5)

        ttk.Button(
            action_frame,
            text="Refresh",
            command=self.refresh_processes
        ).pack(side="right", padx=5)


    def get_selected_pid(self):
        """Return the selected process PID."""

        selection = self.process_table.selection()

        if not selection:
            messagebox.showwarning(
                "No Process Selected",
                "Please select a process from the table first."
            )
            return None

        return int(selection[0])

    def admit_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        try:
            self.process_manager.admit_process(pid)

            self.refresh_processes()
            self.notify_process_change()

            self.status_var.set(
                f"Process {pid} admitted successfully."
            )

        except ValueError as error:
            messagebox.showerror("Admission Error", str(error))

    def suspend_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        try:
            self.process_manager.suspend_process(pid)

            self.refresh_processes()
            self.notify_process_change()

            self.status_var.set(
                f"Process {pid} suspended successfully."
            )

        except ValueError as error:
            messagebox.showerror("Suspension Error", str(error))

    def resume_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        try:
            self.process_manager.resume_process(pid)

            self.refresh_processes()
            self.notify_process_change()

            self.status_var.set(
                f"Process {pid} resumed successfully."
            )

        except ValueError as error:
            messagebox.showerror("Resume Error", str(error))

    def terminate_process(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        confirm = messagebox.askyesno(
            "Confirm Termination",
            f"Are you sure you want to terminate process {pid}?\n\n"
            "This operation cannot be undone."
        )

        if not confirm:
            return

        try:
            self.process_manager.terminate_process(pid)

            self.refresh_processes()
            self.notify_process_change()

            self.status_var.set(
                f"Process {pid} terminated successfully."
            )

        except ValueError as error:
            messagebox.showerror(
                "Termination Error",
                str(error)
            )

    # --------------------------------------------------
    # PROCESS DETAILS
    # --------------------------------------------------

    def view_details(self):

        pid = self.get_selected_pid()

        if pid is None:
            return

        process = self.process_manager.get_process(pid)

        if process is None:
            messagebox.showerror(
                "Process Not Found",
                "The selected process no longer exists."
            )
            return

        details = tk.Toplevel(self)
        details.title(f"Process Details - PID {pid}")
        details.geometry("430x430")
        details.minsize(380, 350)
        details.transient(self.winfo_toplevel())

        container = ttk.Frame(details, padding=20)
        container.pack(fill="both", expand=True)

        ttk.Label(
            container,
            text="Process Details",
            font=("Segoe UI", 17, "bold")
        ).pack(anchor="w", pady=(0, 15))

        information = [
            ("Process ID (PID)", process.pid),
            ("Parent PID (PPID)", process.ppid),
            ("Process Name", process.name),
            ("Current State", process.state.value),
            ("Priority", process.priority),
            ("Memory Allocation", f"{process.memory_size} MB"),
            ("Associated Threads", len(process.threads)),
            ("Thread IDs", process.threads if process.threads else "None"),
            ("CPU Time", f"{process.cpu_time:.2f}"),
            (
                "Creation Time",
                process.creation_time.strftime("%Y-%m-%d %H:%M:%S")
            )
        ]

        for label, value in information:

            row = ttk.Frame(container)
            row.pack(fill="x", pady=5)

            ttk.Label(
                row,
                text=f"{label}:",
                font=("Segoe UI", 9, "bold"),
                width=20
            ).pack(side="left", anchor="w")

            ttk.Label(
                row,
                text=str(value),
                wraplength=210
            ).pack(side="left", anchor="w")

        ttk.Button(
            container,
            text="Close",
            command=details.destroy
        ).pack(anchor="e", pady=(20, 0))

        details.grab_set()

    # --------------------------------------------------
    # REFRESH AND FILTER
    # --------------------------------------------------

    def refresh_processes(self):
        """Reload process data and apply current search/filter."""

        for item in self.process_table.get_children():
            self.process_table.delete(item)

        processes = self.process_manager.get_all_processes()

        search_text = self.search_var.get().strip().lower()
        selected_state = self.state_filter_var.get()

        visible_count = 0

        for process in processes:

            # Search by PID or process name
            if search_text:
                if (
                    search_text not in str(process.pid).lower()
                    and search_text not in process.name.lower()
                ):
                    continue

            # Filter by process state
            if selected_state != "All States":
                if process.state.value != selected_state:
                    continue

            state_tag = process.state.name.lower()

            self.process_table.insert(
                "",
                "end",
                iid=str(process.pid),
                values=(
                    process.pid,
                    process.ppid,
                    process.name,
                    process.state.value,
                    process.priority,
                    process.memory_size,
                    len(process.threads),
                    f"{process.cpu_time:.2f}"
                ),
                tags=(state_tag,)
            )

            visible_count += 1

        self.count_label.config(
            text=(
                f"Active: {self.process_manager.get_process_count()} "
                f"| Total: {self.process_manager.get_total_process_count()} "
                f"| Showing: {visible_count}"
            )
        )

        self.status_var.set(
            f"Displaying {visible_count} of {len(processes)} processes."
        )

    # --------------------------------------------------
    # DASHBOARD NOTIFICATION
    # --------------------------------------------------

    def notify_process_change(self):
        """Notify the main application that process data changed."""

        if self.on_process_change is not None:
            self.on_process_change()
