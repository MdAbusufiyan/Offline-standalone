import math
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tksheet import Sheet

try:
    from . import stoichiometry_engine as engine
    from . import spreadsheet_io
except ImportError:
    import stoichiometry_engine as engine
    import spreadsheet_io


class StoichiometryUI(ttk.Frame):

    HEADERS = [
        "Chemical Name", "CAS No.", "Role", "Dosing Mode",
        "Equiv / Solvent Factor (mL/g)", "MW (g/mol)", "KSM Mass (g)",
        "KSM Assay (%)", "Strength (% w/w)", "Density (g/mL)",
        "Molarity (mol/L)", "Normality (eq/L)", "N-Factor (eq/mol)",
        "Solvent Mass Basis (weighed/active)", "Required Moles (mol)", "Active Mass (g)",
        "Supplied Mass (g)", "Volume (mL)",
    ]
    ROLES = ["KSM", "Reagent", "Solvent", "Catalyst", "Additive"]
    DOSING_MODES = ["mass", "molarity", "normality"]
    OUTPUT_COLUMNS = (14, 15, 16, 17)
    NUMERIC_COLUMNS = range(4, 13)
    PERCENT_COLUMNS = (7, 8)          # must be in (0, 100]
    COLUMN_MAP = {
        "name": 0, "role": 2, "dosing_mode": 3, "equiv": 4,
        "mw": 5, "qty_g": 6, "assay_percent": 7,
        "strength_percent": 8, "density_g_ml": 9, "molarity": 10,
        "normality": 11, "n_factor": 12, "solvent_mass_basis": 13,
    }
    # Editable input columns for each role / dosing mode
    ALWAYS = {0, 1, 2}
    KSM_COLS = {5, 6, 7, 9}
    SOLVENT_COLS = {4, 13}
    MODE_COLS = {"mass": {5, 8, 9}, "molarity": {10}, "normality": {11, 12}}

    LOCKED = {"bg": "#EEF2F7", "fg": "#344054"}
    ERROR = {"bg": "#FDE2E2", "fg": "#9B1C1C"}
    START_ROWS = 16

    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.project_vars = {}
        self.status = tk.StringVar(value="Ready.")
        self.error_rows = []
        self.create_main_layout()

    # ---------------- layout ----------------

    def create_main_layout(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill="both", expand=True)

        ttk.Label(main, text="Stoichiometry Calculator",
                  font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Separator(main).pack(fill="x")

        self.create_project_details(main)

        frame = ttk.LabelFrame(main, text="Stoichiometry Table", padding=10)
        frame.pack(fill="both", expand=True, pady=(18, 0))

        bar = ttk.Frame(frame)
        bar.pack(fill="x")
        for text, cmd in [
            ("Export Excel Report", self.export_report),
            ("Export Excel Template", self.export_template),
            ("Import Excel", self.import_workbook),
            ("New Project", self.start_new_project),
            ("Delete Selected Row", self.delete_rows),
            ("Add Row +", self.add_row),
        ]:
            ttk.Button(bar, text=text, command=cmd).pack(side="right", padx=2, pady=2)

        ttk.Label(
            frame,
            text="Enter one KSM row. Percentages are w/w. Solvent factor is mL/g of KSM. "
                 "Grey cells are not used for the selected role / dosing mode.",
        ).pack(anchor="w", pady=(4, 8))

        self.sheet = Sheet(frame, data=self.blank_rows(), height=300, theme="light blue")
        self.sheet.headers(self.HEADERS)
        self.sheet.dropdown("C", values=self.ROLES, set_value="",
                            state="readonly", validate_input=True)
        self.sheet.dropdown("D", values=self.DOSING_MODES, set_value="", state="readonly")
        self.sheet.dropdown("N", values=["weighed", "active"], set_value="",
                            state="readonly")
        self.sheet.extra_bindings("end_edit_cell", self.on_cell_edited)
        self.sheet.enable_bindings(
            "single_select", "drag_select", "select_all", "column_width_resize",
            "double_click_column_resize", "arrowkeys", "right_click_popup_menu",
            "rc_insert_row", "rc_delete_row", "copy", "cut", "paste", "delete",
            "undo", "edit_cell",
        )
        self.sheet.edit_validation(self.validate_input)

        widths = [150, 100, 95, 105, 175, 100, 110, 105, 115,
                  110, 115, 115, 115, 125, 130, 120, 125, 105]
        for column, width in enumerate(widths):
            self.sheet.column_width(column, width)
        self.sheet.default_header_height(54)
        self.sheet.default_row_height(28)
        self.refresh_all_rows()
        self.sheet.pack(fill="both", expand=True)

        ttk.Button(
            main, text="Calculate Stoichiometry", command=self.calculate_rows
        ).pack(anchor="e", pady=(8, 0))
        ttk.Label(main, textvariable=self.status, anchor="w").pack(fill="x", pady=(8, 0))

    def create_project_details(self, parent):
        frame = ttk.LabelFrame(parent, text="Project Details", padding=12)
        frame.pack(fill="x", pady=(18, 12))
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(3, weight=1)
        for name, row, col in [("Project Name", 0, 0), ("Customer", 0, 2),
                               ("Prepared By", 1, 0), ("Project Date", 1, 2)]:
            var = tk.StringVar()
            self.project_vars[name] = var
            ttk.Label(frame, text=f"{name}:").grid(row=row, column=col, sticky="w",
                                                   padx=(0, 10), pady=6)
            ttk.Entry(frame, textvariable=var).grid(
                row=row, column=col + 1, sticky="ew", pady=6,
                padx=(0, 22) if col == 0 else 0)

    # ---------------- helpers ----------------

    def blank_rows(self, count=START_ROWS):
        return [[""] * len(self.HEADERS) for _ in range(count)]

    @staticmethod
    def has_value(value):
        return value is not None and str(value).strip() != ""

    def set_status(self, message):
        self.status.set(message)

    def editable_columns(self, row):
        role = str(row[2] or "").strip()
        mode = str(row[3] or "mass").strip().lower()
        editable = set(self.ALWAYS)
        if role == "KSM":
            editable |= self.KSM_COLS
        elif role == "Solvent":
            editable |= self.SOLVENT_COLS
        elif role in self.ROLES:
            editable |= {3, 4} | self.MODE_COLS.get(mode, set())
        return editable

    # ---------------- validation ----------------

    def validate_input(self, event):
        """Accept only finite positive numbers (and 0-100 for percent columns)."""
        column = event.loc[1]
        if column not in self.NUMERIC_COLUMNS:
            return event.value
        text = "" if event.value is None else str(event.value).strip()
        if not text:
            return ""
        header = self.HEADERS[column]
        try:
            number = float(text)
        except ValueError:
            self.set_status(f"'{header}' must be a number. Entry rejected.")
            return None
        if not math.isfinite(number) or number <= 0:
            self.set_status(f"'{header}' must be greater than zero. Entry rejected.")
            return None
        if column in self.PERCENT_COLUMNS and number > 100:
            self.set_status(f"'{header}' must be between 0 and 100. Entry rejected.")
            return None
        self.set_status("Ready.")
        return number

    # ---------------- editable / grey cells ----------------

    def on_cell_edited(self, event):
        row_index, column = event.loc
        if column not in (2, 3):
            return
        row = self.sheet.data[row_index]
        # if column == 2 and row[2] == "Solvent" and not self.has_value(row[13]):
        #     self.sheet.set_cell_data(row_index, 13, "weighed", redraw=False)
        # if column == 2 and row[2] and row[2] != "KSM" and row[2] != "Solvent" \
        #         and not self.has_value(row[3]):
        #     self.sheet.set_cell_data(row_index, 3, "mass", redraw=False)
        self.clear_unused_inputs(row_index)
        self.update_row_editability(row_index)
        self.sheet.refresh()

    def clear_unused_inputs(self, row_index):
        """Remove stale values from cells that just became read-only."""
        editable = self.editable_columns(self.sheet.data[row_index])
        for column in range(3, 14):
            if column not in editable and self.has_value(self.sheet.data[row_index][column]):
                self.sheet.set_cell_data(row_index, column, "", redraw=False)

    def update_row_editability(self, row_index):
        editable = self.editable_columns(self.sheet.data[row_index])
        for column in range(2, len(self.HEADERS)):
            cell = self.sheet.span(row_index, column)
            locked = column in self.OUTPUT_COLUMNS or column not in editable
            cell.readonly(locked)
            if locked:
                cell.highlight(bg=self.LOCKED["bg"], fg=self.LOCKED["fg"])
            else:
                cell.dehighlight()

    def refresh_all_rows(self):
        for row_index in range(len(self.sheet.data)):
            self.update_row_editability(row_index)

    # ---------------- table actions ----------------

    def add_row(self):
        self.sheet.insert_row()
        self.update_row_editability(self.sheet.get_total_rows() - 1)
        self.sheet.refresh()

    def delete_rows(self):
        rows = self.sheet.get_selected_rows(get_cells_as_rows=True)
        if not rows:
            messagebox.showinfo("Delete Rows", "Select one or more rows first.", parent=self)
            return
        self.sheet.del_rows(sorted(rows), data_indexes=False)
        self.sheet.refresh()

    def load_rows(self, rows):
        self.sheet.set_sheet_data(rows, reset_col_positions=False, reset_row_positions=False)
        self.error_rows = []
        self.refresh_all_rows()
        self.sheet.refresh()

    # ---------------- calculation ----------------

    def clear_error_highlight(self):
        for row_index in self.error_rows:
            if row_index < len(self.sheet.data):
                self.update_row_editability(row_index)
        self.error_rows = []

    def show_error(self, message, row_index=None):
        if row_index is not None:
            self.sheet.span(row_index, None).highlight(bg=self.ERROR["bg"], fg=self.ERROR["fg"])
            self.error_rows.append(row_index)
        self.sheet.refresh()
        self.set_status(message)
        messagebox.showerror("Stoichiometry Calculation Error", message, parent=self)

    def calculate_rows(self):
        data = self.sheet.data
        self.clear_error_highlight()
        rows = [i for i, r in enumerate(data) if any(self.has_value(v) for v in r[:14])]
        if not rows:
            messagebox.showinfo("Stoichiometry Calculator",
                                "Enter at least one row before calculating.", parent=self)
            return

        for i in rows:
            for column in self.OUTPUT_COLUMNS:
                self.sheet.set_cell_data(i, column, "", redraw=False)

        inputs = []
        for i in rows:
            item = {key: data[i][col] for key, col in self.COLUMN_MAP.items()}
            if str(item["role"] or "").strip() != "Solvent":
                item["dosing_mode"] = item["dosing_mode"] or "mass"
            inputs.append(item)

        try:
            result = engine.calculate_reaction(inputs)
        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as error:
            # The engine numbers rows 1..n among filled rows; map back to sheet rows.
            message = str(error)
            match = re.search(r"[Rr]ow (\d+)", message)
            bad_row = None
            if match and 1 <= int(match.group(1)) <= len(rows):
                bad_row = rows[int(match.group(1)) - 1]
                message = re.sub(r"[Rr]ow \d+", f"Row {bad_row + 1}", message, count=1)
            self.show_error(message, bad_row)
            return

        for i, row in zip(rows, result["rows"]):
            values = (row.get("moles"), row.get("active_mass_g"),
                      row.get("qty_g"), row.get("qty_ml"))
            for column, value in zip(self.OUTPUT_COLUMNS, values):
                self.sheet.set_cell_data(i, column, "" if value is None else f"{value:.6g}",
                                         redraw=False)
        self.sheet.refresh()
        s = result["summary"]
        self.set_status(f"Calculated {s['component_count']} rows | KSM {s['ksm_name']}: "
                        f"{s['ksm_moles']:.6g} mol from {s['ksm_active_mass_g']:.6g} g active.")
        messagebox.showinfo(
            "Stoichiometry Calculation Complete",
            f"KSM: {s['ksm_name']}\n"
            f"Active KSM mass: {s['ksm_active_mass_g']:.6g} g\n"
            f"KSM amount: {s['ksm_moles']:.6g} mol\n"
            f"Calculated components: {s['component_count']}\n\n"
            "See the table for each component's calculated amounts.",
            parent=self,
        )

    # ---------------- project / Excel workflow ----------------

    def get_project_details(self):
        return {n: v.get().strip() for n, v in self.project_vars.items()}

    def validate_project_details_for_export(self):
        missing = [n for n, v in self.get_project_details().items() if not v]
        if missing:
            messagebox.showerror("Project Details Required",
                                 "Complete these Project Details before exporting:\n\n"
                                 + "\n".join(missing), parent=self)
        return not missing

    def has_project_data(self):
        return any(self.get_project_details().values()) or any(
            self.has_value(v) for row in self.sheet.data for v in row)

    def workbook_path(self, title, default_name):
        name = spreadsheet_io.get_excel_filename(
            self.project_vars["Project Name"].get().strip(), default_name)
        return filedialog.asksaveasfilename(
            title=title, defaultextension=".xlsx", initialfile=name,
            filetypes=[("Excel Workbook", "*.xlsx")])

    def export(self, title, default_name, writer):
        if not self.validate_project_details_for_export():
            return False
        path = self.workbook_path(title, default_name)
        if not path:
            return False
        try:
            writer(path)
            self.set_status(f"Saved: {path}")
            return True
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror("Excel Export Error", str(error), parent=self)
            return False

    def export_template(self):
        return self.export(
            "Export Stoichiometry Template", "Stoichiometry_Template",
            lambda p: spreadsheet_io.export_stoichiometry_template(
                p, self.get_project_details(), self.HEADERS))

    def export_report(self):
        return self.export(
            "Export Stoichiometry Report", "Stoichiometry_Report",
            lambda p: spreadsheet_io.export_stoichiometry_report(
                p, self.get_project_details(), self.HEADERS, self.sheet.data))

    def import_workbook(self):
        path = filedialog.askopenfilename(title="Import Stoichiometry Workbook",
                                          filetypes=[("Excel Workbook", "*.xlsx")])
        if not path:
            return
        try:
            project, rows = spreadsheet_io.import_stoichiometry_workbook(
                path, self.HEADERS, set(self.OUTPUT_COLUMNS))
        except (OSError, ValueError, KeyError) as error:
            messagebox.showerror("Excel Import Error", str(error), parent=self)
            return
        self.load_rows(rows)
        for name, var in self.project_vars.items():
            var.set(project.get(name, ""))
        self.set_status(f"Imported: {path}")

    def start_new_project(self):
        if self.has_project_data():
            choice = messagebox.askyesnocancel(
                "New Project", "Export the current project before starting a new one?",
                parent=self)
            if choice is None or (choice and not self.export_report()):
                return
        for var in self.project_vars.values():
            var.set("")
        self.load_rows(self.blank_rows())
        self.set_status("Ready.")


def create_stoichiometry_ui(parent):
    return StoichiometryUI(parent)


if __name__ == "__main__":
    app = tk.Tk()
    app.title("Stoichiometry Calculator")
    app.geometry("1250x720")
    app.minsize(1000, 600)
    create_stoichiometry_ui(app)
    app.mainloop()
