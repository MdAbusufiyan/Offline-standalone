import csv
import math
import re
from datetime import date, datetime
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font


TABLE_HEADERS = [
    "Type",
    "Cas No.",
    "Chemical Name",
    "Molecular Weight",
    "Density",
    "Strength",
    "Molar Ratio",
    "Yield (%)",
    "Recovery (%)",
    "Qty Required (kg)",
    "Qty Consumed (kg)",
    "Unit Cost (Rs/kg)",
    "Total Cost (Rs)",
    "Cost (%)"
]

_NUMBER = re.compile(r"[+-]?(0|[1-9]\d*)(\.\d+)?([eE][+-]?\d+)?$")


def _put(sheet, row, column, value):
    """Write a cell: skip empties, save numeric text as numbers, never create formulas."""
    if value is None or str(value).strip() == "":
        return
    if isinstance(value, str) and _NUMBER.match(value.strip()):
        number = float(value)
        if math.isfinite(number):
            value = int(number) if re.fullmatch(r"[+-]?\d+", value.strip()) else number
    cell = sheet.cell(row=row, column=column, value=value)
    if isinstance(value, str) and value.startswith("="):
        cell.data_type = "s"


def _text(value):
    """Cell value to UI text: dates as ISO, 2.0 as '2'."""
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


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
    name = re.sub(r'[\\/:*?"<>|\r\n\t]+', "_", (project_name or "").strip()).strip(" .")
    return f"{name or default_name}.xlsx"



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
    input_columns = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 11]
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


        if str(values[0] or "").strip().upper() != "FINAL":
            values[9] = ""


        recipe_rows.append(values)


    workbook.close()


    return project_details, recipe_rows


def export_stoichiometry_template(file_path, project_details, headers):
    """Write a blank stoichiometry workbook with project fields and table headers."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Stoichiometry"


    for row, (label, value) in enumerate(project_details.items(), start=1):
        _put(sheet, row, 1, label)
        _put(sheet, row, 2, value)


    header_row = len(project_details) + 2
    for column, header in enumerate(headers, start=1):
        sheet.cell(row=header_row, column=column, value=header)


    workbook.save(file_path)



def export_stoichiometry_report(file_path, project_details, headers, table_rows):
    """Write stoichiometry project details and table contents to an Excel report."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Stoichiometry Report"


    for row, (label, value) in enumerate(project_details.items(), start=1):
        _put(sheet, row, 1, label)
        _put(sheet, row, 2, value)


    header_row = len(project_details) + 2
    for column, header in enumerate(headers, start=1):
        sheet.cell(row=header_row, column=column, value=header)


    for row_number, values in enumerate(table_rows, start=header_row + 1):
        if not any(value is not None and str(value).strip() for value in values):
            continue
        for column, value in enumerate(values, start=1):
            _put(sheet, row_number, column, value)


    workbook.save(file_path)



def import_stoichiometry_workbook(file_path, headers, output_columns, min_rows=16):
    workbook = load_workbook(file_path, data_only=True)
    sheet = workbook.active
    header_row = None
    accepted_headers = [list(headers)]
    # Accept workbooks exported before the solvent basis choices were made explicit.
    if "Solvent Mass Basis (weighed/active)" in headers:
        legacy = list(headers)
        legacy[legacy.index("Solvent Mass Basis (weighed/active)")] = "Solvent Mass Basis"
        accepted_headers.append(legacy)


    for row_number in range(1, sheet.max_row + 1):
        workbook_headers = [
            sheet.cell(row=row_number, column=column).value
            for column in range(1, len(headers) + 1)
        ]
        if workbook_headers in accepted_headers:
            header_row = row_number
            break


    if header_row is None:
        workbook.close()
        raise ValueError("This workbook does not contain a matching stoichiometry table.")


    project_details = {}
    for row_number in range(1, header_row):
        label = sheet.cell(row=row_number, column=1).value
        value = sheet.cell(row=row_number, column=2).value
        if label:
            project_details[str(label)] = _text(value)


    rows = []
    for values in sheet.iter_rows(
        min_row=header_row + 1, max_col=len(headers), values_only=True
    ):
        row = list(values)
        if not any(value is not None and str(value).strip() for value in row[:len(headers) - len(output_columns)]):
            continue
        for column in output_columns:
            if 0 <= column < len(row):
                row[column] = ""
        rows.append([_text(value) for value in row])


    workbook.close()
    rows.extend([[""] * len(headers) for _ in range(max(0, min_rows - len(rows)))])
    return project_details, rows



FLOW_SHEET = "Flow Calculator"
FLOW_SECTIONS = ["Project Details", "Reactor Settings", "Components", "Solvents",
                 "Measured Stream Volumes (optional)", "Stream Results"]


def export_flow_workbook(file_path, project_details, reactor, component_headers,
                         component_rows, solvent_headers, solvent_rows,
                         stream_headers, stream_rows,
                         result_headers=None, result_rows=None, summary=""):
    """Write everything on ONE sheet in the same order as the UI:
    Project Details, Reactor Settings, Components, Solvents, Measured Stream
    Volumes and (optional) Stream Results. Import ignores Stream Results."""
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = FLOW_SHEET
    bold = Font(bold=True)
    row = 1

    def title(text):
        nonlocal row
        sheet.cell(row=row, column=1, value=text).font = Font(bold=True, size=12)
        row += 1

    def pairs(items):
        nonlocal row
        for label, value in items:
            _put(sheet, row, 1, label)
            _put(sheet, row, 2, value)
            row += 1
        row += 1

    def table(headers, rows):
        nonlocal row
        for column, header in enumerate(headers, start=1):
            sheet.cell(row=row, column=column, value=header).font = bold
        row += 1
        for values in rows:
            if any(v is not None and str(v).strip() for v in values):
                for column, value in enumerate(values, start=1):
                    _put(sheet, row, column, value)
                row += 1
        row += 1

    title(FLOW_SECTIONS[0]); pairs(project_details.items())
    title(FLOW_SECTIONS[1]); pairs(reactor.items())
    title(FLOW_SECTIONS[2]); table(component_headers, component_rows)
    title(FLOW_SECTIONS[3]); table(solvent_headers, solvent_rows)
    title(FLOW_SECTIONS[4]); table(stream_headers, stream_rows)
    if result_headers and result_rows:
        title(FLOW_SECTIONS[5]); table(result_headers, result_rows)
        if summary:
            _put(sheet, row - 1, 1, summary)

    sheet.column_dimensions["A"].width = 30
    for letter in "BCDEFGHIJKLMNOPQR":
        sheet.column_dimensions[letter].width = 17
    workbook.save(file_path)



def import_flow_workbook(file_path, component_headers, component_outputs,
                         solvent_headers, solvent_outputs, stream_headers,
                         min_rows=(10, 4, 4)):
    """Read the single-sheet layout written by export_flow_workbook.
    min_rows: int, or (components, solvents, streams) blank-row padding."""
    if isinstance(min_rows, int):
        min_rows = (min_rows,) * 3
    workbook = load_workbook(file_path, data_only=True)
    try:
        if FLOW_SHEET not in workbook.sheetnames:
            raise ValueError("This workbook does not contain a matching flow calculator workbook.")
        sheet = workbook[FLOW_SHEET]
        cells = list(sheet.iter_rows(min_col=1, max_col=max(len(component_headers), 2), values_only=True))

        starts, at = {}, 0
        for name in FLOW_SECTIONS:
            for index in range(at, len(cells)):
                if cells[index][0] == name:
                    starts[name] = index
                    at = index + 1
                    break
        for name in FLOW_SECTIONS[:5]:
            if name not in starts:
                raise ValueError(f"The '{name}' section is missing from this workbook.")

        def end_of(name):
            later = [starts[n] for n in FLOW_SECTIONS[FLOW_SECTIONS.index(name) + 1:] if n in starts]
            return min(later) if later else len(cells)

        def read_pairs(name):
            result = {}
            for values in cells[starts[name] + 1:end_of(name)]:
                if values[0]:
                    result[str(values[0])] = _text(values[1])
            return result

        def read_table(name, headers, outputs, padding):
            header_index = starts[name] + 1
            actual = list(cells[header_index][:len(headers)]) if header_index < len(cells) else []
            if actual != list(headers):
                raise ValueError(f"The {name.lower()} table headers do not match this version.")
            rows = []
            for values in cells[header_index + 1:end_of(name)]:
                row = list(values[:len(headers)])
                row += [None] * (len(headers) - len(row))
                if not any(v is not None and str(v).strip() for i, v in enumerate(row) if i not in outputs):
                    continue
                for i in outputs:
                    row[i] = ""
                rows.append([_text(v) for v in row])
            rows.extend([[""] * len(headers) for _ in range(max(0, padding - len(rows)))])
            return rows

        project_details = read_pairs(FLOW_SECTIONS[0])
        reactor = read_pairs(FLOW_SECTIONS[1])
        components = read_table(FLOW_SECTIONS[2], component_headers, component_outputs, min_rows[0])
        solvents = read_table(FLOW_SECTIONS[3], solvent_headers, solvent_outputs, min_rows[1])
        streams = read_table(FLOW_SECTIONS[4], stream_headers, set(), min_rows[2])
    finally:
        workbook.close()
    return project_details, reactor, components, solvents, streams
