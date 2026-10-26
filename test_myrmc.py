from MYRMC import RMCProject, RMCRow, calculate_required_quantities
from MYRMC import calculate_qty_consumed

project = RMCProject(
    project_name="Quantity Test",
    target_qty_kg=10.0,
)

project.rows = [
    RMCRow(
        "KSM 1",
        material_type="Reagent",
        strength=100,
        molecular_weight=50,
    ),
    RMCRow(
        "Reagent A",
        material_type="Reagent",
        strength=90,
        molecular_weight=60,
        equivalent=1.5,
        recovery_percentage=10, 
    ),
    RMCRow(
        "Solvent A",
        material_type="Solvent",
        strength=100,
        density=0.8,
        equivalent=2.0,
    ),
    RMCRow(
        "Intermediate A",
        is_stage=True,
        molecular_weight=100,
        yield_percentage=85,
    ),
    RMCRow(
        "Reagent B",
        material_type="Reagent",
        strength=100,
        molecular_weight=80,
        equivalent=0.5,
    ),
    RMCRow(
        "Molarity Solution",
        material_type="Molarity Solution",
        strength=2.0,
        density=1.1,
        equivalent=0.2,
        recovery_percentage=5,
    ),
    RMCRow(
        "W/W Material",
        material_type="W/W",
        strength=100,
        equivalent=0.15,
    ),
    RMCRow(
        "Solvent B",
        material_type="Solvent",
        strength=100,
        density=0.9,
        equivalent=1.0,
    ),
    RMCRow(
        "Final Product B",
        is_stage=True,
        molecular_weight=120,
        yield_percentage=80,
    ),
]

calculate_required_quantities(project)
calculate_qty_consumed(project)

expected = [
    6.12745098,
    12.25490196,
    9.80392157,
    10.41666667,
    4.16666667,
    11.45833333,
    1.5625,
    9.375,
    10.0,
]

for row, expected_qty in zip(project.rows, expected):
    actual = row.qty_required_kg

    assert actual is not None
    assert abs(actual - expected_qty) < 0.0001, (
        f"{row.chemical_name}: expected {expected_qty}, got {actual}"
    )

    print(f"{row.chemical_name}: {actual:.4f} kg")

print("\nPASS: All required quantities match the example.")

print("\n Qty consumed verficatiom")

expected_consumed = [
    6.12745098,
    11.02941176,
    9.80392157,
    None,
    4.16666667,
    10.88541667,
    1.5625,
    9.375,
    None,
]

for row, expected_qty in zip(project.rows, expected_consumed):
    actual = row.qty_consumed_kg

    if expected_qty is None:
        assert actual is None, (
            f"{row.chemical_name}: expected blank consumption, got {actual}"
        )
        continue

    assert actual is not None
    assert abs(actual - expected_qty) < 0.0001, (
        f"(row.chemical_name): expected {expected_qty}, got {actual}"
    )

    print(f"{row.chemical_name}: {actual:.4f} kg")

print("\nPASS: All Qty Consumed values match the example.")
