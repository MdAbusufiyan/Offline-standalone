import tkinter as tk
from tkinter import ttk
from tksheet import Sheet
from tkinter import messagebox
from math_engine import RMCProject, RMCRow, calculate_rmc

root = tk.Tk()
root.title("RMC Calculator")
root.geometry("1100x700")
root.minsize(900, 600)

main_frame = ttk.Frame(root, padding=20)
main_frame.pack(fill="both", expand=True)

title_label = ttk.Label(
    main_frame,
    text= "RMC Calculator",
    font=("segoe UI",20, "bold")
)

title_label.pack(anchor='w')

subtitle_label = ttk.Label(
    main_frame,
    text = "Scientific process Planning and Raw material costing"
)

subtitle_label.pack(anchor='w',pady=(4, 16))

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
target_qty_var = tk.StringVar()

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

ttk.Label(
    project_details_frame,
    text="Target Batch Quantity (kg)"
).grid(row=2, column=0, sticky="w", padx=(0, 10), pady=8)

ttk.Entry(
    project_details_frame, 
    textvariable=target_qty_var
).grid(row=2, column=1, sticky="ew", pady =8)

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

# empty table rows creation
table_headers = [
    "Row Type",
    "Chemical Name",
    "Cas No.",
    "Material Type",
    "Strength",
    "Molecular Weight",
    "Density",
    "Yield (%)",
    "Equivalent",
    "Qty Required (kg)",
    "Recovery (%)",
    "Qty Consumed (kg)",
    "Unit Cost (Rs/kg)",
    "Total Cost (Rs)",
    "Cost (%)"
]

empty_rows = [
    [""] * len(table_headers)
    for _ in range(8)
]
# editable table

recipe_sheet = Sheet(
    recipe_frame,
    data=empty_rows,
    height=220,
    theme="light blue"
)

recipe_sheet.headers(table_headers)

# row type dropdown

recipe_sheet.dropdown(
    "A",
    values=["", "Material", "Stage"],
    state="readonly",
    validate_input=True
)

# material type dropdown

recipe_sheet.dropdown(
    "D",
    values=[
        "",
        "REAGENT",
        "SOLVENT",
        "MOLARITY SOLUTION",
        "W/W"
    ],
    state="readonly",
    validate_input=True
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

calculated_columns = ["J", "L", "N", "O"]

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

# table column widths

recipe_sheet.column_width(0, 88)  
recipe_sheet.column_width(1, 155) 
recipe_sheet.column_width(2, 85) 
recipe_sheet.column_width(3, 130) 
recipe_sheet.column_width(4, 75) 
recipe_sheet.column_width(5, 115) 
recipe_sheet.column_width(6, 70) 
recipe_sheet.column_width(7, 75) 
recipe_sheet.column_width(8, 80) 
recipe_sheet.column_width(9, 115) 
recipe_sheet.column_width(10, 80) 
recipe_sheet.column_width(11, 115) 
recipe_sheet.column_width(12, 115) 
recipe_sheet.column_width(13, 105) 
recipe_sheet.column_width(14, 65)  

#table row and header height
recipe_sheet.default_header_height(42)

recipe_sheet.default_row_height(28)

# read project and recipe inputs

def test_read_inputs():
    # Read the project details

    project_name = project_name_var.get().strip()
    customer = customer_var.get().strip()
    prepared_by = prepared_by_var.get().strip()
    project_date = project_date_var.get().strip()
    target_qty = target_qty_var.get().strip()

    # Display project details in the terminal

    print("\n ---Project Details ---")
    print(f"Project Name: {project_name}")
    print(f"Customer: {customer}")
    print(f"Perpared By: {prepared_by}")
    print(f"Project Date: {project_date}")
    print(f"Target Batch Quantity (kg): {target_qty}")

    # real all the recipe table cells

    table_data = recipe_sheet.data

    print("\n-- Recipe Table Data ---")

    populated_rows = 0

    for row_number, row_data in enumerate(table_data, start=1):
        # ignore rows where every cell empty

        has_data = any(
            value is not None and str(value).strip()
            for value in row_data
        )

        if has_data:
            populated_rows +=1
            print(f"Row {row_number}: {row_data}")

    if populated_rows == 0:
        print("No recipe rows have been entered")

    #confirm input are read

    messagebox.showinfo(
        "Input Read Test",
        f"Project details and recipe table were read. \n\n"
        f"Non-empty recipe rows: {populated_rows}\n\n"
        f"Check the terminal to see the capture value"
    )

# TEST BUTTON

test_button = ttk.Button(
    recipe_frame,
    text="Test Read Inputs",
    command=test_read_inputs
)

test_button.pack(
    anchor="e",
    pady=(0, 6)
)

recipe_sheet.pack(

    fill="both",
    expand=True
)

root.mainloop()