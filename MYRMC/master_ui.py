"""Tabbed host for the standalone RMC and stoichiometry interfaces."""

import tkinter as tk
from tkinter import ttk

try:
    from .stoichiometry_ui import create_stoichiometry_ui
    from .rmc_ui import create_rmc_ui
    from .spreadsheet_io import TABLE_HEADERS
    from .stoichiometry_ui import StoichiometryUI
except ImportError:
    from stoichiometry_ui import create_stoichiometry_ui
    from rmc_ui import create_rmc_ui
    from spreadsheet_io import TABLE_HEADERS
    from stoichiometry_ui import StoichiometryUI

class MasterWindow(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("MY Workspace")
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

        self.tabs = ttk.Notebook(main_frame)
        self.tabs.pack(fill="both", expand=True, pady=(14, 0))

        # Each calculator provides its own consistent content padding.
        self.rmc_page = ttk.Frame(self.tabs)
        self.stoichiometry_page = ttk.Frame(self.tabs)
        self.help_page = ttk.Frame(self.tabs)
        self.tabs.add(self.stoichiometry_page, text="Stoichiometry")
        self.tabs.add(self.rmc_page, text="RMC Calculator")
        self.tabs.add(self.help_page, text="Help")
        self.rmc_ui = create_rmc_ui(self.rmc_page)
        self.stoichiometry_ui = create_stoichiometry_ui(self.stoichiometry_page)
        self.create_help_page()

    def create_help_page(self):
        rmc_descriptions = [
            "Material, intermediate, or process-stage name used to identify this row.",
            "Chemical Abstracts Service registry number for identifying the substance.",
            "Choose REAGENT, SOLVENT, MOLARITY SOLUTION, W/W, STAGE, or FINAL. STAGE and FINAL identify process stages; FINAL also carries the target batch quantity.",
            "Active content or solution strength, entered as a percentage. The interpretation depends on the selected material type.",
            "Molar mass of the substance, in grams per mole. Used for reagents and process stages where required.",
            "Density in grams per millilitre. Used for solvent and molarity-solution materials.",
            "Expected process-stage yield as a percentage. Required for stage rows.",
            "Stoichiometric equivalent relative to the preceding base material. Required for material types other than W/W.",
            "For a FINAL row, enter the target batch mass in kilograms. For other applicable rows, the calculator reports the required quantity in kilograms.",
            "Percentage of a material quantity expected to be recovered. Used when determining the quantity treated as consumed.",
            "Quantity treated as consumed, in kilograms, after applying the recovery input. Stage rows do not have a consumed quantity.",
            "Purchase cost per kilogram for a material, in rupees. For process stages, the calculator displays the cumulative stage cost per kilogram.",
            "Calculated cost attributed to this material or process stage, in rupees. Stage rows show cumulative cost through that stage.",
            "This row's share of the final process cost, expressed as a percentage.",
        ]
        stoich_descriptions = [
            "Substance or solution name for identifying this calculation row.",
            "Chemical Abstracts Service registry number, when available.",
            "Select the calculation to perform for this row. It determines which input cells are enabled and which result is produced.",
            "Mass of the base material in grams. Used as the reference amount in applicable reagent calculations.",
            "Amount of substance in moles for the selected calculation.",
            "Molar mass of the base substance, in grams per mole.",
            "Molar mass of the reagent, in grams per mole.",
            "Stoichiometric equivalent specified for the reagent relative to the base amount.",
            "Assay or solution strength as a percentage, according to the selected calculation.",
            "Mass in grams. Depending on calculation type, this is the mass input used to determine amount or volume.",
            "Density of the liquid material, in grams per millilitre.",
            "Density of the pure solvent, in grams per millilitre.",
            "Density of the prepared solution, in grams per millilitre.",
            "Concentration input: molarity (mol/L) for MOLARITY VOLUME or normality (equivalents/L) for NORMALITY VOLUME.",
            "N-factor used for the selected normality calculation; it represents the reaction-dependent equivalents per mole.",
            "Calculated amount of substance required, in moles.",
            "Calculated required mass, in grams.",
            "Calculated liquid or solution volume, in millilitres.",
        ]

        canvas = tk.Canvas(self.help_page, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.help_page, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        content = ttk.Frame(canvas, padding=20)
        window_id = canvas.create_window((0, 0), window=content, anchor="nw")
        content.bind(
            "<Configure>",
            lambda event: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas.bind(
            "<Configure>",
            lambda event: canvas.itemconfigure(window_id, width=event.width),
        )

        ttk.Label(content, text="Column Guide", font=("Segoe UI", 20, "bold")).pack(
            anchor="w", pady=(0, 6)
        )
        ttk.Label(
            content,
            text="Descriptions follow the calculator's current fields and backend behavior. Units are shown where the application defines them.",
            wraplength=900,
            justify="left",
        ).pack(anchor="w", pady=(0, 16))

        self.add_help_section(content, "RMC Calculator Columns", TABLE_HEADERS, rmc_descriptions)
        self.add_help_section(
            content,
            "Stoichiometry Columns",
            StoichiometryUI.HEADERS,
            stoich_descriptions,
        )

    @staticmethod
    def add_help_section(parent, title, headers, descriptions):
        section = ttk.LabelFrame(parent, text=title, padding=12)
        section.pack(fill="x", expand=True, pady=(0, 16))
        section.columnconfigure(1, weight=1)

        for row, (header, description) in enumerate(zip(headers, descriptions)):
            ttk.Label(section, text=header, font=("Segoe UI", 10, "bold")).grid(
                row=row, column=0, sticky="nw", padx=(0, 18), pady=5
            )
            ttk.Label(
                section,
                text=description,
                wraplength=850,
                justify="left",
            ).grid(row=row, column=1, sticky="new", pady=5)

if __name__ == "__main__":
    app = MasterWindow()
    app.mainloop()
