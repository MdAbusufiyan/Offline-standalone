from dataclasses import dataclass, field


# ==================================================
# SECTION 1: RMC DATA MODELS
# ==================================================

@dataclass
class RMCRow:
    # Material or stage identification
    chemical_name: str
    is_stage: bool = False

    # Chemical properties
    cas_no: str = ""
    material_type: str | None = None
    strength: float | None = None
    molecular_weight: float | None = None
    density: float | None = None
    yield_percentage: float | None = None
    equivalent: float | None = None

    # Quantity results
    qty_required_kg: float | None = None
    recovery_percentage: float = 0.0
    qty_consumed_kg: float | None = None

    # Cost results
    unit_cost_per_kg: float | None = None
    total_cost: float | None = None
    cost_percentage: float | None = None

    # Additional information
    source: str = ""
    remarks: str = ""


@dataclass
class RMCProject:
    # Project information
    project_name: str
    customer: str = ""
    prepared_by: str = ""
    date: str = ""

    # Production target
    target_qty_kg: float = 0.0

    # All materials and stages
    rows: list[RMCRow] = field(default_factory=list)


# ==================================================
# SECTION 2: MATERIAL QUANTITY FORMULAS
# ==================================================

def calculate_reagent_qty(
        base_qty: float,
        base_mw: float,
        material_mw: float,
        equivalent: float,
        strength: float,
) -> float:
    return(
        (base_qty/base_mw)
        *(equivalent*material_mw)
        *(100/strength)
    )

def calculate_solvent_qty(
        base_qty: float,
        equivalent: float,
        density:float,
        strength: float,
) -> float:
    return (
        (base_qty*equivalent*density)/(strength / 100)
    )
def calculate_molarity_qty(
        base_qty: float,
        base_mw: float,
        equivalent: float,
        density:float,
        molarity: float,
) -> float:
    return (
        (base_qty/base_mw) * equivalent * (1000 * density / molarity)
    )

def calculate_ww_qty(
        base_qty: float,
        equivalent: float,
) -> float:
    return base_qty * equivalent

# ==================================================
# SECTION 3: MATERIAL-TYPE SELECTOR
# ==================================================

def calculate_material_qty(
        row: RMCRow,
        base_qty: float,
        base_mw: float,
) -> float:

    material_type = (row.material_type or "").strip().upper()

    if material_type == "REAGENT":
        return calculate_reagent_qty(
            base_qty,
            base_mw,
            row.molecular_weight,
            row.equivalent,
            row.strength or 100.0,
        )

    elif material_type == "SOLVENT":
        return calculate_solvent_qty(
            base_qty,
            row.equivalent,
            row.density or 1.0,
            row.strength or 100.0,
        )
    
    elif material_type == "MOLARITY SOLUTION":
        return calculate_solvent_qty(
            base_qty,
            base_mw,
            row.equivalent,
            row.density,
            row.strength,
        )
    
    elif material_type == "W/W":
        return calculate_solvent_qty(
            base_qty,
            row.equivalent,
        )

    else:
        raise ValueError(
            f"Unsupporated material type: {material_type}"
        )

# ==================================================
# SECTION 4: BACKWARD STAGE CALCULATION
# ==================================================

def calculate_backward_stage_quantities(
        project: RMCProject,
) -> None:

    stages = [
        row for row in project.rows
        if row.is_stage
    ]

    if not stages:
        return

    stages[-1].qty_required_kg = project. target_qty_kg

    # backwards logic
    for i in range(len(stages) - 1, 0, -1):
        current_stage = stages[i]
        pervious_stage = stages[i - 1]

        current_qty = current_stage.qty_required_kg
        current_mw = current_stage.molecular_weight
        pervious_mw = pervious_stage.molecular_weight
        current_yield = current_stage.yield_percentage

        pervious_stage.qty_required_kg = (
            current_qty/((current_mw/pervious_mw)*(current_yield/100))
        )