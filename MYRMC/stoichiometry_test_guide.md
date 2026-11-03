# Stoichiometry UI test guide

Use `stoichiometry_test_inputs.csv` to enter the nine valid rows in the Stoichiometry table. Fill the listed input columns and leave the three calculated output columns blank. Run **Calculate Stoichiometry** with all rows deselected so it calculates every populated row.

| Calculation type | Expected output |
|---|---:|
| MOLES | Required Moles: 0.1 mol |
| ASSAY CORRECTED MASS | Required Mass: 9.8 g |
| STOICHIOMETRIC MOLES | Required Moles: 0.15 mol |
| REAGENT REQUIREMENT | Required Moles: 0.15 mol; Required Mass: 22.5 g |
| REAGENT MASS | Required Mass: 22.5 g |
| LIQUID VOLUME | Volume: 8 mL |
| PREPARED SOLVENT VOLUME | Volume: 11.6176 mL |
| MOLARITY VOLUME | Volume: 50 mL |
| NORMALITY VOLUME | Volume: 200 mL |

## Error handling checks

Try each case on a populated row, then press **Calculate Stoichiometry**. Each should show a `Stoichiometry Calculation Error` dialog and identify the row or invalid input.

- Delete a required input, such as Mass on the MOLES row: reports that Mass is required.
- Set a required positive input to `0` or a negative number: the engine rejects it.
- Set Strength to `0` or above `100` for ASSAY CORRECTED MASS or REAGENT MASS: the engine rejects it.
- Paste/import non-numeric text or `NaN` into a numeric input: numeric editing should reject it; calculation should reject it if introduced by import.
- Clear Calculation Type on a row that still has inputs: asks you to select a calculation type.

The assay output above reflects the current engine rule (`mass × assay / 100`). Confirm that this is the intended meaning of “assay corrected mass” for your process before relying on it for production calculations.
