"""RMC calculator built around the calculation logic in the supplied VBA.

Run with: python -m streamlit run RMC.py

The calculation engine is kept in this file. pandas/Streamlit handle the editable UI
and openpyxl styles the Excel export. Test cases live separately in test_rmc.py.
"""
from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from datetime import date
from io import BytesIO
from typing import Any
import hashlib
import json
import math

import pandas as pd

try:
    import streamlit as st
except ImportError:  # Allows calculation tests to run before Streamlit is installed.
    st = None


# ============================================================
# 1. CONSTANTS AND DATA MODELS
# ============================================================
MATERIAL_TYPES = ["Reagent", "Solvent", "Molarity Solution", "W/W"]


@dataclass
class RMCRow:
    chemical_name: str
    is_stage: bool = False
    cas_no: str = ""
    material_type: str | None = None
    strength: float | None = None
    molecular_weight: float | None = None
    density: float | None = None
    yield_percentage: float | None = None
    equivalent: float | None = None
    qty_required_kg: float | None = None
    recovery_percentage: float = 0.0
    qty_consumed_kg: float | None = None
    unit_cost_per_kg: float | None = None
    total_cost: float | None = None
    cost_percentage: float | None = None
    source: str = ""
    remarks: str = ""


@dataclass
class RMCProject:
    project_name: str
    customer: str = ""
    prepared_by: str = ""
    date: str = ""
    target_qty_kg: float = 0.0
    rows: list[RMCRow] = field(default_factory=list)


class RMCValidationError(ValueError):
    """Raised when project inputs cannot be used for a meaningful calculation."""


# UI input columns. Calculated quantities/costs appear in the results table.
INPUT_COLUMNS = [
    "Chemical Name", "Stage row", "CAS No", "Type",
    "Strength (M)/Active (%)", "Mol. Wt.", "Density", "Yield %",
    "Mole Eq.", "Recovery %", "Unit Cost (Rs./kg)", "Source", "Remarks",
]
NUMERIC_INPUT_COLUMNS = [
    "Strength (M)/Active (%)", "Mol. Wt.", "Density", "Yield %",
    "Mole Eq.", "Recovery %", "Unit Cost (Rs./kg)",
]
OUTPUT_COLUMNS = [
    "Row Type", "Chemical Name", "CAS No", "Type",
    "Strength (M)/Active (%)", "Mol. Wt.", "Density", "Yield %",
    "Mole Eq.", "Qty Required (kg)", "Recovery %", "Qty Consumed (kg)",
    "Unit Cost (Rs./kg)", "Total Cost (Rs.)", "% of Material Cost",
    "Source", "Remarks",
]


# ============================================================
# 2. SMALL UTILITIES
# ============================================================
def _is_blank(value: Any) -> bool:
    if value is None:
        return True
    try:
        if pd.isna(value):
            return True
    except (TypeError, ValueError):
        pass
    return isinstance(value, str) and not value.strip()


def _to_float(value: Any) -> float | None:
    if _is_blank(value):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Expected a number, received {value!r}.")
    if not math.isfinite(number):
        raise ValueError(f"Number must be finite, received {value!r}.")
    return number


def _number_or_zero(value: float | None) -> float:
    return 0.0 if value is None else float(value)


def _row_has_data(record: dict[str, Any]) -> bool:
    """Skip a completely blank dynamic-editor row, but retain partially entered rows."""
    for column, value in record.items():
        if column == "Stage row":
            if bool(value):
                return True
        elif not _is_blank(value):
            return True
    return False


def _first_error_location(row_number: int, message: str) -> str:
    return f"Row {row_number}: {message}"


# ============================================================
# 3. VALIDATION AND VBA DEFAULTS
# ============================================================
def validate_project(project: RMCProject) -> tuple[RMCProject, list[str], list[str]]:
    """Return a normalized copy, errors, and defaulting notes.

    VBA-compatible defaults: non-molarity blank/zero strength -> 100;
    blank solvent density -> 1. Stage rows require MW and yield, and the final
    stage uses the project target quantity. Extra safety checks are documented
    in the README (Eq, recovery, cost, and stage ordering).
    """
    work = deepcopy(project)
    errors: list[str] = []
    notes: list[str] = []

    if not work.project_name.strip():
        errors.append("Project name is required.")
    if work.target_qty_kg <= 0:
        errors.append("Final target quantity must be greater than zero.")

    if not work.rows:
        errors.append("Add at least one material or stage row.")
        return work, errors, notes

    for row in work.rows:
        row.chemical_name = (row.chemical_name or "").strip()
        row.cas_no = (row.cas_no or "").strip()
        row.source = row.source or ""
        row.remarks = row.remarks or ""
        if row.material_type is not None:
            row.material_type = row.material_type.strip()
        if row.recovery_percentage is None:
            row.recovery_percentage = 0.0

    stages = [i for i, row in enumerate(work.rows) if row.is_stage]
    if not stages:
        errors.append("No stage found. Mark at least one stage.")
        return work, errors, notes

    if work.rows[-1].is_stage is False:
        errors.append("The last non-blank row must be the final stage.")
    if stages[0] == 0:
        errors.append("The first row must be the starting KSM, not a stage.")
    if len(work.rows) < 2:
        errors.append("Add a starting KSM and at least one stage.")

    first_material_index = next((i for i, row in enumerate(work.rows) if not row.is_stage), None)
    if first_material_index is None:
        errors.append("Add a starting KSM before the first stage.")
    elif first_material_index > stages[0]:
        errors.append("The starting KSM must appear before the first stage.")

    for index, row in enumerate(work.rows):
        row_number = index + 2  # Excel-style row number (header is row 1).
        if not row.chemical_name:
            errors.append(_first_error_location(row_number, "Chemical/stage name is required."))
            continue

        if row.is_stage:
            if row.molecular_weight is None or row.molecular_weight <= 0:
                errors.append(_first_error_location(row_number, "Stage molecular weight must be greater than zero."))
            if row.yield_percentage is None or not (0 < row.yield_percentage <= 100):
                errors.append(_first_error_location(row_number, "Stage yield must be greater than 0 and at most 100%."))
            continue

        material_type = (row.material_type or "").strip()
        if index == first_material_index and (
            row.molecular_weight is None or row.molecular_weight <= 0
        ):
            errors.append(_first_error_location(row_number, "Starting KSM molecular weight must be greater than zero."))
        if material_type not in MATERIAL_TYPES:
            errors.append(_first_error_location(row_number, f"Type must be one of: {', '.join(MATERIAL_TYPES)}."))
            continue

        # Match VBA defaults before validating type-specific inputs.
        if material_type != "Molarity Solution" and (row.strength is None or row.strength == 0):
            row.strength = 100.0
            notes.append(f"{row.chemical_name}: strength defaulted to 100.")

        if material_type == "Solvent" and row.density is None:
            row.density = 1.0
            notes.append(f"{row.chemical_name}: solvent density defaulted to 1.")

        if row.equivalent is None or row.equivalent <= 0:
            errors.append(_first_error_location(row_number, "Mole Eq. must be greater than zero."))
        if row.recovery_percentage < 0 or row.recovery_percentage > 100:
            errors.append(_first_error_location(row_number, "Recovery must be between 0 and 100 (enter 10 for 10%)."))
        if row.unit_cost_per_kg is None:
            errors.append(_first_error_location(row_number, "Unit cost is required; enter 0 if genuinely free."))
        elif row.unit_cost_per_kg < 0:
            errors.append(_first_error_location(row_number, "Unit cost cannot be negative."))

        if material_type in {"Reagent", "Solvent", "W/W"}:
            if row.strength is None or not (0 < row.strength <= 100):
                errors.append(_first_error_location(row_number, "Strength/active percentage must be greater than 0 and at most 100."))
        if material_type == "Reagent":
            if row.molecular_weight is None or row.molecular_weight <= 0:
                errors.append(_first_error_location(row_number, "Molecular weight is required for Reagent."))
        elif material_type == "Solvent":
            if row.density is None or row.density <= 0:
                errors.append(_first_error_location(row_number, "Solvent density must be greater than zero."))
        elif material_type == "Molarity Solution":
            if row.density is None or row.density <= 0:
                errors.append(_first_error_location(row_number, "Density is required and must be greater than zero for Molarity Solution."))
            if row.strength is None or row.strength <= 0:
                errors.append(_first_error_location(row_number, "Molarity is required and must be greater than zero."))
        elif material_type == "W/W":
            if row.equivalent is not None and row.equivalent > 1:
                errors.append(_first_error_location(row_number, "W/W Mole Eq. is expected as a mass fraction (for example, 0.15 for 15%)."))

    return work, errors, notes


# ============================================================
# 4. QUANTITY CALCULATION ENGINE (VBA FORMULAS)
# ============================================================
def _apply_quantity_formula(row: RMCRow, base_qty: float, base_mw: float) -> float:
    """Port of VBA ApplyQtyFormula. Returns Qty Required in kg."""
    if base_qty <= 0 or base_mw <= 0:
        return 0.0

    eq = _number_or_zero(row.equivalent)
    mw = _number_or_zero(row.molecular_weight)
    density = _number_or_zero(row.density)
    strength = _number_or_zero(row.strength) or 100.0
    material_type = (row.material_type or "").strip()

    if material_type == "Reagent":
        return (base_qty / base_mw) * (eq * mw) * (100.0 / strength)
    if material_type == "Solvent":
        return (base_qty * eq * density) / (strength / 100.0)
    if material_type == "Molarity Solution":
        return (base_qty / base_mw) * eq * (1000.0 * density / strength)
    if material_type == "W/W":
        return base_qty * eq
    raise RMCValidationError(f"Unsupported material type: {material_type!r}.")


def calculate_required_quantities(project: RMCProject) -> RMCProject:
    """Calculate stage and material quantities in the same sequence as VBA."""
    result = deepcopy(project)
    rows = result.rows
    stages = [i for i, row in enumerate(rows) if row.is_stage]
    if not stages:
        raise RMCValidationError("No stage rows found.")

    # The last stage's quantity is the user-entered final target.
    rows[stages[-1]].qty_required_kg = result.target_qty_kg

    # ReverseCalculation: previous stage qty from current stage qty/MWs/yield.
    for stage_position in range(len(stages) - 1, 0, -1):
        current = rows[stages[stage_position]]
        previous = rows[stages[stage_position - 1]]
        q_current = _number_or_zero(current.qty_required_kg)
        mw_current = _number_or_zero(current.molecular_weight)
        mw_previous = _number_or_zero(previous.molecular_weight)
        yield_current = _number_or_zero(current.yield_percentage)
        if q_current > 0 and mw_current > 0 and mw_previous > 0 and yield_current > 0:
            previous.qty_required_kg = q_current / (
                (mw_current / mw_previous) * (yield_current / 100.0)
            )

    # Special first non-stage row: VBA treats it as the starting KSM,
    # regardless of its selected material type.
    first_material_index = next((i for i, row in enumerate(rows) if not row.is_stage), None)
    if first_material_index is None:
        raise RMCValidationError("Add a starting KSM before the first stage.")
    first_stage_index = stages[0]
    first_stage = rows[first_stage_index]
    special = rows[first_material_index]
    q_stage = _number_or_zero(first_stage.qty_required_kg)
    mw_stage = _number_or_zero(first_stage.molecular_weight)
    y_stage = _number_or_zero(first_stage.yield_percentage)
    mw_special = _number_or_zero(special.molecular_weight)
    if q_stage > 0 and mw_stage > 0 and mw_special > 0 and y_stage > 0:
        special.qty_required_kg = q_stage / (
            (mw_stage / mw_special) * (y_stage / 100.0)
        )
    else:
        special.qty_required_kg = 0.0

    # Materials between the starting KSM and the first stage.
    base_qty = _number_or_zero(special.qty_required_kg)
    base_mw = _number_or_zero(special.molecular_weight)
    for index in range(first_material_index + 1, first_stage_index):
        if not rows[index].is_stage:
            rows[index].qty_required_kg = _apply_quantity_formula(rows[index], base_qty, base_mw)

    # Materials between each stage and the next stage use the previous stage as base.
    for stage_position in range(len(stages) - 1):
        previous_stage_index = stages[stage_position]
        next_stage_index = stages[stage_position + 1]
        base_qty = _number_or_zero(rows[previous_stage_index].qty_required_kg)
        base_mw = _number_or_zero(rows[previous_stage_index].molecular_weight)
        for index in range(previous_stage_index + 1, next_stage_index):
            if not rows[index].is_stage:
                rows[index].qty_required_kg = _apply_quantity_formula(rows[index], base_qty, base_mw)

    return result


# ============================================================
# 5. CONSUMPTION AND COST ENGINE
# ============================================================
def calculate_consumption(rows: list[RMCRow]) -> None:
    """Port of VBA CalculateQtyConsumed; edits result rows in place."""
    for row in rows:
        if row.is_stage:
            row.recovery_percentage = 0.0
            row.qty_consumed_kg = None
            continue
        qty = _number_or_zero(row.qty_required_kg)
        recovery = _number_or_zero(row.recovery_percentage)
        row.qty_consumed_kg = qty * (1.0 - recovery / 100.0) if qty > 0 else None


def calculate_costs(rows: list[RMCRow]) -> None:
    """Calculate material costs, cumulative stage costs, final unit cost.

    Material percentages intentionally exclude stage subtotal rows. The original
    VBA also assigns percentages to cumulative stage rows, which double-counts
    their already-included material costs. The Excel copy was revised to use a
    material-only distribution, so this implementation follows that presentation.
    """
    stages = [i for i, row in enumerate(rows) if row.is_stage]
    if not stages:
        raise RMCValidationError("No stage rows found for cost calculation.")

    # Individual material cost.
    for row in rows:
        if row.is_stage:
            row.unit_cost_per_kg = None
            row.total_cost = 0.0
            row.cost_percentage = None
            continue
        consumed = _number_or_zero(row.qty_consumed_kg)
        unit_cost = _number_or_zero(row.unit_cost_per_kg)
        row.total_cost = consumed * unit_cost if consumed > 0 and unit_cost > 0 else 0.0
        row.cost_percentage = None

    # Cumulative cost at each stage, just as VBA does.
    for position, stage_index in enumerate(stages):
        if position == 0:
            block_start = 0
            previous_stage_total = 0.0
        else:
            block_start = stages[position - 1] + 1
            previous_stage_total = _number_or_zero(rows[stages[position - 1]].total_cost)
        block_cost = sum(
            _number_or_zero(rows[i].total_cost)
            for i in range(block_start, stage_index)
            if not rows[i].is_stage
        )
        rows[stage_index].total_cost = previous_stage_total + block_cost

    # Only the final stage carries total unit cost in the original VBA.
    final_stage = rows[stages[-1]]
    final_total = _number_or_zero(final_stage.total_cost)
    final_qty = _number_or_zero(final_stage.qty_required_kg)
    if final_qty > 0:
        final_stage.unit_cost_per_kg = final_total / final_qty

    # Material-only percentage breakdown: do not count stage subtotals again.
    if final_total > 0:
        for row in rows:
            if not row.is_stage:
                row.cost_percentage = _number_or_zero(row.total_cost) * 100.0 / final_total


def calculate_rmc(project: RMCProject) -> tuple[RMCProject, list[str]]:
    """Validate, apply VBA defaults, calculate quantities, consumption and costs."""
    normalized, errors, notes = validate_project(project)
    if errors:
        raise RMCValidationError("\n".join(errors))
    calculated = calculate_required_quantities(normalized)
    calculate_consumption(calculated.rows)
    calculate_costs(calculated.rows)
    return calculated, notes


# ============================================================
# 6. STREAMLIT TABLE CONVERSION AND EXAMPLE DATA
# ============================================================
def empty_input_dataframe() -> pd.DataFrame:
    df = pd.DataFrame(columns=INPUT_COLUMNS)
    df["Stage row"] = pd.Series(dtype="bool")
    for column in NUMERIC_INPUT_COLUMNS:
        df[column] = pd.Series(dtype="float64")
    return df[INPUT_COLUMNS]


def example_input_dataframe() -> pd.DataFrame:
    records = [
        {"Chemical Name": "KSM 1", "Stage row": False, "CAS No": "", "Type": "Reagent", "Strength (M)/Active (%)": 100.0, "Mol. Wt.": 50.0, "Density": None, "Yield %": None, "Mole Eq.": 1.0, "Recovery %": 0.0, "Unit Cost (Rs./kg)": 100.0, "Source": "", "Remarks": "Starting KSM"},
        {"Chemical Name": "Reagent A", "Stage row": False, "CAS No": "", "Type": "Reagent", "Strength (M)/Active (%)": 90.0, "Mol. Wt.": 60.0, "Density": None, "Yield %": None, "Mole Eq.": 1.5, "Recovery %": 10.0, "Unit Cost (Rs./kg)": 250.0, "Source": "", "Remarks": ""},
        {"Chemical Name": "Solvent A", "Stage row": False, "CAS No": "", "Type": "Solvent", "Strength (M)/Active (%)": 100.0, "Mol. Wt.": None, "Density": 0.8, "Yield %": None, "Mole Eq.": 2.0, "Recovery %": 0.0, "Unit Cost (Rs./kg)": 40.0, "Source": "", "Remarks": ""},
        {"Chemical Name": "Intermediate A", "Stage row": True, "CAS No": "", "Type": "", "Strength (M)/Active (%)": None, "Mol. Wt.": 100.0, "Density": None, "Yield %": 85.0, "Mole Eq.": 1.0, "Recovery %": None, "Unit Cost (Rs./kg)": None, "Source": "", "Remarks": "Stage 1 output; KSM for Stage 2"},
        {"Chemical Name": "Reagent B", "Stage row": False, "CAS No": "", "Type": "Reagent", "Strength (M)/Active (%)": 100.0, "Mol. Wt.": 80.0, "Density": None, "Yield %": None, "Mole Eq.": 0.5, "Recovery %": 0.0, "Unit Cost (Rs./kg)": 300.0, "Source": "", "Remarks": ""},
        {"Chemical Name": "Molarity Solution", "Stage row": False, "CAS No": "", "Type": "Molarity Solution", "Strength (M)/Active (%)": 2.0, "Mol. Wt.": None, "Density": 1.1, "Yield %": None, "Mole Eq.": 0.2, "Recovery %": 5.0, "Unit Cost (Rs./kg)": 500.0, "Source": "", "Remarks": "Strength is molarity (M)"},
        {"Chemical Name": "W/W Material", "Stage row": False, "CAS No": "", "Type": "W/W", "Strength (M)/Active (%)": 100.0, "Mol. Wt.": None, "Density": None, "Yield %": None, "Mole Eq.": 0.15, "Recovery %": 0.0, "Unit Cost (Rs./kg)": 80.0, "Source": "", "Remarks": "0.15 = 15% mass fraction"},
        {"Chemical Name": "Solvent B", "Stage row": False, "CAS No": "", "Type": "Solvent", "Strength (M)/Active (%)": 100.0, "Mol. Wt.": None, "Density": 0.9, "Yield %": None, "Mole Eq.": 1.0, "Recovery %": 0.0, "Unit Cost (Rs./kg)": 35.0, "Source": "", "Remarks": ""},
        {"Chemical Name": "Final Product B", "Stage row": True, "CAS No": "", "Type": "", "Strength (M)/Active (%)": None, "Mol. Wt.": 120.0, "Density": None, "Yield %": 80.0, "Mole Eq.": None, "Recovery %": None, "Unit Cost (Rs./kg)": None, "Source": "", "Remarks": "Final stage"},
    ]
    df = pd.DataFrame(records, columns=INPUT_COLUMNS)
    df["Stage row"] = df["Stage row"].astype(bool)
    for column in NUMERIC_INPUT_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce").astype("float64")
    return df


def dataframe_to_project(
    df: pd.DataFrame,
    project_name: str,
    customer: str,
    prepared_by: str,
    project_date: str,
    target_qty_kg: float,
) -> RMCProject:
    rows: list[RMCRow] = []
    for _, series in df.iterrows():
        record = series.to_dict()
        if not _row_has_data(record):
            continue
        try:
            rows.append(
                RMCRow(
                    chemical_name="" if _is_blank(record.get("Chemical Name")) else str(record.get("Chemical Name")).strip(),
                    is_stage=bool(record.get("Stage row", False)) if not _is_blank(record.get("Stage row")) else False,
                    cas_no="" if _is_blank(record.get("CAS No")) else str(record.get("CAS No")).strip(),
                    material_type=None if _is_blank(record.get("Type")) else str(record.get("Type")).strip(),
                    strength=_to_float(record.get("Strength (M)/Active (%)")),
                    molecular_weight=_to_float(record.get("Mol. Wt.")),
                    density=_to_float(record.get("Density")),
                    yield_percentage=_to_float(record.get("Yield %")),
                    equivalent=_to_float(record.get("Mole Eq.")),
                    recovery_percentage=_to_float(record.get("Recovery %")) or 0.0,
                    unit_cost_per_kg=_to_float(record.get("Unit Cost (Rs./kg)")),
                    source="" if _is_blank(record.get("Source")) else str(record.get("Source")),
                    remarks="" if _is_blank(record.get("Remarks")) else str(record.get("Remarks")),
                )
            )
        except ValueError as exc:
            raise RMCValidationError(f"Input row {len(rows) + 2}: {exc}") from exc
    return RMCProject(
        project_name=project_name.strip(),
        customer=customer.strip(),
        prepared_by=prepared_by.strip(),
        date=project_date,
        target_qty_kg=float(target_qty_kg),
        rows=rows,
    )


def results_to_dataframe(project: RMCProject) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for row in project.rows:
        records.append({
            "Row Type": "STAGE" if row.is_stage else "MATERIAL",
            "Chemical Name": row.chemical_name,
            "CAS No": row.cas_no,
            "Type": "" if row.is_stage else (row.material_type or ""),
            "Strength (M)/Active (%)": row.strength,
            "Mol. Wt.": row.molecular_weight,
            "Density": row.density,
            "Yield %": row.yield_percentage,
            "Mole Eq.": row.equivalent,
            "Qty Required (kg)": row.qty_required_kg,
            "Recovery %": None if row.is_stage else row.recovery_percentage,
            "Qty Consumed (kg)": row.qty_consumed_kg,
            "Unit Cost (Rs./kg)": row.unit_cost_per_kg,
            "Total Cost (Rs.)": row.total_cost,
            "% of Material Cost": row.cost_percentage,
            "Source": row.source,
            "Remarks": row.remarks,
        })
    return pd.DataFrame(records, columns=OUTPUT_COLUMNS)


def _input_signature(df: pd.DataFrame, project_info: dict[str, Any]) -> str:
    payload = {
        "project": project_info,
        "rows": json.loads(df.to_json(orient="records", double_precision=12)),
    }
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()


# ============================================================
# 7. EXCEL EXPORT
# ============================================================
def export_rmc_excel(project: RMCProject, input_df: pd.DataFrame) -> bytes:
    """Export the inputs and calculated RMC into a formatted Excel workbook."""
    from openpyxl import load_workbook
    from openpyxl.styles import Font, PatternFill, Border, Side, Alignment
    from openpyxl.utils import get_column_letter

    results_df = results_to_dataframe(project)
    output = BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        results_df.to_excel(writer, sheet_name="RMC", index=False, startrow=8)
        input_df.to_excel(writer, sheet_name="Inputs", index=False)

    output.seek(0)
    wb = load_workbook(output)
    ws = wb["RMC"]
    last_col = len(OUTPUT_COLUMNS)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=last_col)
    ws.cell(1, 1, "Raw Material Cost Sheet")
    ws.cell(1, 1).font = Font(name="Arial", size=16, bold=True, color="3C3C3C")
    ws.cell(1, 1).alignment = Alignment(horizontal="center")

    metadata = [
        ("Project", project.project_name),
        ("Customer", project.customer),
        ("Prepared By", project.prepared_by),
        ("Date", project.date),
        ("Final Target Quantity (kg)", project.target_qty_kg),
    ]
    for row_no, (label, value) in enumerate(metadata, start=3):
        ws.cell(row_no, 1, label).font = Font(bold=True)
        ws.cell(row_no, 2, value)

    header_row = 9
    header_fill = PatternFill("solid", fgColor="FABF8F")
    stage_fill = PatternFill("solid", fgColor="FCD5B4")
    thin_gray = Side(style="thin", color="B7B7B7")
    for cell in ws[header_row]:
        cell.fill = header_fill
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = Border(bottom=thin_gray)

    for excel_row in range(header_row + 1, ws.max_row + 1):
        row_type = ws.cell(excel_row, 1).value
        for cell in ws[excel_row]:
            cell.border = Border(bottom=Side(style="hair", color="D9D9D9"))
        if row_type == "STAGE":
            for cell in ws[excel_row]:
                cell.fill = stage_fill
                cell.font = Font(bold=True)
        # Display consistent decimals for RMC numeric columns.
        for col in range(5, last_col + 1):
            header = ws.cell(header_row, col).value
            if header in {"Strength (M)/Active (%)", "Mol. Wt.", "Yield %", "Mole Eq."}:
                ws.cell(excel_row, col).number_format = "0.00"
            elif header == "Density":
                ws.cell(excel_row, col).number_format = "0.000"
            elif header in {"Qty Required (kg)", "Qty Consumed (kg)"}:
                ws.cell(excel_row, col).number_format = "0.000"
            elif header in {"Unit Cost (Rs./kg)", "Total Cost (Rs.)"}:
                ws.cell(excel_row, col).number_format = '#,##0.00'
            elif header == "% of Material Cost":
                ws.cell(excel_row, col).number_format = "0.00"

    ws.freeze_panes = "A10"
    ws.auto_filter.ref = f"A{header_row}:{get_column_letter(last_col)}{ws.max_row}"
    ws.row_dimensions[header_row].height = 32
    for col in range(1, last_col + 1):
        values = [str(ws.cell(r, col).value or "") for r in range(1, ws.max_row + 1)]
        ws.column_dimensions[get_column_letter(col)].width = min(max(max(map(len, values), default=10) + 2, 12), 32)
    ws.sheet_view.showGridLines = False

    input_ws = wb["Inputs"]
    input_ws.freeze_panes = "A2"
    input_ws.auto_filter.ref = input_ws.dimensions
    input_ws.sheet_view.showGridLines = False
    for cell in input_ws[1]:
        cell.fill = header_fill
        cell.font = Font(bold=True)
    for col in range(1, input_ws.max_column + 1):
        values = [str(input_ws.cell(r, col).value or "") for r in range(1, input_ws.max_row + 1)]
        input_ws.column_dimensions[get_column_letter(col)].width = min(max(max(map(len, values), default=10) + 2, 12), 32)

    final_output = BytesIO()
    wb.save(final_output)
    return final_output.getvalue()


# ============================================================
# 8. STREAMLIT UI
# ============================================================
def _set_example_state() -> None:
    st.session_state["input_base_df"] = example_input_dataframe()
    st.session_state.pop("rmc_input_editor", None)
    st.session_state["project_name"] = "RMC Demo"
    st.session_state["customer"] = "Demo Customer"
    st.session_state["prepared_by"] = ""
    st.session_state["project_date"] = date.today()
    st.session_state["target_qty_kg"] = 10.0
    st.session_state.pop("last_calculation", None)


def _set_blank_state() -> None:
    st.session_state["input_base_df"] = empty_input_dataframe()
    st.session_state.pop("rmc_input_editor", None)
    st.session_state["project_name"] = ""
    st.session_state["customer"] = ""
    st.session_state["prepared_by"] = ""
    st.session_state["project_date"] = date.today()
    st.session_state["target_qty_kg"] = 10.0
    st.session_state.pop("last_calculation", None)


def main() -> None:
    if st is None:
        raise SystemExit("Streamlit is not installed. Run: python -m pip install -r requirements.txt")

    st.set_page_config(page_title="RMC Calculator", layout="wide")
    st.title("Raw Material Cost (RMC) Calculator")
    st.caption("Stage-based RMC using the calculation rules from your VBA workbook.")

    if "input_base_df" not in st.session_state:
        _set_example_state()

    top_a, top_b = st.columns([1, 1])
    with top_a:
        if st.button("Load demonstration example", width="stretch"):
            _set_example_state()
            st.rerun()
    with top_b:
        if st.button("Start a blank RMC", width="stretch"):
            _set_blank_state()
            st.rerun()

    st.subheader("1. Project details")
    c1, c2, c3 = st.columns(3)
    with c1:
        project_name = st.text_input("Project name", key="project_name", placeholder="Enter project name")
        customer = st.text_input("Customer", key="customer")
    with c2:
        prepared_by = st.text_input("Prepared by", key="prepared_by")
        project_date = st.date_input("Date", key="project_date")
    with c3:
        target_qty = st.number_input("Final target quantity (kg)", min_value=0.0, step=0.5, format="%.3f", key="target_qty_kg")

    st.subheader("2. Materials and stages")
    st.info(
        "Enter rows in manufacturing order. Mark intermediate/final output rows using **Stage row**. "
        "The final stage must be the last non-blank row. The first material row is treated as the starting KSM, as in the VBA."
    )
    column_config = {
        "Chemical Name": st.column_config.TextColumn("Chemical Name", required=True, width="medium"),
        "Stage row": st.column_config.CheckboxColumn("Stage row", help="Tick for intermediate/final stage rows."),
        "Type": st.column_config.SelectboxColumn("Type", options=MATERIAL_TYPES, width="medium"),
        "Strength (M)/Active (%)": st.column_config.NumberColumn("Strength (M)/Active (%)", min_value=0.0, format="%.3f"),
        "Mol. Wt.": st.column_config.NumberColumn("Mol. Wt.", min_value=0.0, format="%.4f"),
        "Density": st.column_config.NumberColumn("Density", min_value=0.0, format="%.4f"),
        "Yield %": st.column_config.NumberColumn("Yield %", min_value=0.0, max_value=100.0, format="%.2f"),
        "Mole Eq.": st.column_config.NumberColumn("Mole Eq.", min_value=0.0, format="%.4f"),
        "Recovery %": st.column_config.NumberColumn("Recovery %", min_value=0.0, max_value=100.0, format="%.2f"),
        "Unit Cost (Rs./kg)": st.column_config.NumberColumn("Unit Cost (Rs./kg)", min_value=0.0, format="%.2f"),
    }
    input_df = st.data_editor(
        st.session_state["input_base_df"],
        key="rmc_input_editor",
        num_rows="dynamic",
        width="stretch",
        hide_index=True,
        column_config=column_config,
    )

    project_info = {
        "project_name": project_name,
        "customer": customer,
        "prepared_by": prepared_by,
        "date": str(project_date),
        "target_qty_kg": float(target_qty),
    }
    signature = _input_signature(input_df, project_info)

    if st.button("Calculate RMC", type="primary", width="stretch"):
        try:
            project = dataframe_to_project(
                input_df, project_name, customer, prepared_by, str(project_date), float(target_qty)
            )
            calculated, notes = calculate_rmc(project)
            st.session_state["last_calculation"] = {
                "signature": signature,
                "project": calculated,
                "notes": notes,
                "input_df": input_df.copy(),
            }
        except RMCValidationError as exc:
            st.session_state.pop("last_calculation", None)
            st.error("RMC could not be calculated. Correct the following input(s):")
            for message in str(exc).splitlines():
                st.write(f"- {message}")
        except Exception as exc:  # Surface input/UI errors rather than silently failing.
            st.error(f"Unexpected calculation error: {exc}")
            st.exception(exc)

    calculation = st.session_state.get("last_calculation")
    if calculation:
        if calculation["signature"] != signature:
            st.warning("Inputs have changed since the last calculation. Click **Calculate RMC** to refresh the results.")
            return

        calculated = calculation["project"]
        if calculation["notes"]:
            with st.expander("VBA-compatible defaults applied"):
                for note in calculation["notes"]:
                    st.write(f"- {note}")

        results = results_to_dataframe(calculated)
        stages = [row for row in calculated.rows if row.is_stage]
        final_stage = stages[-1]
        total_cost = _number_or_zero(final_stage.total_cost)
        unit_cost = _number_or_zero(final_stage.unit_cost_per_kg)
        material_costs = sum(_number_or_zero(row.total_cost) for row in calculated.rows if not row.is_stage)

        st.subheader("3. Calculated RMC")
        m1, m2, m3 = st.columns(3)
        m1.metric("Final target", f"{calculated.target_qty_kg:,.3f} kg")
        m2.metric("Final material cost", f"₹{total_cost:,.2f}")
        m3.metric("Cost per kg", f"₹{unit_cost:,.2f}")
        if not math.isclose(material_costs, total_cost, rel_tol=1e-7, abs_tol=0.01):
            st.warning("Material costs do not reconcile to the final stage total. Review stage ordering and input rows.")

        st.dataframe(
            results,
            width="stretch",
            hide_index=True,
            column_config={
                "Qty Required (kg)": st.column_config.NumberColumn(format="%.3f"),
                "Qty Consumed (kg)": st.column_config.NumberColumn(format="%.3f"),
                "Unit Cost (Rs./kg)": st.column_config.NumberColumn(format="%.2f"),
                "Total Cost (Rs.)": st.column_config.NumberColumn(format="%.2f"),
                "% of Material Cost": st.column_config.NumberColumn(format="%.2f%%"),
            },
        )
        st.caption(
            "Stage total cost is cumulative. Material-cost percentages exclude stage rows to avoid double-counting subtotals; "
            "this is a deliberate improvement over the original VBA percentage loop."
        )
        excel_bytes = export_rmc_excel(calculated, calculation["input_df"])
        safe_name = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in calculated.project_name).strip("_") or "RMC"
        st.download_button(
            "Download RMC Excel workbook",
            data=excel_bytes,
            file_name=f"{safe_name}_RMC.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            width="stretch",
        )

    st.divider()
    with st.expander("Calculation rules and assumptions"):
        st.markdown(
            """
            - **Stage rows:** molecular weight and yield are required; the final target quantity is entered above.
            - **Backward stage formula:** previous quantity = current quantity / ((current MW / previous MW) × current stage yield fraction).
            - **First material row:** treated as the starting KSM using the VBA special-row formula.
            - **Reagent:** `(base quantity / base MW) × Eq × material MW × 100 / strength`.
            - **Solvent:** `base quantity × Eq × density / (strength / 100)`.
            - **Molarity Solution:** `(base quantity / base MW) × Eq × (1000 × density / molarity)`.
            - **W/W:** `base quantity × Eq`.
            - **Consumed quantity:** `required quantity × (1 − recovery / 100)`.
            - **Material cost:** `consumed quantity × unit cost`; stage rows display cumulative subtotal cost.

            The formulas follow the supplied VBA's current calculation model. In particular, the backward calculation assumes a 1:1 molar relationship and does not include reaction stoichiometric coefficients. Validate unit conventions and process chemistry against approved batch records before production use.
            """
        )


if __name__ == "__main__":
    if st is None:
        raise SystemExit("Streamlit is not installed. Run: python -m pip install -r requirements.txt")
    main()
