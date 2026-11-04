import math
import re
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from tksheet import Sheet

try:
    from . import flow_engine as engine
    from . import spreadsheet_io
except ImportError:
    import flow_engine as engine
    import spreadsheet_io


def fmt(value):
    return "" if value is None else f"{value:.6g}"


class FlowUI(ttk.Frame):
    # ---- Components table ----
    COMP_HEADERS = [
        "Chemical Name", "Role", "Stream ID", "Dosing Mode", "Equiv",
        "MW (g/mol)", "KSM Mass (g)", "KSM Assay (%)", "Strength (% w/w)",
        "Density (g/mL)", "Molarity (mol/L)", "Normality (eq/L)",
        "N-Factor (eq/mol)", "Volume Basis",
        "Required Moles (mol)", "Active Mass (g)", "Supplied Mass (g)", "Volume (mL)",
    ]
    COMP_WIDTHS = [150, 90, 85, 105, 80, 100, 110, 105, 115, 110, 115, 115, 115, 105, 130, 115, 125, 105]
    COMP_KEYS = {
        "name": 0, "role": 1, "stream_id": 2, "dosing_mode": 3, "equiv": 4,
        "mw_g_mol": 5, "mass_g": 6, "assay_percent": 7, "strength_percent": 8,
        "density_g_ml": 9, "molarity_mol_l": 10, "normality_eq_l": 11,
        "n_factor_eq_mol": 12, "volume_basis": 13,
    }
    ROLES = ["KSM", "Reagent", "Catalyst", "Additive"]
    DOSING_MODES = ["mass", "molarity", "normality"]
    COMP_OUTPUTS = {14, 15, 16, 17}
    MODE_COLS = {"mass": {8}, "molarity": {10}, "normality": {11, 12}}

    # ---- Solvents / stream tables ----
    SOLV_HEADERS = ["Solvent Name", "Stream ID", "Mode", "Volume (mL)",
                    "Factor (mL/g KSM)", "Mass Basis", "Calculated Volume (mL)"]
    SOLV_WIDTHS = [160, 100, 100, 110, 140, 110, 160]
    SOLV_KEYS = {"name": 0, "stream_id": 1, "mode": 2, "volume_ml": 3,
                 "factor_ml_per_g": 4, "mass_basis": 5}
    STREAM_HEADERS = ["Stream ID", "Measured Final Volume (mL)"]
    RESULT_HEADERS = ["Stream", "Volume (mL)", "Flow (mL/min)", "Flow Ratio to KSM",
                      "Prep Volume Needed (mL)", "Prep Sufficient"]

    LOCKED = {"bg": "#EEF2F7", "fg": "#344054"}
    ERROR = {"bg": "#FDE2E2", "fg": "#9B1C1C"}

    def __init__(self, parent):
        super().__init__(parent)
        self.pack(fill="both", expand=True)
        self.project_vars = {}
        self.reactor_vars = {}
        self.status = tk.StringVar(value="Ready.")
        self.error_rows = []
        self.last_warnings = []
        self.grids = []
        self.create_main_layout()

    # ---------------- layout ----------------

    def create_main_layout(self):
        main = ttk.Frame(self, padding=20)
        main.pack(fill="both", expand=True)
        ttk.Label(main, text="Flow Chemistry Calculator",
                  font=("Segoe UI", 20, "bold")).pack(anchor="w")
        ttk.Separator(main).pack(fill="x")

        top = ttk.Frame(main)
        top.pack(fill="x", pady=(18, 12))
        self.create_form(top, "Project Details", self.project_vars,
                         ["Project Name", "Customer", "Prepared By", "Project Date"], 2
                         ).pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.create_form(top, "Reactor Settings", self.reactor_vars,
                         ["Reactor Volume (mL)", "Residence Time (min)",
                          "Preparation Factor", "Discard Count (reactor volumes)"], 2
                         ).pack(side="left", fill="x", expand=True)

        actions = ttk.Frame(main)
        actions.pack(side="bottom", fill="x", pady=(8, 0))
        ttk.Label(actions, textvariable=self.status, anchor="w").pack(side="left")
        ttk.Button(actions, text="Calculate Flow", command=self.calculate).pack(side="right")

        frame = ttk.LabelFrame(main, text="Components", padding=10)
        frame.pack(fill="both", expand=True)
        bar = ttk.Frame(frame)
        bar.pack(fill="x")
        for text, cmd in [("Show Warnings", self.show_warnings),
                          ("Export Excel", self.export_workbook), ("Import Excel", self.import_workbook),
                          ("New Project", self.start_new_project),
                          ("Delete Selected Row", self.delete_rows), ("Add Row +", self.add_row)]:
            ttk.Button(bar, text=text, command=cmd).pack(side="right", padx=2, pady=2)
        ttk.Label(frame, text="Enter one KSM row. Each non-KSM row needs a Stream ID. Percentages are w/w. "
                              "Grey cells are not used for the selected role / dosing mode.").pack(anchor="w", pady=(4, 8))

        self.comp = self.make_sheet(frame, self.COMP_HEADERS, self.COMP_WIDTHS, 10, 230)
        self.comp.dropdown("B", values=self.ROLES, set_value="", state="readonly", validate_input=True)
        self.comp.dropdown("D", values=self.DOSING_MODES, set_value="", state="readonly")
        self.comp.dropdown("N", values=["density", "none"], set_value="", state="readonly")
        self.register_grid(self.comp, self.comp_editable, self.COMP_OUTPUTS,
                           triggers=(1, 3), clear_range=range(3, 14),
                           numeric=range(4, 13), percent=(7, 8))
        self.comp.pack(fill="both", expand=True)

        tabs = ttk.Notebook(main)
        tabs.pack(fill="both", expand=True, pady=(12, 0))
        self.solv = self.add_tab(tabs, "Solvents", self.SOLV_HEADERS, self.SOLV_WIDTHS, 4)
        self.solv.dropdown("C", values=["volume", "factor"], set_value="", state="readonly")
        self.solv.dropdown("F", values=["gross", "active"], set_value="", state="readonly")
        self.register_grid(self.solv, self.solv_editable, {6}, triggers=(2,),
                           clear_range=range(3, 6), numeric=(3, 4))
        self.streams = self.add_tab(tabs, "Measured Stream Volumes (optional)",
                                    self.STREAM_HEADERS, [140, 200], 4)
        self.register_grid(self.streams, lambda row: {0, 1}, set(), numeric=(1,))
        self.results = self.add_tab(tabs, "Stream Results", self.RESULT_HEADERS,
                                    [110, 120, 130, 150, 190, 130], 4, editable=False)

    def create_form(self, parent, title, store, labels, columns):
        frame = ttk.LabelFrame(parent, text=title, padding=12)
        for i, name in enumerate(labels):
            var = tk.StringVar()
            store[name] = var
            row, col = divmod(i, columns)
            ttk.Label(frame, text=f"{name}:").grid(row=row, column=col * 2, sticky="w", padx=(0, 10), pady=6)
            ttk.Entry(frame, textvariable=var, width=18).grid(
                row=row, column=col * 2 + 1, sticky="ew", pady=6, padx=(0, 22))
            frame.columnconfigure(col * 2 + 1, weight=1)
        return frame

    def add_tab(self, tabs, title, headers, widths, rows, editable=True):
        holder = ttk.Frame(tabs, padding=6)
        tabs.add(holder, text=title)
        sheet = self.make_sheet(holder, headers, widths, rows, 120, editable)
        sheet.pack(fill="both", expand=True)
        return sheet

    def make_sheet(self, parent, headers, widths, rows, height, editable=True):
        sheet = Sheet(parent, data=[[""] * len(headers) for _ in range(rows)],
                      height=height, theme="light blue")
        sheet.headers(headers)
        bindings = ["single_select", "drag_select", "select_all", "column_width_resize",
                    "double_click_column_resize", "arrowkeys", "copy"]
        if editable:
            bindings += ["right_click_popup_menu", "rc_insert_row", "rc_delete_row",
                         "cut", "paste", "delete", "undo", "edit_cell"]
        sheet.enable_bindings(*bindings)
        for column, width in enumerate(widths):
            sheet.column_width(column, width)
        sheet.default_header_height(54)
        sheet.default_row_height(28)
        return sheet

    # ---------------- validation / editable cells ----------------

    @staticmethod
    def has_value(value):
        return value is not None and str(value).strip() != ""

    def register_grid(self, sheet, editable, outputs, triggers=(), clear_range=(),
                      numeric=(), percent=()):
        grid = {"sheet": sheet, "editable": editable, "outputs": outputs, "clear": clear_range}
        self.grids.append(grid)

        def check(event):
            column = event.loc[1]
            if column not in numeric:
                return event.value
            text = "" if event.value is None else str(event.value).strip()
            if not text:
                return ""
            header = sheet.headers()[column]
            try:
                number = float(text)
            except ValueError:
                self.status.set(f"'{header}' must be a number. Entry rejected.")
                return None
            if not math.isfinite(number) or number <= 0 or (column in percent and number > 100):
                self.status.set(f"'{header}' must be greater than zero"
                                f"{' and at most 100' if column in percent else ''}. Entry rejected.")
                return None
            self.status.set("Ready.")
            return number

        def edited(event):
            row, column = event.loc
            if column in triggers:
                self.clear_unused(grid, row)
                self.lock_row(grid, row)
                sheet.refresh()

        sheet.edit_validation(check)
        sheet.extra_bindings("end_edit_cell", edited)
        self.lock_all(grid)

    def comp_editable(self, row):
        role = str(row[1] or "").strip()
        mode = str(row[3] or "mass").strip().lower()
        editable = {0, 1, 2}
        if role == "KSM":
            editable |= {5, 6, 7, 9, 13}
        elif role in self.ROLES:
            editable |= {3, 4, 5, 9, 13} | self.MODE_COLS.get(mode, set())
        return editable

    def solv_editable(self, row):
        mode = str(row[2] or "volume").strip().lower()
        return {0, 1, 2} | ({3} if mode == "volume" else {4, 5})

    def clear_unused(self, grid, row):
        sheet = grid["sheet"]
        editable = grid["editable"](sheet.data[row])
        for column in grid["clear"]:
            if column not in editable and self.has_value(sheet.data[row][column]):
                sheet.set_cell_data(row, column, "", redraw=False)

    def lock_row(self, grid, row):
        sheet = grid["sheet"]
        editable = grid["editable"](sheet.data[row])
        for column in range(len(sheet.headers())):
            cell = sheet.span(row, column)
            locked = column in grid["outputs"] or column not in editable
            cell.readonly(locked)
            if locked:
                cell.highlight(bg=self.LOCKED["bg"], fg=self.LOCKED["fg"])
            else:
                cell.dehighlight()

    def lock_all(self, grid):
        for row in range(len(grid["sheet"].data)):
            self.lock_row(grid, row)

    # ---------------- table actions ----------------

    def add_row(self):
        self.comp.insert_row()
        self.lock_row(self.grids[0], self.comp.get_total_rows() - 1)
        self.comp.refresh()

    def delete_rows(self):
        rows = self.comp.get_selected_rows(get_cells_as_rows=True)
        if not rows:
            messagebox.showinfo("Delete Rows", "Select one or more rows first.", parent=self)
            return
        self.comp.del_rows(sorted(rows), data_indexes=False)
        self.comp.refresh()

    def start_new_project(self):
        if not messagebox.askyesno("New Project", "Clear all inputs and results?", parent=self):
            return
        for var in [*self.project_vars.values(), *self.reactor_vars.values()]:
            var.set("")
        for grid in self.grids:
            sheet = grid["sheet"]
            sheet.set_sheet_data([[""] * len(sheet.headers()) for _ in range(4)],
                                 reset_col_positions=False, reset_row_positions=False)
            self.lock_all(grid)
            sheet.refresh()
        self.results.set_sheet_data([])
        self.error_rows, self.last_warnings = [], []
        self.status.set("Ready.")

    # ---------------- calculation ----------------

    def used_rows(self, sheet, width):
        return [i for i, row in enumerate(sheet.data) if any(self.has_value(v) for v in row[:width])]

    def row_dict(self, row, keys):
        return {key: row[col] for key, col in keys.items() if self.has_value(row[col])}

    def build_input(self, comp_rows, solv_rows):
        r = self.reactor_vars
        components = []
        for i in comp_rows:
            item = self.row_dict(self.comp.data[i], self.COMP_KEYS)
            item["id"] = f"r{i}"
            if item.get("role") != "KSM":
                item.setdefault("dosing_mode", "mass")
            components.append(item)
        solvents = []
        for i in solv_rows:
            item = self.row_dict(self.solv.data[i], self.SOLV_KEYS)
            item.setdefault("mode", "volume")
            solvents.append(item)
        streams = [{"id": row[0], "final_volume_ml": row[1]}
                   for row in self.streams.data if any(self.has_value(v) for v in row)]
        reactor = {key: r[label].get().strip() for key, label in [
            ("volume_ml", "Reactor Volume (mL)"), ("residence_time_min", "Residence Time (min)"),
            ("preparation_factor", "Preparation Factor"),
            ("discard_count", "Discard Count (reactor volumes)")] if r[label].get().strip()}
        return {"reactor": reactor, "components": components, "solvents": solvents, "streams": streams}

    def clear_errors(self):
        for row in self.error_rows:
            if row < len(self.comp.data):
                self.lock_row(self.grids[0], row)
        self.error_rows = []

    def show_error(self, message, comp_rows):
        match = re.match(r"Component (\d+)", message)
        names = [str(self.comp.data[i][0]).strip() for i in comp_rows]
        bad = None
        if match and int(match.group(1)) <= len(comp_rows):
            bad = comp_rows[int(match.group(1)) - 1]
        else:
            bad = next((i for i, n in zip(comp_rows, names) if n and message.startswith(n)), None)
        if bad is not None:
            self.comp.span(bad, None).highlight(bg=self.ERROR["bg"], fg=self.ERROR["fg"])
            self.error_rows.append(bad)
            self.comp.refresh()
        self.status.set(message)
        messagebox.showerror("Flow Calculation Error", message, parent=self)

    def calculate(self):
        self.clear_errors()
        comp_rows = self.used_rows(self.comp, 14)
        solv_rows = self.used_rows(self.solv, 6)
        if not comp_rows:
            messagebox.showinfo("Flow Calculator", "Enter at least one component before calculating.", parent=self)
            return
        for i in comp_rows:
            for column in self.COMP_OUTPUTS:
                self.comp.set_cell_data(i, column, "", redraw=False)
        try:
            result = engine.calculate_flow_reaction(self.build_input(comp_rows, solv_rows))
        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as error:
            self.show_error(str(error), comp_rows)
            return

        by_id = {c["id"]: c for c in result["components"]}
        for i in comp_rows:
            c = by_id[f"r{i}"]
            values = (c.get("moles"), c.get("active_mass_g"),
                      c.get("supplied_mass_g", c.get("mass_g")), c.get("solution_volume_ml"))
            for column, value in zip(sorted(self.COMP_OUTPUTS), values):
                self.comp.set_cell_data(i, column, fmt(value), redraw=False)
        for i, solvent in zip(solv_rows, result["solvents"]):
            self.solv.set_cell_data(i, 6, fmt(solvent["calculated_volume_ml"]), redraw=False)
        self.results.set_sheet_data([
            [sid, fmt(s["total_volume_ml"]), fmt(s["flow_ml_min"]), fmt(s["reference_flow_ratio_to_ksm"]),
             fmt(s["preparation_volume_ml"]), "Yes" if s["preparation_sufficient"] else "No"]
            for sid, s in result["streams"].items()], reset_col_positions=False)
        for sheet in (self.comp, self.solv, self.results):
            sheet.refresh()

        s = result["summary"]
        self.last_warnings = result["warnings"]
        note = "" if s["preparation_sufficient"] else f" | Scale batch x{s['required_scale_factor']:.4g}"
        self.status.set(f"Total flow {s['total_flow_ml_min']:.6g} mL/min | "
                        f"Prep volume {s['total_preparation_volume_ml']:.6g} mL{note}")
        stream_lines = [
            f"{sid}: {stream['total_volume_ml']:.6g} mL, "
            f"{stream['flow_ml_min']:.6g} mL/min "
            f"(ratio {stream['reference_flow_ratio_to_ksm']:.6g}:1), "
            f"prep {'sufficient' if stream['preparation_sufficient'] else 'insufficient'}"
            for sid, stream in result["streams"].items()
        ]
        message = (
            f"Total flow: {s['total_flow_ml_min']:.6g} mL/min\n"
            f"Preparation volume: {s['total_preparation_volume_ml']:.6g} mL\n"
            f"Preparation status: {'sufficient' if s['preparation_sufficient'] else 'insufficient'}\n\n"
            "Streams:\n" + "\n".join(stream_lines)
        )
        if not s["preparation_sufficient"]:
            message += (
                f"\n\nScale the batch by {s['required_scale_factor']:.6g}x "
                "to meet the preparation requirement."
            )
        messagebox.showinfo("Flow Calculation Complete", message, parent=self)

    def show_warnings(self):
        messagebox.showinfo("Calculation Notes",
                            "\n\n".join(self.last_warnings) or "Run a calculation first.", parent=self)

    # ---------------- workbook workflow ----------------

    def workbook_path(self, title, save=False):
        if save:
            return filedialog.asksaveasfilename(
                title=title, defaultextension=".xlsx", initialfile="Flow_Calculation.xlsx",
                filetypes=[("Excel Workbook", "*.xlsx")])
        return filedialog.askopenfilename(title=title, filetypes=[("Excel Workbook", "*.xlsx")])

    def export_workbook(self):
        path = self.workbook_path("Export Flow Workbook", save=True)
        if not path:
            return
        project = {name: var.get().strip() for name, var in self.project_vars.items()}
        reactor = {name: var.get().strip() for name, var in self.reactor_vars.items()}
        try:
            spreadsheet_io.export_flow_workbook(
                path, project, reactor, self.COMP_HEADERS, self.comp.data,
                self.SOLV_HEADERS, self.solv.data, self.STREAM_HEADERS, self.streams.data)
        except (OSError, ValueError, TypeError) as error:
            messagebox.showerror("Excel Export Error", str(error), parent=self)
            return
        self.status.set(f"Saved: {path}")

    def import_workbook(self):
        path = self.workbook_path("Import Flow Workbook")
        if not path:
            return
        try:
            project, reactor, components, solvents, streams = spreadsheet_io.import_flow_workbook(
                path, self.COMP_HEADERS, self.COMP_OUTPUTS,
                self.SOLV_HEADERS, {6}, self.STREAM_HEADERS)
        except (OSError, ValueError, KeyError) as error:
            messagebox.showerror("Excel Import Error", str(error), parent=self)
            return
        for name, var in self.project_vars.items():
            var.set(project.get(name, ""))
        for name, var in self.reactor_vars.items():
            var.set(reactor.get(name, ""))
        for sheet, rows, grid in ((self.comp, components, self.grids[0]),
                                  (self.solv, solvents, self.grids[1]),
                                  (self.streams, streams, self.grids[2])):
            sheet.set_sheet_data(rows, reset_col_positions=False, reset_row_positions=False)
            self.lock_all(grid)
            sheet.refresh()
        self.results.set_sheet_data([])
        self.error_rows, self.last_warnings = [], []
        self.status.set(f"Imported: {path}")


def create_flow_ui(parent):
    return FlowUI(parent)


if __name__ == "__main__":
    app = tk.Tk()
    app.title("Flow Chemistry Calculator")
    app.geometry("1250x860")
    app.minsize(1000, 700)
    create_flow_ui(app)
    app.mainloop()
