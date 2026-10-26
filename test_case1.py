from rmc_models import RMCProject, RMCRow

# DATA models
project = RMCProject(
    project_name = "pratice RMC",
    customer = "a",
    prepared_by = "b",
    target_qty_kg = 10.0
)

project.rows.extend([
    RMCRow(
       chemical_name ="KSM 1",
       material_type = "Regaent",
       strength = 100.0,
       molecular_weight=50.0,
       unit_cost_per_kg=100.0,
    ),


    RMCRow(
        chemical_name="Reagent A",
        material_type="Reagent",
        strength=90.0,
        molecular_weight=60.0,
        equivalent=1.50,
        recovery_percentage=10.0,
        unit_cost_per_kg=250.0
    ),

    RMCRow(
        chemical_name="Solvent A",
        material_type="Solvent",
        strength=100.0,
        density=0.800,
        equivalent=2.00,
        unit_cost_per_kg=40.0
    ),

    RMCRow(
        chemical_name="Intermediate A",
        is_stage=True,
        molecular_weight=100.0,
        yield_percentage=85.0,
        equivalent=1.00
    ),

    RMCRow(
        chemical_name="Reagent B",
        material_type="Reagent",
        strength=100.0,
        molecular_weight=80.0,
        equivalent=0.50,
        unit_cost_per_kg=300.0
    ),

    RMCRow(
        chemical_name="Molarity Solution",
        material_type="Molarity Solution",
        strength=2.00,
        density=1.100,
        equivalent=0.20,
        recovery_percentage=5.0,
        unit_cost_per_kg=500.0
    ),

    RMCRow(
        chemical_name="W/W Material",
        material_type="W/W",
        strength=100.0,
        equivalent=0.15,
        unit_cost_per_kg=80.0
    ),

    RMCRow(
        chemical_name="Solvent B",
        material_type="Solvent",
        strength=100.0,
        density=0.900,
        equivalent=1.00,
        unit_cost_per_kg=35.0
    ),

    RMCRow(
        chemical_name="Final Product B",
        is_stage=True,
        molecular_weight=120.0,
        yield_percentage=80.0,
        qty_required_kg=10.0
    )
])

print("Project:",project.project_name)
print("Target quantity:", project.target_qty_kg, "kg")
print("Total:",len(project.rows))

print("\n RMC Manufacturing Seque:")

for number,row in enumerate(project.rows, start=1):
    row_type = "STAGE" if row.is_stage else "MATERIAL"
    print(f"{number}. [{row_type}] {row.chemical_name}")

assert len(project.rows) == 9
assert sum(row.is_stage for row in project.rows) == 2
assert project.rows[3].chemical_name == "Intermediate A"
assert project.rows[8].chemical_name == "Final Product B"

print("\nPass: Project structure verfied.")