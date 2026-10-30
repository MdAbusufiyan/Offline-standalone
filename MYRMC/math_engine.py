from dataclasses import dataclass, field

# SECTION 1: RMC DATA MODELS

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
    total_cost_rs: float | None = None
    cost_percentage_rs: float | None = None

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

    # Cost fields
    final_total_cost_rs: float | None = None
    final_unit_cost_per_kg: float | None = None


# SECTION 2: MATERIAL QUANTITY FORMULAS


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
        strength: float,
) -> float:
    return base_qty * (strength/100)


# SECTION 3: MATERIAL-TYPE SELECTOR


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
        return calculate_molarity_qty(
            base_qty,
            base_mw,
            row.equivalent,
            row.density,
            row.strength,
        )
    
    elif material_type == "W/W":
        return calculate_ww_qty(
            base_qty,
            row.strength or 100.0,
        )

    else:
        raise ValueError(
            f"Unsupporated material type: {material_type}"
        )


# SECTION 4: BACKWARD STAGE CALCULATION


def calculate_backward_stage_quantities(
        project: RMCProject,
) -> None:

    stages = [
        row for row in project.rows
        if row.is_stage
    ]

    if not stages:
        return

    # stages[-1].qty_required_kg = project. target_qty_kg

    # backwards logic
    for i in range(len(stages) - 1, 0, -1):
        current_stage = stages[i]
        previous_stage = stages[i - 1]

        current_qty = current_stage.qty_required_kg
        current_mw = current_stage.molecular_weight
        previous_mv = previous_stage.molecular_weight
        current_yield = current_stage.yield_percentage

        if (
            current_qty is not None
            and current_qty > 0
            and current_mw is not None
            and current_mw > 0
            and previous_mv is not None
            and previous_mv > 0
            and current_yield is not None
            and current_yield > 0
        ):

            previous_stage.qty_required_kg = (
                current_qty/((current_mw/previous_mv)*(current_yield/100))
            )


# SECTION 5: MASTER QTY REQUIRED CALCULATION


def calculate_starting_material_qty(
    first_stage: RMCRow,
    starting_material: RMCRow,
) -> float:

    # input valiation, Return to 0 if input are invalid
    if(
        first_stage.qty_required_kg is None
        or first_stage.qty_required_kg <= 0
        or first_stage.molecular_weight is None
        or first_stage.molecular_weight <= 0
        or first_stage.yield_percentage is None
        or first_stage.yield_percentage <= 0
        or starting_material.molecular_weight is None
        or starting_material.molecular_weight <= 0
    ):
        return 0.0

    return first_stage.qty_required_kg/(
        (first_stage.molecular_weight / starting_material.molecular_weight) * (first_stage.yield_percentage / 100))

def calculate_required_quantities(
        project: RMCProject,
) -> None:

    # 1. calcualte all the stages qty backwards
    stages = [
        row for row in project.rows
        if row.is_stage
    ]

    if not stages:
        return

    calculate_backward_stage_quantities(project)

    # 2. indexing KSM and intermediate
    first_stage_index = next(
        i for i, row in enumerate(project.rows)
        if row.is_stage
    )

    first_stage = project.rows[first_stage_index]

    starting_material = next(
        (
            row
            for row in project.rows[:first_stage_index]
            if not row.is_stage
        ),
        None,
    )

    # 3. calculate the special starting KSM qty
    if starting_material is not None:
        starting_material.qty_required_kg = (
            calculate_starting_material_qty(
                first_stage,
                starting_material,
            )
        )

    # 4. calculate other material qty by stage block
    base_row = starting_material

    for row in project.rows:

        if row.is_stage:
            if row is stages[-1]:
                break

            base_row = row
            continue

        if row is starting_material:
            continue

        if base_row is None:
            continue

        row.qty_required_kg = calculate_material_qty(
            row,
            base_row.qty_required_kg,
            base_row.molecular_weight,
        )

def calculate_qty_consumed(project: RMCProject) -> None:
    for row in project.rows:
        if row.is_stage:
            row.qty_consumed_kg = None
            continue

        if row.qty_required_kg is None:
            row.qty_consumed_kg = None
            continue

        recovery = row.recovery_percentage or 0.0

        row.qty_consumed_kg = (
            row.qty_required_kg * (1 - recovery / 100.0)
        )

def calculate_costs(project: RMCProject) -> None:
    running_stage_cost = 0.0
    block_material_cost = 0.0

    for row in project.rows:
        if row.is_stage:
            row.total_cost_rs = (
                running_stage_cost + block_material_cost
            )

            if(
                row.qty_required_kg is not None
                and row.qty_required_kg >0
            ):
                row.unit_cost_per_kg = (
                    row.total_cost_rs / row.qty_required_kg
            )
            else:
                row.unit_cost_per_kg
                
            running_stage_cost = row.total_cost_rs
            block_material_cost = 0.0
        else:
            qty_consumed = row.qty_consumed_kg or 0.0
            unit_cost = row.unit_cost_per_kg or 0.0

            row.total_cost_rs = qty_consumed * unit_cost
            block_material_cost += row.total_cost_rs
      
    #  final stage cummulative cost
    stage_rows = [row for row in project.rows if row.is_stage]
    if not stage_rows:
        raise ValueError("Atleast one stage is required.")

    final_stage = stage_rows[-1]
    final_cost = final_stage.total_cost_rs or 0.0
    project.final_total_cost_rs = final_cost

    final_qty = final_stage.qty_required_kg

    if final_qty is not None and final_qty > 0:
        project.final_unit_cost_per_kg = (
            final_cost / final_qty
        )
    else:
        project.final_unit_cost_per_kg = None

    # calculate each rows precentage of final batch cost.
    for row in project.rows:
        if final_cost > 0 and row.total_cost_rs is not None:
            row.cost_percentage_rs = (
                row.total_cost_rs / final_cost
            ) * 100.0
        else:
            row.cost_percentage_rs = None


# SECTION 6: MASTER RMC CALCULATION

def calculate_rmc(project: RMCProject) -> None:
    calculate_required_quantities(project)
    calculate_qty_consumed(project)
    calculate_costs(project)