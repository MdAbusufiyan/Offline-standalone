# Flow Chemistry Calculator

The Flow Chemistry Calculator converts a reaction formulation into feed-stream and reactor-preparation information. It is intended for planning continuous-flow experiments where stream composition, reactor volume, residence time, and preparation volume must be consistent.

## What it calculates

The tool can report:

- KSM moles and active mass
- Component moles and supplied quantities
- Stream composition and concentration
- Total reactor flow
- Flow rate for each stream
- Flow ratio relative to the KSM stream
- Preparation volume required by each stream
- Whether each stream has sufficient prepared material
- A proportional scale factor when a stream is short
- Calculation warnings and physical-property assumptions

## Required concepts

### KSM anchor

One component is designated as the KSM. Its mass, assay, molecular weight, and optional density define the mole basis for the rest of the reaction.

### Components and streams

Every non-KSM component is assigned a stream ID. Components in the same stream must be compositionally consistent with the required feed ratio. Roles include reagent, catalyst, and additive.

### Dosing modes

Components can be entered using mass dosing, molarity, or normality. Weight/weight strength and density affect the conversion between active amount, supplied mass, and solution volume.

### Solvents

Solvents can be represented by fixed volume or a factor such as milliliters per gram of KSM, with the configured basis determining how the factor is applied.

### Measured stream volumes

Measured final stream volume can override additive volume estimation. If no measured volume is entered, the engine adds component and solvent volumes as an estimate.

## Calculation flow

1. Validate unique identifiers, numeric fields, roles, streams, and required physical properties.
2. Calculate the KSM mole basis.
3. Calculate each component's required moles and supplied quantity.
4. Build streams from assigned components and solvents.
5. Calculate stream concentration and feed ratios.
6. Calculate total flow from reactor volume and residence time.
7. Allocate stream flow rates relative to the KSM reference stream.
8. Calculate preparation volume using the preparation factor and discard count.
9. Compare available and required volume and report sufficiency/scale factor.

The calculation engine is `MYRMC/flow_engine.py`; the desktop interface is `MYRMC/flow_ui.py`.

## Validation and errors

The engine has explicit error types for missing physical properties, stoichiometry mismatch, solvent-only streams, duplicate identifiers, invalid numeric values, and general calculation errors. Read the warnings because they identify assumptions such as additive volume, density, and weight/weight strength.

## Excel workflow

Flow projects can be imported and exported with project details, reactor settings, components, solvents, measured stream volumes, and result-related fields. Recalculate after importing inputs to avoid relying on stale calculated output.

## Limitations

The tool does not model kinetics, gas evolution, compressibility, heat effects, mixing, tubing hold-up, pressure drop, pump behavior, or non-additive mixture volumes. A flow result is a formulation and arithmetic estimate, not a validated process recipe. Confirm the design experimentally and with qualified process review.
