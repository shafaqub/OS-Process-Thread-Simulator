
import tkinter as tk
from tkinter import ttk

from core.process_manager import ProcessManager
from gui.dashboard import Dashboard
from gui.process_view import ProcessView


class ProcessThreadSimulator:
    """
    Main application window.

    Initializes shared managers and handles navigation
    between the simulator's GUI pages.
    """

    def __init__(self, root):
        self.root = root
        self.root.title("Process & Thread Management Simulator")
        self.root.geometry("1200x750")
        self.root.minsize(950, 600)

        # Shared backend manager
        self.process_manager = ProcessManager()

        self.configure_styles()
        self.create_layout()
        self.create_pages()

        self.show_page("dashboard")

    def configure_styles(self):
        """Configure application-wide widget styles."""

        style = ttk.Style()

        style.configure(
            "Title.TLabel",
            font=("Arial", 17, "bold")
        )

        style.configure(
            "Navigation.TButton",
            font=("Arial", 11),
            padding=10
        )

    def create_layout(self):
        """Create the main application layout."""

        # Application heading
        header = ttk.Frame(self.root, padding=15)
        header.pack(fill="x")

        ttk.Label(
            header,
            text="PROCESS & THREAD MANAGEMENT SIMULATOR",
            style="Title.TLabel"
        ).pack(side="left")

        ttk.Separator(
            self.root,
            orient="horizontal"
        ).pack(fill="x")

        # Main content area
        self.main_area = ttk.Frame(self.root)
        self.main_area.pack(
            fill="both",
            expand=True
        )

        # Navigation sidebar
        self.sidebar = ttk.Frame(
            self.main_area,
            padding=12
        )

        self.sidebar.pack(
            side="left",
            fill="y"
        )

        ttk.Label(
            self.sidebar,
            text="NAVIGATION",
            font=("Arial", 10, "bold")
        ).pack(anchor="w", pady=(5, 15))

        ttk.Button(
            self.sidebar,
            text="Dashboard",
            style="Navigation.TButton",
            command=lambda: self.show_page("dashboard")
        ).pack(fill="x", pady=5)

        ttk.Button(
            self.sidebar,
            text="Process Management",
            style="Navigation.TButton",
            command=lambda: self.show_page("processes")
        ).pack(fill="x", pady=5)

        ttk.Separator(
            self.sidebar,
            orient="horizontal"
        ).pack(fill="x", pady=15)

        ttk.Label(
            self.sidebar,
            text="More modules\ncoming soon",
            foreground="gray",
            justify="left"
        ).pack(anchor="w")

        # Page display area
        self.page_container = ttk.Frame(
            self.main_area,
            padding=10
        )

        self.page_container.pack(
            side="left",
            fill="both",
            expand=True
        )

    def create_pages(self):
        """Initialize pages using the shared ProcessManager."""

        self.dashboard = Dashboard(
            self.page_container,
            self.process_manager
        )

        self.process_view = ProcessView(
            self.page_container,
            self.process_manager,
            on_process_change=self.dashboard.refresh_dashboard
        )

    def show_page(self, page_name):
        """Display the selected application page."""

        self.dashboard.pack_forget()
        self.process_view.pack_forget()

        if page_name == "dashboard":
            self.dashboard.refresh_dashboard()
            self.dashboard.pack(fill="both", expand=True)

        elif page_name == "processes":
            self.process_view.refresh_processes()
            self.process_view.pack(fill="both", expand=True)


if __name__ == "__main__":
    root = tk.Tk()
    app = ProcessThreadSimulator(root)
    root.mainloop()
