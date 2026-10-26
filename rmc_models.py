from dataclasses import dataclass, field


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
    Yield_percentage: float | None = None
    equivalent: float | None = None

    qty_required_kg: float | None = None
    recovery_percentage: float | None = None
    qty_consumed_kg: float | None = None
    
    unit_cost_per_kg: float | None = None
    total_cost: float | None = None
    cost_percentage: float | None = None
    source: str | None = None
    remarks: str | None = None

# Project Information DATA
@dataclass
class RMCProject:
    project_name: str
    customer: str = ""
    prepared_by: str = ""
    date: str = ""

    target_qty_kg: float = 0.0
    rows: list[RMCRow] = field(default_factory=list)

