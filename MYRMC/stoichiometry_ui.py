"""Stoichiometry table UI. Calculations are provided by stoichiometry_engine."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import math

from tksheet import Sheet

try:
    from . import stoichiometry_engine as engine
    from . import spreadsheet_io
except ImportError:
    import stoichiometry_engine as engine
    import spreadsheet_io


class StoichiometryUI(ttk.Frame):

    HEADERS = [
        "Chemical Name",
        "CAS No.",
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
        "MOLES": {9, 5},
        "ASSAY CORRECTED MASS": {9, 8},
        "STOICHIOMETRIC MOLES": {4, 7},
        "REAGENT REQUIREMENT": {3, 5, 6, 7, 8},
        "REAGENT MASS": {4, 6, 8},
        "LIQUID VOLUME": {9, 10},
        "PREPARED SOLVENT VOLUME": {3, 7, 8, 11, 12},
        "MOLARITY VOLUME": {4, 13},
        "NORMALITY VOLUME": {4, 13, 14},
    }

    OUTPUT_COLUMNS = {15, 16, 17}

    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.project_vars = {}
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
        # ttk.Label(
        #     main_frame,
        #     text="Scientific Process Planning and Raw Material Costing",
        # ).pack(anchor="w", pady=(4, 16))
        ttk.Separator(main_frame, orient="horizontal").pack(fill="x")

        self.create_project_details(main_frame)

        recipe_frame = ttk.LabelFrame(main_frame, text="Stoichiometry Table", padding=10)
        recipe_frame.pack(fill="both", expand=True, pady=(18, 0))

        button_frame = ttk.Frame(recipe_frame)
        button_frame.pack(side="top", anchor="nw", fill="x")

        self.create_button(main_frame,"Calculate Stoichiometry", self.calculate_rows)
        self.create_button(button_frame, "Export Excel Report", self.export_report)
        self.create_button(button_frame, "Export Excel Template", self.export_template)
        self.create_button(button_frame, "Import Excel", self.import_workbook)
        self.create_button(button_frame, "New Project", self.start_new_project)
        self.create_button(button_frame, "Delete Selected Row", self.delete_rows)
        self.create_button(button_frame, "Add Row +", self.add_row)
        
        empty_rows = [[""] * len(self.HEADERS) for _ in range(16)]
        self.stoich_sheet = Sheet(
            recipe_frame, data=empty_rows, height=300, theme="light blue"
        )
        self.stoich_sheet.headers(self.HEADERS)
        self.stoich_sheet.dropdown(
            "C",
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
        self.stoich_sheet.edit_validation(self.validate_numeric_input)

        widths = [
            150, 115, 180, 110, 120, 125, 135, 90, 100, 95,
            115, 135, 145, 135, 95, 130, 125, 105,
        ]
        for column, width in enumerate(widths):
            self.stoich_sheet.column_width(column, width)
        self.stoich_sheet.default_header_height(42)
        self.stoich_sheet.default_row_height(28)

        for row_index in range(len(empty_rows)):
            self.update_row_editability(row_index=row_index, calculation_type="")

        self.stoich_sheet.pack(fill="both", expand=True)
        
    def create_project_details(self, parent):
        frame = ttk.LabelFrame(parent, text="Project Details", padding=12)
        frame.pack(fill="x", pady=(18, 12))
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(3, weight=1)

        fields = [
            ("Project Name", 0, 0),
            ("Customer", 0, 2),
            ("Prepared By", 1, 0),
            ("Project Date", 1, 2),
        ]
        for name, row, column in fields:
            variable = tk.StringVar()
            self.project_vars[name] = variable
            ttk.Label(frame, text=f"{name}:").grid(
                row=row, column=column, sticky="w", padx=(0, 10), pady=6
            )
            ttk.Entry(frame, textvariable=variable).grid(
                row=row,
                column=column + 1,
                sticky="ew",
                padx=(0, 22) if column == 0 else (0, 0),
                pady=6,
            )

    # -------------------------------------------------
    # SPREADSHEET WORKFLOW
    # -------------------------------------------------

    def get_project_details(self):
        return {name: variable.get().strip() for name, variable in self.project_vars.items()}

    def validate_project_details_for_export(self):
        details = self.get_project_details()
        missing = [name for name, value in details.items() if not value]
        if missing:
            messagebox.showerror(
                "Project Details Required",
                "Complete these Project Details before exporting:\n\n"
                + "\n".join(missing),
                parent=self,
            )
            return False
        return True

    def has_project_data(self):
        return any(value for value in self.get_project_details().values()) or any(
            value is not None and str(value).strip()
            for row in self.stoich_sheet.data
            for value in row
        )

    def workbook_path(self, title, default_name):
        project_name = self.project_vars["Project Name"].get().strip()
        initial_name = spreadsheet_io.get_excel_filename(project_name, default_name)
        return filedialog.asksaveasfilename(
            title=title,
            defaultextension=".xlsx",
            initialfile=initial_name,
            filetypes=[("Excel Workbook", "*.xlsx")],
        )

    def export_template(self):
        if not self.validate_project_details_for_export():
            return False
        path = self.workbook_path("Export Stoichiometry Template", "Stoichiometry_Template")
        if not path:
            return False
        try:
            spreadsheet_io.export_stoichiometry_template(
                path, self.get_project_details(), self.HEADERS
            )
            return True
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror("Excel Export Error", str(error), parent=self)
            return False

    def export_report(self):
        if not self.validate_project_details_for_export():
            return False
        path = self.workbook_path("Export Stoichiometry Report", "Stoichiometry_Report")
        if not path:
            return False
        try:
            spreadsheet_io.export_stoichiometry_report(
                path,
                self.get_project_details(),
                self.HEADERS,
                self.stoich_sheet.data,
            )
            return True
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror("Excel Export Error", str(error), parent=self)
            return False

    def import_workbook(self):
        path = filedialog.askopenfilename(
            title="Import Stoichiometry Workbook",
            filetypes=[("Excel Workbook", "*.xlsx")],
        )
        if not path:
            return

        try:
            project_values, rows = spreadsheet_io.import_stoichiometry_workbook(
                path, self.HEADERS, self.OUTPUT_COLUMNS
            )
            self.stoich_sheet.set_sheet_data(
                rows, reset_col_positions=False, reset_row_positions=False
            )
            for name, variable in self.project_vars.items():
                variable.set(project_values.get(name, ""))
            for row_index, row in enumerate(rows):
                self.update_row_editability(
                    row_index=row_index, calculation_type=row[2]
                )
            self.stoich_sheet.refresh()
        except (OSError, ValueError, KeyError) as error:
            messagebox.showerror("Excel Import Error", str(error), parent=self)

    def reset_project(self):
        for variable in self.project_vars.values():
            variable.set("")
        self.stoich_sheet.set_sheet_data(
            [[""] * len(self.HEADERS) for _ in range(16)],
            reset_col_positions=False,
            reset_row_positions=False,
        )
        for row_index in range(16):
            self.update_row_editability(row_index=row_index, calculation_type="")
        self.stoich_sheet.refresh()

    def start_new_project(self):
        if not self.has_project_data():
            self.reset_project()
            return
        choice = messagebox.askyesnocancel(
            "New Project",
            "Export the current project before starting a new project?",
            parent=self,
        )
        if choice is None:
            return
        if choice and not self.export_report():
            return
        self.reset_project()

    # -------------------------------------------------
    # EDITABLE / READ-ONLY CELLS
    # -------------------------------------------------

    def update_row_editability(self, event=None, row_index=None, calculation_type=None):
        if event is not None:
            row_index, column_index = event.loc
            if column_index != 2:
                return
            calculation_type = event.value

        if row_index is None:
            return

        kind = str(calculation_type or "").strip().upper()
        editable = self.EDITABLE_COLUMNS.get(kind, set())

        for column in range(3, len(self.HEADERS)):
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

    def create_button(self, parent, text, command, side="right", anchor=None):
        ttk.Button(parent, text=text, command=command).pack(
            side=side, anchor=anchor, padx=2, pady=2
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
    def validate_numeric_input(event):
        """Reject non-numeric edits in the stoichiometry input columns."""
        if event.loc[1] not in range(3, 15):
            return event.value

        value = "" if event.value is None else str(event.value).strip()
        if not value:
            return ""
        try:
            number = float(value)
        except ValueError:
            return None
        return number if math.isfinite(number) else None

    @staticmethod
    def read_number(row, column, label, row_number):
        value = "" if row[column] is None else str(row[column]).strip()
        if not value:
            raise ValueError(f"Row {row_number}: {label} is required.")
        try:
            number = float(value)
        except ValueError as error:
            raise ValueError(f"Row {row_number}: {label} must be a number.") from error
        if not math.isfinite(number):
            raise ValueError(f"Row {row_number}: {label} must be a finite number.")
        return number

    def calculate_row(self, row, row_index):
        kind = str(row[2] or "").strip().upper()
        if kind not in self.EDITABLE_COLUMNS:
            raise ValueError(f"Row {row_index + 1}: select a calculation type.")
        number = lambda col, label: self.read_number(row, col, label, row_index + 1)

        if kind == "MOLES":
            value = engine.calculate_moles(number(9, "Mass"), number(5, "Molecular Weight"))
            return {15: value}
        if kind == "ASSAY CORRECTED MASS":
            value = engine.calculate_assay_corrected_mass(number(9, "Mass"), number(8, "Assay"))
            return {16: value}
        if kind == "STOICHIOMETRIC MOLES":
            value = engine.calculate_stoichiometric_moles(number(4, "Base Moles"), number(7, "Equivalent"))
            return {15: value}
        if kind == "REAGENT REQUIREMENT":
            moles, mass = engine.calculate_reagent_requirement(
                number(3, "Base Quantity"), number(5, "Base Molecular Weight"),
                number(6, "Reagent Molecular Weight"), number(7, "Equivalent"),
                number(8, "Strength"),
            )
            return {15: moles, 16: mass}
        if kind == "REAGENT MASS":
            mass = engine.calculate_reagent_mass(
                number(4, "Base Moles"), number(6, "Molecular Weight"),
                number(8, "Strength"),
            )
            return {16: mass}
        if kind == "LIQUID VOLUME":
            volume = engine.calculate_volume(number(9, "Mass"), number(10, "Density"))
            return {17: volume}
        if kind == "PREPARED SOLVENT VOLUME":
            volume = engine.calculate_solvent_volume(
                number(3, "Base Quantity"), number(7, "Equivalent"),
                number(8, "Strength"), number(11, "Pure Density"),
                number(12, "Solution Density"),
            )
            return {17: volume}
        if kind == "MOLARITY VOLUME":
            volume = engine.calculate_molarity_volume(
                number(4, "Base Moles"), number(13, "Molarity")
            )
            return {17: volume}
        volume = engine.calculate_normality_volume(
            number(4, "Base Moles"), number(13, "Normality"),
            number(14, "N-Factor"),
        )
        return {17: volume}

    def calculate_rows(self):
        sheet_data = self.stoich_sheet.data
        populated_rows = [
            row_index
            for row_index, row in enumerate(sheet_data)
            if any(value is not None and str(value).strip() for value in row[:15])
        ]
        if not populated_rows:
            messagebox.showinfo(
                "Stoichiometry Calculator",
                "Enter at least one calculation row before calculating.",
                parent=self,
            )
            return

        # Clear previous results for the rows being recalculated so an error
        # cannot leave old values looking like a successful calculation.
        for row_index in populated_rows:
            row = sheet_data[row_index]
            for column in self.OUTPUT_COLUMNS:
                self.stoich_sheet.set_cell_data(row_index, column, "", redraw=False)

            try:
                outputs = self.calculate_row(row, row_index)
            except (ValueError, TypeError, ZeroDivisionError, OverflowError) as error:
                self.stoich_sheet.refresh()
                messagebox.showerror(
                    "Stoichiometry Calculation Error",
                    str(error),
                    parent=self,
                )
                return

            for column, value in outputs.items():
                self.stoich_sheet.set_cell_data(row_index, column, f"{value:.6g}", redraw=False)

        self.stoich_sheet.refresh()


def create_stoichiometry_ui(parent):
    """Build and return the stoichiometry interface inside ``parent``."""
    return StoichiometryUI(parent)


if __name__ == "__main__":
    app = tk.Tk()
    app.title("Stoichiometry Calculator")
    app.geometry("1250x720")
    app.minsize(1000, 600)
    create_stoichiometry_ui(app)
    app.mainloop()
