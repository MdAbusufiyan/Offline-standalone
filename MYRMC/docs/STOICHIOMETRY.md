# Stoichiometry Calculator

The Stoichiometry Calculator converts reaction inputs into required moles, masses, and solution volumes. It is designed for reaction planning where one KSM or base quantity anchors the calculation and other components are scaled by equivalents or a selected calculation mode.

## Supported calculations

The calculator supports the following calculation types:

| Calculation | Purpose |
|---|---|
| Moles | Convert mass and molecular weight into moles |
| Assay-corrected mass | Apply an assay percentage to a supplied mass |
| Stoichiometric moles | Scale base moles by equivalents |
| Reagent requirement | Determine required reagent amount from the base quantity |
| Reagent mass | Convert required active quantity into supplied mass |
| Liquid volume | Convert mass to volume using density |
| Prepared solvent volume | Calculate solvent requirement using the configured factor and basis |
| Molarity volume | Calculate solution volume from moles and molarity |
| Normality volume | Calculate solution volume from equivalents and normality |

## Workflow

1. Enter one KSM or base row.
2. Add reagent, catalyst, additive, or solvent rows.
3. Select the role and calculation/dosing mode for each row.
4. Enter equivalents, molecular weight, assay or strength, density, molarity, normality, or n-factor as required.
5. Run **Calculate Stoichiometry**.
6. Review calculated output columns and any row-level errors.
7. Export a workbook/report if the result needs to be shared or archived.

The table locks cells that are not relevant to the selected role or mode. Grey cells are not necessarily missing data; they indicate fields that the selected calculation does not use.

## Important conventions

- Percentages are treated as percentages, not fractions.
- Positive numeric fields must be greater than zero.
- Assay correction follows the current engine rule and should be confirmed for the process.
- Normality calculations require an n-factor where applicable.
- Density is required for mass-to-volume conversions.
- A prepared-solvent calculation depends on the configured solvent factor and mass basis.

## Validation behavior

The engine rejects missing required fields, zero or negative values, invalid percentages, non-numeric values, and rows without a calculation type when inputs are present. Errors identify the affected row or field where possible.

The calculation engine is `MYRMC/stoichiometry_engine.py`; the desktop table is `MYRMC/stoichiometry_ui.py`. `add-ons/stoichiometry_test_guide.md` documents expected outputs and error cases for the supplied test inputs/workbooks.

## Excel workflow

Stoichiometry supports workbook import, template export, and report export. Imported output columns are cleared so the current inputs can be recalculated instead of silently trusting stale results.

## Limitations

This tool performs arithmetic based on supplied inputs. It does not determine reaction feasibility, select a mechanism, validate purity, model equilibria or kinetics, or replace a process chemist's review of units and assumptions.
