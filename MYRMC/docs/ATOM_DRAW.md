# Atom Draw

Atom Draw is an interactive molecule and reaction-scheme editor inside LAB Buddy. It provides a lightweight canvas for creating and editing structures while keeping the drawing model separate from optional chemistry-aware processing.

## Editing capabilities

- Add atoms by selecting an element and clicking the canvas.
- Create bonds by connecting atoms.
- Change bond order between single, double, and triple bonds.
- Select and move atoms or structure elements.
- Erase atoms, bonds, and annotations.
- Add ring templates and common functional groups.
- Apply formal charges from negative to positive charge states.
- Add reaction arrows, equilibrium arrows, plus signs, equals marks, labels, and conditions.
- Copy/paste selected structures.
- Undo and redo edits.

## Import and export

When the optional chemistry dependency is available, Atom Draw supports SMILES import, Molfile export, 2D coordinate cleanup, and chemistry descriptors. The editor also keeps its own atom, bond, and annotation representation for interactive editing.

## Structure checks

The check function reports possible valence and structure issues without silently changing the drawing. It should be treated as a diagnostic aid, not proof that a structure is chemically correct, synthetically feasible, or safe.

## RDKit integration

RDKit can provide stronger sanitization, aromaticity and SMILES support, Molfile export, 2D layout, and descriptors such as formula, molecular weight, logP, TPSA, hydrogen-bond donors, and hydrogen-bond acceptors. Without RDKit, the application falls back to simpler editing and valence heuristics and may mark results as limited.

## Implementation

The editor is implemented in `MYRMC/draw.py`, with `Atom`, `Bond`, and `Annotation` models. It is hosted by the Atom Draw tab created in `master_ui.py`.

## Limitations

Atom Draw does not validate stereochemistry, reaction feasibility, mechanism, reagent compatibility, or process safety. Always verify structures in an appropriate chemistry toolkit and review the intended reaction independently.
