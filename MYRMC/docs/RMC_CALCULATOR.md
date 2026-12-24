# RMC Calculator

The RMC Calculator estimates raw-material quantities and cost for a multi-stage chemical recipe. RMC means raw-material costing: the tool works backward from a target final quantity and propagates the material requirement through stages, yields, recovery, dosing modes, and unit prices.

## Primary use case

Use RMC when you need to answer questions such as:

- How much of each starting material, reagent, solvent, or intermediate is required?
- How does a stage yield or recovery affect upstream demand?
- What is the estimated material cost of the batch?
- Which material contributes most to the final cost?
- What is the estimated cost per unit of final product?

## Recipe model

The recipe table represents a backward calculation chain. Rows can describe starting materials, process materials, stages, and the final target. A stage carries its molecular weight and yield; the final row carries the target batch quantity. The calculator propagates required quantities backward through the process.

Common row inputs include:

- Material name and type
- Molecular weight
- Equivalent amount
- Strength or assay percentage
- Density
- Stage yield
- Recovery percentage
- Unit cost and cost unit
- Target quantity for the final product

Supported material behaviors include reagent dosing, solvent usage, molarity solutions, weight/weight strength, stage propagation, and final-batch targeting. The exact fields available depend on the selected material type.

## Calculation flow

1. Validate populated rows and required fields.
2. Identify the final target and process stages.
3. Propagate the target requirement backward through stage yields.
4. Calculate material requirements from equivalents, molecular weight, strength, density, or solution rules.
5. Apply recovery/consumption rules where entered.
6. Multiply consumed quantities by unit cost.
7. Accumulate cost through the recipe.
8. Report total cost, final unit cost, and row-level cost contribution.

The calculation engine is implemented in `MYRMC/rmc_math_engine.py`; the table and user interaction are implemented in `MYRMC/rmc_ui.py`.

## Input validation

The UI rejects or flags missing and invalid values, including invalid numeric input, non-positive quantities, invalid percentages, missing molecular weight where required, and incomplete stage definitions. Review every warning before using the estimate.

## Excel workflow

The calculator can export a template, import an existing workbook, and export a report. Excel operations are handled by `spreadsheet_io.py`. Use templates to keep column names and expected input structure consistent.

## Limitations

RMC is a material-cost estimate. It does not model reaction kinetics, process risk, equipment constraints, actual supplier quotations, taxes, labor, utilities, waste disposal, or validated manufacturing cost accounting. Confirm cost basis, currency, units, strength conventions, recovery assumptions, and yields independently.
