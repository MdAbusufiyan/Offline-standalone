from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk

try:
    from .about import create_about_page
    from .stoichiometry_ui import create_stoichiometry_ui
    from .flow_ui import create_flow_ui
    from .rmc_ui import create_rmc_ui
    from .draw import MoleculeEditor
    from .help import (
        create_calculator_help_page,
        create_draw_help_page,
        create_safety_help_page,
    )
    from .safety_search import MasterSafetyApp
except ImportError:
    from about import create_about_page
    from stoichiometry_ui import create_stoichiometry_ui
    from flow_ui import create_flow_ui
    from rmc_ui import create_rmc_ui
    from draw import MoleculeEditor
    from help import (
        create_calculator_help_page,
        create_draw_help_page,
        create_safety_help_page,
    )
    from safety_search import MasterSafetyApp

class MasterWindow(tk.Tk):

    def __init__(self):
        super().__init__()
        ttk.Style(self).map(
            "TNotebook.Tab",
            background=[("selected", "#E4EDF2")],
            foreground=[("selected", "#243746")],
            font=[("selected", ("Segoe UI", 9, "bold"))],
        )
        self.title("MY Workspace")
        icon_path = Path(__file__).resolve().parent / "assets" / "ico.ico"
        if sys.platform == "win32":
            self.iconbitmap(str(icon_path))
        with Image.open(icon_path) as icon:
            self._app_icon = ImageTk.PhotoImage(
                icon.resize((64, 64), Image.Resampling.LANCZOS)
            )
        self.iconphoto(True, self._app_icon)
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        self.minsize(screen_width, screen_height)
        self.state("zoomed")
        self.create_main_layout()

    # -------------------------------------------------
    # MAIN LAYOUT
    # -------------------------------------------------

    def create_main_layout(self):
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill="both", expand=True)

        # ttk.Label(
        #     main_frame, text="MYRMC", font=("Segoe UI", 20, "bold")
        # ).pack(anchor="w")
        # ttk.Label(
        #     main_frame,
        #     text="Scientific Process Planning and Raw Material Costing",
        # ).pack(anchor="w", pady=(4, 16))
        # ttk.Separator(main_frame, orient="horizontal").pack(fill="x")

        self.workspace_tabs = ttk.Notebook(main_frame)
        self.workspace_tabs.pack(fill="both", expand=True, pady=(14, 0))

        self.calculator_page = ttk.Frame(self.workspace_tabs)
        self.drawing_page = ttk.Frame(self.workspace_tabs)
        self.safety_page = ttk.Frame(self.workspace_tabs)
        self.about_page = ttk.Frame(self.workspace_tabs)
        self.workspace_tabs.add(self.calculator_page, text="Calculator")
        self.workspace_tabs.add(self.drawing_page, text="Atom Draw")
        self.workspace_tabs.add(self.safety_page, text="Safety")
        self.workspace_tabs.add(self.about_page, text="About")
        create_about_page(self.about_page)

        self.calculator_tabs = ttk.Notebook(self.calculator_page)
        self.calculator_tabs.pack(fill="both", expand=True)

        # The calculator tools live one level below the main workspace tabs.
        self.rmc_page = ttk.Frame(self.calculator_tabs)
        self.stoichiometry_page = ttk.Frame(self.calculator_tabs)
        self.flow_page = ttk.Frame(self.calculator_tabs)
        self.help_page = ttk.Frame(self.calculator_tabs)
        self.calculator_tabs.add(self.rmc_page, text="RMC Calculator")
        self.calculator_tabs.add(self.stoichiometry_page, text="Stoichiometry")
        self.calculator_tabs.add(self.flow_page, text="Flow Chemistry")
        self.calculator_tabs.add(self.help_page, text="Help")

        self.drawing_tabs = ttk.Notebook(self.drawing_page)
        self.drawing_tabs.pack(fill="both", expand=True)
        self.drawing_editor_page = ttk.Frame(self.drawing_tabs)
        self.drawing_help_page = ttk.Frame(self.drawing_tabs)
        self.drawing_tabs.add(self.drawing_editor_page, text="Draw")
        self.drawing_tabs.add(self.drawing_help_page, text="Help")

        self.safety_tabs = ttk.Notebook(self.safety_page)
        self.safety_tabs.pack(fill="both", expand=True)
        self.safety_content_page = ttk.Frame(self.safety_tabs)
        self.safety_help_page = ttk.Frame(self.safety_tabs)
        self.safety_tabs.add(self.safety_content_page, text="Safety")
        self.safety_tabs.add(self.safety_help_page, text="Help")
        self.safety_ui = MasterSafetyApp(self.safety_content_page)
        create_safety_help_page(self.safety_help_page)

        self.rmc_ui = create_rmc_ui(self.rmc_page)
        self.stoichiometry_ui = create_stoichiometry_ui(self.stoichiometry_page)
        self.flow_ui = create_flow_ui(self.flow_page)
        self.drawing_ui = MoleculeEditor(self.drawing_editor_page)
        self.create_draw_help_page()
        create_calculator_help_page(self.help_page)

    def create_draw_help_page(self):
        create_draw_help_page(self.drawing_help_page)

if __name__ == "__main__":
    app = MasterWindow()
    app.mainloop()
