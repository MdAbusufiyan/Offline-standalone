# I&O XSLX 

import csv
from pathlib import Path
from openpyxl import Workbook, load_workbook

TABLE_HEADERS = [
    "Chemical Name",
    "Cas No.",
    "Type",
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

def export_excel_template(file_path):
    workbook = Workbook()
    # sheet = workbook()
    sheet = workbook.active
    sheet.title = "RMC Recipe"

    project_fields = [
        "Project Name",
        "Customer",
        "Prepared By",
        "Project Date",
        # "Target Batch Quantity (kg)",
    ]

    for row, field in enumerate(project_fields, start=1):
        sheet.cell(row=row, column=1, value=field)

    header_row = len(project_fields) + 2

    for column, header in enumerate(TABLE_HEADERS, start=1):
        sheet.cell(row=header_row, column=column, value=header )

    workbook.save(file_path)

def get_excel_filename(project_name, default_name):
    return f"{project_name.strip() or 'default_name'}.xlsx"


def export_excel_report(file_path, project_details, recipe_rows):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "RMC Report"

    for row,(label, value) in enumerate(project_details.items(), start=1):
        sheet.cell(row=row, column=1, value=label)
        sheet.cell(row=row, column=2, value=value)

    for column, header in enumerate(TABLE_HEADERS, start=1):
        sheet.cell(row=7, column=column, value=header)

    output_row = 8

    for recipe_row in recipe_rows:
        if not any(recipe_rows):
            continue

        for column, value in enumerate(recipe_row, start=1):
            sheet.cell(row=output_row, column=column, value=value)

        output_row += 1
    workbook.save(file_path)

def import_excel_template(file_path):
    workbook = load_workbook(file_path, data_only=True)
    sheet = workbook.active

    # read project
    project_details ={}

    for row in range(1, 6):
        label = sheet.cell(row=row, column=1).value
        value = sheet.cell(row=row, column=2).value

        if label:
            project_details[label] = value

    header_row = None

    for row in range(1, sheet.max_row + 1):
        header = [
            sheet.cell(row=row, column=column).value
            for column in range(1, len(TABLE_HEADERS) +1)
        ]

        if header == TABLE_HEADERS:
            header_row = row
            break

    if header_row is None:
        workbook.close()
        raise ValueError("Invalid RMC Excel template")

    # Read recipe rows

    recipe_rows = []
    input_columns = [0, 1, 2, 3, 4, 5, 6, 7, 9, 11]
    output_columns = [10, 12, 13]

    for row in sheet.iter_rows(
        min_row=header_row + 1,
        max_col=len(TABLE_HEADERS),
        values_only=True
    ):
        values = list(row)

        has_input = any(
            values[column] is not None
            and str(values[column]).strip() !=""
            for column in input_columns
        )

        if not has_input:
            continue

        for column in output_columns:
            values[column] = ""

        if str(values[2] or "").strip().upper() != "FINAL":
            values[8] = ""

        recipe_rows.append(values)

    workbook.close()

    return project_details, recipe_rows