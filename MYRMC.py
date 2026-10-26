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


if __name__ == "__main__":
    project = RMCProject(
        project_name="RMC Practice",
        target_qty_kg=10.0
    )

    print("RMC Engine Started")
    print("Project:", project.project_name)
    print("Target Quantity:", project.target_qty_kg, "kg")
    print("Material Rows:", len(project.rows))