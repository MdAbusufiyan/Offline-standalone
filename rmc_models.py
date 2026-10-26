from dataclasses import dataclass, field
from os import name

# Data Models
# Chemical Information DATA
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
    recovery_percentage: float =0.0
    qty_consumed_kg: float | None = None
    
    unit_cost_per_kg: float | None = None
    total_cost: float | None = None
    cost_percentage: float | None = None
    source: str =""
    remarks: str =""

# Project Information DATA
@dataclass
class RMCProject:
    project_name: str
    customer: str = ""
    prepared_by: str = ""
    date: str = ""

    target_qty_kg: float = 0.0
    rows: list[RMCRow] = field(default_factory=list)

# project validation

VAILD_MATERIAL_TYPES = {
    "REAGENT",
    "SOLVENT",
    "MOLARITY SOLUTION",
    "W/W",
    "CATALYST",
}

def validate_project(project: RMCProject) -> list[str]:
    errors = []

    for row_number, row in enumerate(project.rows, start=2):
        if row.is_stage:
            continue
    return errors
    rows_to_check = []

    for row_number, row in enumerate(project.rows, start=2):
        name = row.chemical_name.strip().upper()
        if (
            not name
            or "CONVERSION" in name
            or "CONVERTED(" in name
            or "UPDATED ON:" in name
        ):
            continue

        rows_to_check.append((row_number, row))

    stages = [
        (row_number, row)
        for row_number, row in rows_to_check
        if row.is_stage
    ]

    if not stages:
        errors.append(
            "No stage found in the project. At least one stage is required."
        )
    last_stage_row = stages[-1][0] if stages else None

    for row_number, row in rows_to_check:

        if row.is_stage:
            stage_errors = []

            if (
                row.molecular_weight is None
                or row.molecular_weight <= 0
            ):
                stage_errors.append("Molecular Weight")
            if (
                row.yield_percentage is None
                or row.yield_percentage <=0
            ):
                stage_errors.append("Yield %")
            elif row.yield_percentage > 100:
                stage_errors.append("Yield % (>100 invalid)")

            if row_number == last_stage_row:
                if (
                    row.qty_required_kg is None
                    or row.qty_required_kg <=0
                ):
                    stage_errors.append(
                        "Qty Required (last stage)"
                    )

            if stage_errors:
                errors.append(
                    f"Stage Row {row_number}: "
                    f"Missing or invalid"
                    f"{ ','.join(stage_errors)}"
                )
            continue

            # Material validation

            material_type = (
                row.material_type or ""
            ).strip().upper()

            if not material_type:
                errors.append(f"Row {row_number}: Type missing.")

            elif material_type not in VALID_MATERIAL_TYPES:
                errors.append(
                    f"Row {row_number}: "
                    f"Invalid Type '{material_type}'."
                )
            if material_type != "MOLARITY SOLUTION":
                if row.strength is None or row.strength == 0:
                    row.strength = 100.0

                if material_type == "MOLARITY SOLUTION":

                    if row.density is None:
                        errors.append(
                            f"Row {row_number}: "
                            "Density required for Molarity Solution."
                        )

        errors =  validate_project(project)

        if errors:
            print("VALIDATION FAILED:")
            for error in errors:
                print("-", error)

            else:
                print("VALIDATION PASSED: No errors found.")