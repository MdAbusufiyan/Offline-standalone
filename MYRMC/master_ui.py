"""Tabbed host for the standalone RMC and stoichiometry interfaces."""

import tkinter as tk
from tkinter import ttk

try:
    from .ui import create_rmc_ui
    from .stoichiometry_ui import StoichiometryUI
except ImportError:
    from ui import create_rmc_ui
    from stoichiometry_ui import StoichiometryUI


class MasterWindow(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("MYRMC Workspace")
        self.geometry("1250x780")
        self.minsize(1000, 650)
        self.create_main_layout()

    # -------------------------------------------------
    # MAIN LAYOUT
    # -------------------------------------------------

    def create_main_layout(self):
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame, text="MYRMC", font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")
        ttk.Label(
            main_frame,
            text="Scientific Process Planning and Raw Material Costing",
        ).pack(anchor="w", pady=(4, 16))
        ttk.Separator(main_frame, orient="horizontal").pack(fill="x")

        self.tabs = ttk.Notebook(main_frame)
        self.tabs.pack(fill="both", expand=True, pady=(14, 0))

        self.rmc_page = ttk.Frame(self.tabs, padding=20)
        self.stoichiometry_page = ttk.Frame(self.tabs, padding=20)
        self.tabs.add(self.rmc_page, text="RMC Calculator")
        self.tabs.add(self.stoichiometry_page, text="Stoichiometry")
        create_rmc_ui(self.rmc_page)
        self.stoichiometry_ui = StoichiometryUI(self.stoichiometry_page)


if __name__ == "__main__":
    app = MasterWindow()
    app.mainloop()
