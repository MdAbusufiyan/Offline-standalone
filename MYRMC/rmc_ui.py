import tkinter as tk
from tkinter import ttk
from tksheet import Sheet
from tkinter import messagebox
from tkinter import filedialog
import math
try:
    from .rmc_math_engine import RMCProject, RMCRow, calculate_rmc
    from .spreadsheet_io import (TABLE_HEADERS, export_excel_template, import_excel_template, export_excel_report, get_excel_filename)
except ImportError:
    from rmc_math_engine import RMCProject, RMCRow, calculate_rmc
    from spreadsheet_io import (TABLE_HEADERS, export_excel_template, import_excel_template, export_excel_report, get_excel_filename)

def create_rmc_ui(parent):
    root = parent

    main_frame = ttk.Frame(root, padding=20)
    main_frame.pack(fill="both", expand=True)

    title_label = ttk.Label(
        main_frame,
        text= "RMC Calculator",
        font=("segoe UI",20, "bold")
    )

    title_label.pack(anchor='w')

    # subtitle_label = ttk.Label(
    #     main_frame,
    #     text = "Scientific Process Planning and Raw Material Costing"
    # )

    # subtitle_label.pack(anchor='w',pady=(4, 16))

    separator = ttk.Separator(
        main_frame,
        orient="horizontal"
    )

    separator.pack(fill='x')

    project_details_frame = ttk.LabelFrame(
        main_frame,
        text="Project Details",
        padding=15
    )

    project_details_frame.pack(
        fill="x",
        pady=(18, 12)
    )

    #project input variable

    project_name_var = tk.StringVar()
    customer_var = tk.StringVar()
    prepared_by_var = tk.StringVar()
    project_date_var = tk.StringVar()
    # target_qty_var = tk.StringVar()

    # Layout

    project_details_frame.columnconfigure(1, weight=1)
    project_details_frame.columnconfigure(3, weight=1)

    # row 1: project name and customer

    ttk.Label(
        project_details_frame,
        text="Project Name:"
    ).grid(row=0, column=0, sticky='w', padx=(0, 10), pady=8)

    ttk.Entry(
        project_details_frame,
        textvariable=project_name_var
    ).grid(row=0, column=1, sticky="ew", padx=(0, 25), pady=8)

    ttk.Label(
        project_details_frame,
        text="Customer:"
    ).grid(row=0, column=2, sticky="w", padx=(0, 10), pady=8 )

    ttk.Entry(
        project_details_frame,
        textvariable= customer_var
    ).grid(row=0, column=3, sticky="ew", pady=8)

    # row 2 : date and by whom

    ttk.Label(
        project_details_frame,
        text="Prepared By:"
    ).grid(row=1, column=0, sticky="w", padx=(0, 10), pady=8)

    ttk.Entry(
        project_details_frame, 
        textvariable=prepared_by_var
    ).grid(row=1, column=1, sticky="ew", padx=(0, 25), pady =8)

    ttk.Label(
        project_details_frame,
        text="Project Date:"
    ).grid(row=1, column=2, sticky="w", padx=(0, 10), pady=8)

    ttk.Entry(
        project_details_frame, 
        textvariable=project_date_var
    ).grid(row=1, column=3, sticky="ew", pady =8)

    # ttk.Label(
    #     project_details_frame,
    #     text="Target Batch Quantity (kg)"
    # ).grid(row=2, column=0, sticky="w", padx=(0, 10), pady=8)

    # ttk.Entry(
    #     project_details_frame, 
    #     textvariable=target_qty_var
    # ).grid(row=2, column=1, sticky="ew", pady =8)

    # process recipe table

    recipe_frame = ttk.LabelFrame(
        main_frame,
        text="Process Recipe",
        padding=10
    )

    recipe_frame.pack(
        fill="both",
        expand=True,
        pady=(8, 0)
    )

    ttk.Label(
        recipe_frame,
        text="Grey cells are not used for the selected role / dosing mode.",
    ).pack(anchor="w", pady=(0, 8))

    # empty table rows creation
    table_headers = TABLE_HEADERS

    def create_empty_rows():  
        return[
            [""] * len(table_headers)
            for _ in range(16)
        ]
    empty_rows = create_empty_rows()

    # editable table

    recipe_sheet = Sheet(
        recipe_frame,
        data=empty_rows,
        height=220,
        theme="light blue"
    )

    recipe_sheet.headers(table_headers)

    # row type dropdown
    # Discard please ignore
    # recipe_sheet.dropdown(
    #     "A",
    #     values=["", "Material", "Stage"],
    #     state="readonly",
    #     validate_input=True
    # )

    def update_unit_cost_readonly(event=None, row_index=None, material_type=None):

        if event is not None:
            row_index, column_index= event.loc

            if column_index !=2:
                return

            material_type = event.value

        material_type = str(material_type or "").strip().upper()
    
        is_stage = material_type in {"STAGE" , "FINAL"}
        is_final = material_type == "FINAL"

        qty_required_cell = recipe_sheet.span(row_index, 8)
        qty_required_cell.readonly(not is_final)

        if is_final:
            qty_required_cell.dehighlight()
        else:
            qty_required_cell.highlight(bg="#E3ECFA" if is_stage else "#EEF2F7", fg="#344054")

        # qty_required_cell = recipe_sheet.span(row_index, 8)
        # qty_required_cell.readonly(not is_final)

        # recipe_sheet.span(row_index, 11).readonly(is_stage)
        unit_cost_cell = recipe_sheet.span(row_index, 11)
        unit_cost_cell.readonly(is_stage)

        editable_coloums = {
            "REAGENT": {3, 4, 7},
            "SOLVENT": {3, 5, 7},
            "MOLARITY SOLUTION": {3, 5, 7},
            "W/W": {3},
            "STAGE": {4, 6},
            "FINAL": {4, 6},
        }.get(material_type, {3, 4, 5, 6, 7})

        for column in (3, 4, 5, 6, 7):
            cell =  recipe_sheet.span(row_index, column)
            disabled = column not in editable_coloums
            cell.readonly(disabled)

            if disabled:
                cell.highlight(bg="#E3ECFA"if is_stage else "#EEF2F7", fg="#0A1D3D")
            else:
                cell.dehighlight()

        if is_stage:
            unit_cost_cell.highlight(bg="#E3ECFA", fg="#0A1D3D")

            recipe_sheet.highlight_rows(
                rows=row_index,
                bg="#E3ECFA",
                fg="#0A1D3D"
            )
        else:
            unit_cost_cell.dehighlight()
            recipe_sheet.dehighlight_rows(rows=[row_index])
        if is_final:
            qty_required_cell.highlight(bg="#FFFFFF", fg="#0A1D3D")
        if is_stage:
            recipe_sheet.span(row_index, 6).highlight(bg="#FFFFFF", fg="#0A1D3D")
    # material type dropdown

    recipe_sheet.dropdown(
        "C",
        values=[
            "REAGENT",
            "SOLVENT",
            "MOLARITY SOLUTION",
            "W/W",
            "STAGE",
            "FINAL"
        ],
        set_value="",
        state="readonly",
        validate_input=True,
        # selection_function=update_unit_cost_readonly
    )

    recipe_sheet.extra_bindings(
        "end_edit_cell",
        update_unit_cost_readonly
    )

    recipe_sheet.enable_bindings(
        "single_select",
        "drag_select",
        "select_all",
        "column_width_resize",
        "double_click_column_resize",
        "arrowkeys",
        "right_click_popup_menu",
        "rc_insert_row",
        "rc_delete_row",
        "copy",
        "cut",
        "paste",
        "delete",
        "undo",
        "edit_cell" 
    )

    #calculated coloumns

    calculated_columns = ["K", "M", "N"]

    for column_letter in calculated_columns:
        #read only

        recipe_sheet.named_span(
            recipe_sheet.span(
                column_letter,
                name=f"{column_letter.lower()}_readonly",
                type_="readonly"
            )
        )

        # give the column a subtle background colour

        recipe_sheet.named_span(
            recipe_sheet.span(
                column_letter,
                name=f"{column_letter.lower()}_calculated_colour",
                type_="highlight",
                bg="#EEF2F7",
                fg="#344054"
            )
        )

    for row_index in range(len(empty_rows)):
        qty_required_cell = recipe_sheet.span(row_index,8)
        qty_required_cell.readonly(True)
        qty_required_cell.highlight(bg="#EEF2F7", fg="#344054")

    # table column widths
    recipe_sheet.column_width(0, 155) 
    recipe_sheet.column_width(1, 85) 
    recipe_sheet.column_width(2, 130) 
    recipe_sheet.column_width(3, 75) 
    recipe_sheet.column_width(4, 115) 
    recipe_sheet.column_width(5, 70) 
    recipe_sheet.column_width(6, 75) 
    recipe_sheet.column_width(7, 80) 
    recipe_sheet.column_width(8, 115) 
    recipe_sheet.column_width(9, 80) 
    recipe_sheet.column_width(10, 115) 
    recipe_sheet.column_width(11, 115) 
    recipe_sheet.column_width(12, 105) 
    recipe_sheet.column_width(13, 65)  

    #table row and header height
    recipe_sheet.default_header_height(42)

    recipe_sheet.default_row_height(28)

    # read project and recipe inputs

    def read_optional_float(value, field_name, row_number=None):

        # Treat an empty cell as a missing value

        text_value = "" if value is None else str(value).strip()
    
        if text_value =="":
           return None

        # text to a no converter
        try:
            number = float(text_value)

        except ValueError:
            if row_number is None:
                raise ValueError(f"{field_name} must be a number.")
            raise ValueError(
                f"Row {row_number}: {field_name} must be a number" )

        #reject invalid no values

        if not math.isfinite(number):
            if row_number is None:
                raise ValueError(
                    f"{field_name} must be a finite number."
                )
            raise ValueError(
                f"Row {row_number}: {field_name} must be a finie number"
            )
        return number  

    def validate_numeric_input(event):
        if event.loc[1] not in {3, 4, 5, 6, 7, 8, 9, 11}:
            return event.value

        value = "" if event.value is None else str(event.value).strip()

        if not value:
            return ""
        try:
            return read_optional_float(value, "Value")
        except ValueError:
            return None
  
    recipe_sheet.edit_validation(validate_numeric_input)

    # bulid the RMC project

    def bulid_project_from_inputs():

        #step 1: Read the project details
        # updated qty req - discarded code please ignore :)
        # target_qty = read_optional_float(
        #     target_qty_var.get(),
        #     "Target Batch Quantity"
        # )

        # if target_qty is None or target_qty <=0:
        #     raise ValueError(
        #         "Target Batch Quantity must be > zero."
        #     )

        project = RMCProject(
            project_name=project_name_var.get().strip(),
            customer=customer_var.get().strip(),
            prepared_by=prepared_by_var.get().strip(),
            date=project_date_var.get().strip(),
            # target_qty_kg=target_qty,
            rows=[]
        )

        # step 2: read the recipe table

        table_data = recipe_sheet.data

        # user input not results.

        input_columns = [
            0, 1, 2, 3, 4, 5, 6, 7 , 9, 11
        ]

        source_row_indexes =[]

        allowed_material_types = {
            "REAGENT",
            "SOLVENT",
            "MOLARITY SOLUTION",
            "W/W"
        }
        for sheet_row_index, cells in enumerate(table_data):
            #empty row skip

            has_input = any(
                cells[column] is not None
                and str(cells[column]).strip() !=""
                for column in input_columns
            )

            if not has_input:
                continue

            row_number = sheet_row_index + 1

            # reading row type and chemical name

            # Discard please ignore
            # row_type = str(cells[0] or "").strip().upper()

            # if row_type not in {"MATERIAL", "STAGE"}:
            #     raise ValueError(
            #         f"Row{row_number}:"
            #         "Please select Material or Stage."
            #     )
            chemical_name = str(cells[0] or "").strip()
            if not chemical_name:
                raise ValueError(
                    f"Row {row_number}: Chemcial Name is required."

                )
            # is_stage = row_type == "STAGE"

            # Read material type

            material_type = str(cells[2] or "").strip().upper()

            is_final = material_type == "FINAL"   
            is_stage = material_type in {"STAGE" , "FINAL"}

            final_qty = read_optional_float(
                cells[8], "Qty Required (kg)", row_number
            ) if is_final else None

            if is_final and final_qty is None:
                raise ValueError("Please enter Final Qty Required(kg)")
    
            if is_stage:
                material_type = None

            # convert the numerical input field

            strength = read_optional_float(
                cells[3], "Strength", row_number
            ) 
            molecular_weight = read_optional_float(
                cells[4], "Molecular Weight", row_number
            ) 
            density = read_optional_float(
                cells[5], "Density", row_number
            ) 
            yield_percentage = read_optional_float(
                cells[6], "Yield(%)", row_number
            ) 
            equivalent = read_optional_float(
                cells[7], "Equivalent", row_number
            ) 
            recovery = read_optional_float(
                cells[9], "Recovery (%)", row_number
            ) 
            unit_cost = read_optional_float(
                cells[11], "Unit Cost (Rs/Kg)", row_number
            )

            # Input check for each row type

            if is_stage:
                if (
                    molecular_weight is None
                    or molecular_weight <=0
                ):
                    raise ValueError(
                        f"Row {row_number}: Stage Molecular Weight"
                        "must be greater than zero."
                    )
                if (
                    yield_percentage is None
                    or yield_percentage <=0
                    or yield_percentage >100
                ):
                    raise ValueError(
                        f"Row {row_number}: Stage Yield must be"
                        "greater then zero and no more then 100%"
                    )

                # if material type is absent

                material_type = None
            else:
                if material_type not in allowed_material_types:
                    raise ValueError(
                        f"Row { row_number}: Please select a valid"
                        "Material Type."
                    )

                if material_type != "W/W" and equivalent is None:
                    raise ValueError(
                        f"Row {row_number}: Equivalent is required."
                    )

                #blank strength box dealut 100%

                if material_type != "MOLARITY SOLUTION":
                    if strength is None or strength == 0:
                        strength = 100.0

                    elif strength < 0:
                        raise ValueError(
                            f"Row {row_number}: Strength cannot be negative."
                        )

                # Regaent mwt must

                if material_type == "REAGENT":

                    if(
                        molecular_weight is None
                        or molecular_weight <=0
                    ):
                        raise ValueError(
                            f"Row{row_number}: Reagent Molecular"
                            "Weight must be greater then 0"
                        )

                # desnity default =1 for blank.

                if material_type == "SOLVENT":
                    if density is None or density == 0:
                        density = 1.0

                #Molarity solution str and density is must

                if material_type == "MOLARITY SOLUTION":

                    if strength is None or strength <=0:
                        raise ValueError(
                            f"Row{row_number}: Molarity Solution"
                            "Strength msut be >= 0"
                        )
                    if density is None or density <=0:
                        raise ValueError(
                            f"Row{row_number}: Molarity Solution"
                            "Density msut be >= 0"
                        )

            # linking

            recipe_row = RMCRow(
                chemical_name=chemical_name,
                is_stage=is_stage,
                qty_required_kg=final_qty,
                cas_no=str(cells[1] or "").strip(),
                material_type=material_type,
                strength=strength,
                molecular_weight=molecular_weight,
                density=density,
                yield_percentage=yield_percentage,
                equivalent=equivalent,
                recovery_percentage=(
                    0.0 if recovery is None else recovery
                ),
                unit_cost_per_kg=unit_cost

            )

            project.rows.append(recipe_row)
            source_row_indexes.append(sheet_row_index)
        
        # rechecking overall process

        if not project.rows:
            raise ValueError(
            "Please enter at least 1 recipe row"
            )

        stage_indexes = [
            index
            for index, row in enumerate(project.rows)
            if row.is_stage
        ]

        if not stage_indexes:
            raise ValueError(
                "Atleast one process stage is required."
            )

        # last row must be final process stage

        if not project.rows[-1].is_stage:
            raise ValueError(
                    "The final non-empty recipe row must be a Stage"
            )

        # KSM is must

        first_stage_index = stage_indexes[0]

        starting_material = [
            row
            for row in project.rows[:first_stage_index]
            if not row.is_stage
        ]

        if  not starting_material:
            raise ValueError(
                "Add a starting material before the first process stage."
            )
        starting_material = starting_material[0]

        if(
            starting_material.molecular_weight is None
            or starting_material.molecular_weight <=0
        ):
            raise ValueError(
                "The starting material before the first stage "
                "must have a Molecular Weight > 0."
            )

        return project, source_row_indexes
    # connecting the rmc_math_engine

    def display_number(value, decimal_places=4):

        if value is None:
            return ""

        return f"{value:.{decimal_places}f}"

    def calculate_and_display_rmc():
        # clean wipe

        output_coloumns = [8, 10, 12 , 13]

        current_data = recipe_sheet.data

        for sheet_row_index, cells in enumerate(current_data):
            is_final = str(cells[2] or "").strip().upper() == "FINAL"

            for column_index in output_coloumns:
                
                if column_index == 8  and is_final:
                    continue
                recipe_sheet.set_cell_data(
                    sheet_row_index,
                    column_index,
                    "",
                    redraw=False
                )

        # Build and run

        try:
            project, source_row_indexes = bulid_project_from_inputs()
            calculate_rmc(project)

        except (ValueError, TypeError, ZeroDivisionError, OverflowError) as error:
            messagebox.showerror(
                "RMC Calculation Error",
                str(error)
            )

            return

        # punch in result in table

        for sheet_row_index, row in zip(
            source_row_indexes,
            project.rows
        ):
            recipe_sheet.set_cell_data(
                sheet_row_index,
                8,
                display_number(row.qty_required_kg),
                redraw=False
            )
            recipe_sheet.set_cell_data(
                sheet_row_index,
                10,
                display_number(row.qty_consumed_kg),
                redraw=False
            )
            recipe_sheet.set_cell_data(
                sheet_row_index,
                12,
                display_number(row.total_cost_rs),
                redraw=False
            )
            recipe_sheet.set_cell_data(
                sheet_row_index,
                13,
                display_number(row.cost_percentage_rs),
                redraw=False
            )
            if row.is_stage:
                recipe_sheet.set_cell_data(
                    sheet_row_index,
                    11,
                    display_number(row.unit_cost_per_kg),
                    redraw=False
                )
            recipe_sheet.refresh()
        # display the final result

        final_cost = project.final_total_cost_rs
        final_unit_cost = project.final_unit_cost_per_kg

        if final_cost is None or final_unit_cost is None :

            messagebox.showwarning(
                "RMC Result",
                "The Calcultion finsished, but final cost result"
                "were not available"
            )

            return

        messagebox.showinfo(
            "RMC Calcualtion Complete",
            f"Final batch cost: Rs {final_cost:,.2f}\n"
            f"Final unit cost: Rs {final_unit_cost:,.4f}/kg"
        )

    def save_excel_template():
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile=get_excel_filename(project_name_var.get(), "RMC_Template"),
            filetypes=[("Excel Workbook", "*.xlsx")]
        )

        if file_path:
            export_excel_template(file_path)

    caluclate_button = ttk.Button(
        recipe_frame,
        text = "Calculate RMC",
        command= calculate_and_display_rmc
    )

    def load_excel_template():
        file_path = filedialog.askopenfilename(
            title="Import RMC Excel Template",
            filetypes=[(" Excel Workbook", "*.xlsx")]
        )

        if not file_path:
            return

        try:
            project_details, recipe_rows = import_excel_template(file_path)

            project_name_var.set(
                str(project_details.get("Project Name") or "")
            )

            customer_var.set(
                str(project_details.get("Customer") or "")
            )
        
            prepared_by_var.set(
                str(project_details.get("Prepared By") or "")
            )
            project_date_var.set(
                str(project_details.get("Project Date") or "")
            )

            # target_qty = project_details.get("Target Batch Quantity (kg)")
            # target_qty_var.set(
            #     "" if target_qty_var is None else str(target_qty)
            # )

            table_data = list(recipe_rows)

            while len(table_data) < 16:
                table_data.append([""] * len(TABLE_HEADERS))

            recipe_sheet.set_sheet_data(
                table_data,
                reset_col_positions=False,
                reset_row_positions=False
            )

            for row_index, cells in enumerate(table_data):
            
                update_unit_cost_readonly(
                    row_index=row_index,
                    material_type=cells[2]
                )

        except Exception as error:
            messagebox.showerror(
                "Excel Import Error",
                str(error)
            )
            

    def save_excel_report():
        file_path  = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            initialfile=get_excel_filename(project_name_var.get(), "RMC_Report"),
            filetypes=[("Excel Workbook", "*.xlsx")]
        )

        if not file_path:
            return False
    
        project_details = {
            "Project Name": project_name_var.get(),
            "Customer": customer_var.get(),
            "Prepared By": prepared_by_var.get(),
            "Project Date": project_date_var.get(),
            # "Target Batch Quantity (kg)" : target_qty_var.get()
        }

        export_excel_report(
            file_path,
            project_details,
            recipe_sheet.data
        )

        return True

    def reset_project():
        for var in (project_name_var, customer_var, prepared_by_var, project_date_var):
            var.set("")

        recipe_sheet.set_sheet_data(
            [[""] * len(TABLE_HEADERS) for _ in range(16)],
            reset_col_positions=False,
            reset_row_positions=False,
        )

        for i in range(16):
            update_unit_cost_readonly(row_index=i, material_type="")

    def start_new_project():

        has_data = any(
            cell is not None and str(cell).strip()
            for row in recipe_sheet.data
            for cell in row
        )

        if not has_data:
            reset_project()
            return
    
        export_choice = messagebox.askyesno(
            "New Project",
            "Do you want to export the current project s"
            "before starting a new project"
        )

        if export_choice:
            if not save_excel_report():
                return

        reset_project()

    # button section
    def create_button(parent, text, command):
        button = ttk.Button(
            parent,
            text=text,
            command=command
        )
        button.pack(side="right", padx=2, pady=2)
        return button

    def delete_selected_rows():
        selected_rows = recipe_sheet.get_selected_rows(get_cells_as_rows=True)
        if not selected_rows:
            messagebox.showinfo(
                "Delete Rows",
                "Please select one or more rows or cells.",
                parent=root,
            )
            return

        recipe_sheet.del_rows(sorted(selected_rows), data_indexes=False)
        recipe_sheet.refresh()

    button_frame = ttk.Frame(recipe_frame)
    button_frame.pack(side="top" , anchor="nw", fill="x")

    caluclate_button = create_button(main_frame, "Calculate RMC", calculate_and_display_rmc)
    new_project_button = create_button(button_frame, "New Project", start_new_project)
    report_button = create_button(button_frame, "Export Excel Report", save_excel_report)
    template_button = create_button(button_frame, "Export Excel Template", save_excel_template)
    import_button = create_button(button_frame, "Import Excel Template", load_excel_template)
    add_row_button = create_button(button_frame, "Add Row +", lambda:recipe_sheet.insert_row())
    delete_selected_button = create_button(button_frame, "Delete Selected Row", delete_selected_rows)

    recipe_sheet.pack( 
        fill="both",
        expand=True
    )

    return main_frame


if __name__ == "__main__":
    app = tk.Tk()
    app.title("RMC Calculator")
    app.geometry("1100x700")
    app.minsize(900, 600)
    create_rmc_ui(app)
    app.mainloop()
