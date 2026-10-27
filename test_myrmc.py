from MYRMC import RMCProject, RMCRow, calculate_required_quantities
from MYRMC import calculate_qty_consumed
from MYRMC import calculate_costs
from MYRMC import calculate_rmc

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
        unit_cost_per_kg=100,
    ),
    RMCRow(
        "Reagent A",
        material_type="Reagent",
        strength=90,
        molecular_weight=60,
        equivalent=1.5,
        recovery_percentage=10,
        unit_cost_per_kg=250, 
    ),
    RMCRow(
        "Solvent A",
        material_type="Solvent",
        strength=100,
        density=0.8,
        equivalent=2.0,
        unit_cost_per_kg=40,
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
        unit_cost_per_kg=300,
    ),
    RMCRow(
        "Molarity Solution",
        material_type="Molarity Solution",
        strength=2.0,
        density=1.1,
        equivalent=0.2,
        recovery_percentage=5,
        unit_cost_per_kg=500,
    ),
    RMCRow(
        "W/W Material",
        material_type="W/W",
        strength=100,
        equivalent=0.15,
        unit_cost_per_kg=80,
    ),
    RMCRow(
        "Solvent B",
        material_type="Solvent",
        strength=100,
        density=0.9,
        equivalent=1.0,
        unit_cost_per_kg=35,
    ),
    RMCRow(
        "Final Product B",
        is_stage=True,
        molecular_weight=120,
        yield_percentage=80,
    ),
]

calculate_rmc(project)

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

assert abs(
    project.final_total_cost_rs - 10908.088235
) < 0.01

assert abs(
    project.final_unit_cost_per_kg - 1090.808824
) < 0.01

print(f"\nFinal batch cost: ₹{project.final_total_cost_rs:.2f}")
print(
    "Final unit cost: "
    f"₹{project.final_unit_cost_per_kg:.4f}/kg"
)

print("\nPASS: Cost calculations match the example.")

print("\n--- Row Cost Verification ---")

expected_costs = [
    612.7451,       # KSM 1
    2757.3529,      # Reagent A
    392.1569,       # Solvent A
    3762.2549,      # Intermediate A: cumulative
    1250.0000,      # Reagent B
    5442.7083,      # Molarity Solution
    125.0000,       # W/W Material
    328.1250,       # Solvent B
    10908.0882,     # Final Product B: cumulative
]

for row, expected_cost in zip(project.rows, expected_costs):
    actual_cost = row.total_cost_rs

    assert actual_cost is not None
    assert abs(actual_cost - expected_cost) < 0.01, (
        f"{row.chemical_name}: expected cost "
        f"{expected_cost:.4f}, got {actual_cost:.4f}"
    )

    print(f"{row.chemical_name}: ₹{actual_cost:.2f}")

print("\nPASS: All row costs match the example.")

print("\n--- Cost Percentage Verification ---")

expected_final_cost = 10908.088235

for row, expected_cost in zip(project.rows, expected_costs):
    expected_percentage = (
        expected_cost / expected_final_cost
    ) * 100.0

    actual_percentage = row.cost_percentage_rs

    assert actual_percentage is not None
    assert abs(actual_percentage - expected_percentage) < 0.01, (
        f"{row.chemical_name}: expected "
        f"{expected_percentage:.4f}%, got {actual_percentage:.4f}%"
    )

    print(
        f"{row.chemical_name}: "
        f"{actual_percentage:.4f}%"
    )

print("\nPASS: All cost percentages match the example.")