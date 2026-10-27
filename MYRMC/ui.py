import tkinter as tk
from tkinter import ttk
from tksheet import Sheet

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
).grid(row=1, column=1, sticky="ew", pady =8)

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
    "Material Weight",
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

recipe_sheet.pack(
    fill="both",
    expand=True
)

root.mainloop()