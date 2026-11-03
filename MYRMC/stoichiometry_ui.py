"""Stoichiometry table UI. Calculations are provided by stoichiometry_engine."""

import tkinter as tk
from tkinter import messagebox, ttk

from tksheet import Sheet

try:
    from . import stoichiometry_engine as engine
except ImportError:
    import stoichiometry_engine as engine


class StoichiometryWindow(tk.Tk):

    HEADERS = [
        "Material Name",
        "Calculation Type",
        "Base Qty (g)",
        "Base Moles (mol)",
        "Base MW (g/mol)",
        "Reagent MW (g/mol)",
        "Equivalent",
        "Strength (%)",
        "Mass (g)",
        "Density (g/mL)",
        "Pure Density (g/mL)",
        "Solution Density (g/mL)",
        "Concentration (M/N)",
        "N-Factor",
        "Required Moles (mol)",
        "Required Mass (g)",
        "Volume (mL)",
    ]

    CALCULATION_TYPES = [
        "MOLES",
        "ASSAY CORRECTED MASS",
        "STOICHIOMETRIC MOLES",
        "REAGENT REQUIREMENT",
        "REAGENT MASS",
        "LIQUID VOLUME",
        "PREPARED SOLVENT VOLUME",
        "MOLARITY VOLUME",
        "NORMALITY VOLUME",
    ]

    # Input columns that apply to each calculation type.
    EDITABLE_COLUMNS = {
        "MOLES": {8, 4},
        "ASSAY CORRECTED MASS": {8, 7},
        "STOICHIOMETRIC MOLES": {3, 6},
        "REAGENT REQUIREMENT": {2, 4, 5, 6, 7},
        "REAGENT MASS": {3, 5, 7},
        "LIQUID VOLUME": {8, 9},
        "PREPARED SOLVENT VOLUME": {2, 6, 7, 10, 11},
        "MOLARITY VOLUME": {3, 12},
        "NORMALITY VOLUME": {3, 12, 13},
    }

    OUTPUT_COLUMNS = {14, 15, 16}

    def __init__(self):
        super().__init__()
        self.title("Stoichiometry Calculator")
        self.geometry("1250x720")
        self.minsize(1000, 600)
        self.create_main_layout()

    # -------------------------------------------------
    # MAIN LAYOUT
    # -------------------------------------------------

    def create_main_layout(self):
        main_frame = ttk.Frame(self, padding=20)
        main_frame.pack(fill="both", expand=True)

        ttk.Label(
            main_frame, text="Stoichiometry Calculator", font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")
        ttk.Label(
            main_frame,
            text="Scientific Process Planning and Raw Material Costing",
        ).pack(anchor="w", pady=(4, 16))
        ttk.Separator(main_frame, orient="horizontal").pack(fill="x")

        recipe_frame = ttk.LabelFrame(main_frame, text="Stoichiometry Table", padding=10)
        recipe_frame.pack(fill="both", expand=True, pady=(18, 0))

        button_frame = ttk.Frame(recipe_frame)
        button_frame.pack(side="top", anchor="nw", fill="x")
        self.create_button(button_frame, "Calculate Stoichiometry", self.calculate_rows)
        self.create_button(button_frame, "Delete Selected", self.delete_rows)
        self.create_button(button_frame, "Add Row +", self.add_row)

        empty_rows = [[""] * len(self.HEADERS) for _ in range(16)]
        self.stoich_sheet = Sheet(
            recipe_frame, data=empty_rows, height=300, theme="light blue"
        )
        self.stoich_sheet.headers(self.HEADERS)
        self.stoich_sheet.dropdown(
            "B",
            values=self.CALCULATION_TYPES,
            set_value="",
            state="readonly",
            validate_input=True,
        )
        self.stoich_sheet.extra_bindings("end_edit_cell", self.update_row_editability)
        self.stoich_sheet.enable_bindings(
            "single_select", "drag_select", "select_all", "column_width_resize",
            "double_click_column_resize", "arrowkeys", "right_click_popup_menu",
            "rc_insert_row", "rc_delete_row", "copy", "cut", "paste", "delete",
            "undo", "edit_cell",
        )

        widths = [
            150, 180, 110, 120, 125, 135, 90, 100, 95,
            115, 135, 145, 135, 95, 130, 125, 105,
        ]
        for column, width in enumerate(widths):
            self.stoich_sheet.column_width(column, width)
        self.stoich_sheet.default_header_height(42)
        self.stoich_sheet.default_row_height(28)

        for row_index in range(len(empty_rows)):
            self.update_row_editability(row_index=row_index, calculation_type="")

        self.stoich_sheet.pack(fill="both", expand=True)

        ttk.Label(
            recipe_frame,
            text="Choose a calculation type for each row. Enter values in the enabled cells, then select Calculate Stoichiometry.",
            foreground="#475467",
        ).pack(anchor="w", pady=(7, 0))

    # -------------------------------------------------
    # EDITABLE / READ-ONLY CELLS
    # -------------------------------------------------

    def update_row_editability(self, event=None, row_index=None, calculation_type=None):
        if event is not None:
            row_index, column_index = event.loc
            if column_index != 1:
                return
            calculation_type = event.value

        if row_index is None:
            return

        kind = str(calculation_type or "").strip().upper()
        editable = self.EDITABLE_COLUMNS.get(kind, set())

        for column in range(2, len(self.HEADERS)):
            cell = self.stoich_sheet.span(row_index, column)
            if column in self.OUTPUT_COLUMNS:
                cell.readonly(True)
                cell.highlight(bg="#EEF2F7", fg="#344054")
            else:
                disabled = column not in editable
                cell.readonly(disabled)
                if disabled:
                    cell.highlight(bg="#EEF2F7", fg="#344054")
                else:
                    cell.dehighlight()

    # -------------------------------------------------
    # TABLE ACTIONS
    # -------------------------------------------------

    def create_button(self, parent, text, command):
        ttk.Button(parent, text=text, command=command).pack(
            side="right", padx=2, pady=2
        )

    def add_row(self):
        self.stoich_sheet.insert_row()
        row_index = self.stoich_sheet.get_total_rows() - 1
        self.update_row_editability(row_index=row_index, calculation_type="")
        self.stoich_sheet.refresh()

    def delete_rows(self):
        rows = self.stoich_sheet.get_selected_rows(get_cells_as_rows=True)
        if not rows:
            messagebox.showinfo(
                "Delete Rows", "Please select one or more rows or cells.", parent=self
            )
            return
        self.stoich_sheet.del_rows(sorted(rows), data_indexes=False)
        self.stoich_sheet.refresh()

    # -------------------------------------------------
    # ENGINE DISPATCH
    # -------------------------------------------------

    @staticmethod
    def read_number(row, column, label, row_number):
        value = "" if row[column] is None else str(row[column]).strip()
        if not value:
            raise ValueError(f"Row {row_number}: {label} is required.")
        try:
            return float(value)
        except ValueError as error:
            raise ValueError(f"Row {row_number}: {label} must be a number.") from error

    def calculate_row(self, row, row_index):
        kind = str(row[1] or "").strip().upper()
        if kind not in self.EDITABLE_COLUMNS:
            raise ValueError(f"Row {row_index + 1}: select a calculation type.")
        number = lambda col, label: self.read_number(row, col, label, row_index + 1)

        if kind == "MOLES":
            value = engine.calculate_moles(number(8, "Mass"), number(4, "Molecular Weight"))
            return {14: value}
        if kind == "ASSAY CORRECTED MASS":
            value = engine.calculate_assay_corrected_mass(number(8, "Mass"), number(7, "Assay"))
            return {15: value}
        if kind == "STOICHIOMETRIC MOLES":
            value = engine.calculate_stoichiometric_moles(number(3, "Base Moles"), number(6, "Equivalent"))
            return {14: value}
        if kind == "REAGENT REQUIREMENT":
            moles, mass = engine.calculate_reagent_requirement(
                number(2, "Base Quantity"), number(4, "Base Molecular Weight"),
                number(5, "Reagent Molecular Weight"), number(6, "Equivalent"),
                number(7, "Strength"),
            )
            return {14: moles, 15: mass}
        if kind == "REAGENT MASS":
            mass = engine.calculate_reagent_mass(
                number(3, "Base Moles"), number(5, "Molecular Weight"),
                number(7, "Strength"),
            )
            return {15: mass}
        if kind == "LIQUID VOLUME":
            volume = engine.calculate_volume(number(8, "Mass"), number(9, "Density"))
            return {16: volume}
        if kind == "PREPARED SOLVENT VOLUME":
            volume = engine.calculate_solvent_volume(
                number(2, "Base Quantity"), number(6, "Equivalent"),
                number(7, "Strength"), number(10, "Pure Density"),
                number(11, "Solution Density"),
            )
            return {16: volume}
        if kind == "MOLARITY VOLUME":
            volume = engine.calculate_molarity_volume(
                number(3, "Base Moles"), number(12, "Molarity")
            )
            return {16: volume}
        volume = engine.calculate_normality_volume(
            number(3, "Base Moles"), number(12, "Normality"),
            number(13, "N-Factor"),
        )
        return {16: volume}

    def calculate_rows(self):
        sheet_data = self.stoich_sheet.data
        selected = self.stoich_sheet.get_selected_rows(get_cells_as_rows=True)
        rows = sorted(selected) if selected else range(len(sheet_data))

        for row_index in rows:
            row = sheet_data[row_index]
            if not any(value is not None and str(value).strip() for value in row[:14]):
                continue
            try:
                outputs = self.calculate_row(row, row_index)
            except (ValueError, TypeError, ZeroDivisionError, OverflowError) as error:
                messagebox.showerror("Stoichiometry Calculation Error", str(error), parent=self)
                return

            for column in self.OUTPUT_COLUMNS:
                self.stoich_sheet.set_cell_data(row_index, column, "", redraw=False)
            for column, value in outputs.items():
                self.stoich_sheet.set_cell_data(row_index, column, f"{value:.6g}", redraw=False)

        self.stoich_sheet.refresh()


if __name__ == "__main__":
    app = StoichiometryWindow()
    app.mainloop()
