"""Help content and page builders for the application tabs."""

import tkinter as tk
from tkinter import ttk

try:
    from .spreadsheet_io import TABLE_HEADERS
    from .stoichiometry_ui import StoichiometryUI
except ImportError:
    from spreadsheet_io import TABLE_HEADERS
    from stoichiometry_ui import StoichiometryUI


RMC_DESCRIPTIONS = [
    "Material, intermediate, or process-stage name used to identify this row.",
    "Chemical Abstracts Service registry number for identifying the substance.",
    "Choose REAGENT, SOLVENT, MOLARITY SOLUTION, W/W, STAGE, or FINAL. STAGE and FINAL identify process stages; FINAL also carries the target batch quantity.",
    "Active content or solution strength, entered as a percentage. The interpretation depends on the selected material type.",
    "Molar mass of the substance, in grams per mole. Used for reagents and process stages where required.",
    "Density in grams per millilitre. Used for solvent and molarity-solution materials.",
    "Expected process-stage yield as a percentage. Required for stage rows.",
    "Stoichiometric equivalent relative to the preceding base material. Required for material types other than W/W.",
    "For a FINAL row, enter the target batch mass in kilograms. For other applicable rows, the calculator reports the required quantity in kilograms.",
    "Percentage of a material quantity expected to be recovered. Used when determining the quantity treated as consumed.",
    "Quantity treated as consumed, in kilograms, after applying the recovery input. Stage rows do not have a consumed quantity.",
    "Purchase cost per kilogram for a material, in rupees. For process stages, the calculator displays the cumulative stage cost per kilogram.",
    "Calculated cost attributed to this material or process stage, in rupees. Stage rows show cumulative cost through that stage.",
    "This row's share of the final process cost, expressed as a percentage.",
]

STOICH_DESCRIPTIONS = [
    "Substance or solution name for identifying this calculation row.",
    "Chemical Abstracts Service registry number, when available.",
    "Select the calculation to perform for this row. It determines which input cells are enabled and which result is produced.",
    "Mass of the base material in grams. Used as the reference amount in applicable reagent calculations.",
    "Amount of substance in moles for the selected calculation.",
    "Molar mass of the base substance, in grams per mole.",
    "Molar mass of the reagent, in grams per mole.",
    "Stoichiometric equivalent specified for the reagent relative to the base amount.",
    "Assay or solution strength as a percentage, according to the selected calculation.",
    "Mass in grams. Depending on calculation type, this is the mass input used to determine amount or volume.",
    "Density of the liquid material, in grams per millilitre.",
    "Density of the pure solvent, in grams per millilitre.",
    "Density of the prepared solution, in grams per millilitre.",
    "Concentration input: molarity (mol/L) for MOLARITY VOLUME or normality (equivalents/L) for NORMALITY VOLUME.",
    "N-factor used for the selected normality calculation; it represents the reaction-dependent equivalents per mole.",
    "Calculated amount of substance required, in moles.",
    "Calculated required mass, in grams.",
    "Calculated liquid or solution volume, in millilitres.",
]

DRAW_GUIDE_SECTIONS = [
    ("Drawing and editing", [
        "Element: choose the element used for new atoms. Carbon is selected by default; an unlabelled carbon vertex represents carbon.",
        "Bond: choose single, double, or triple bond order for bonds you draw.",
        "Draw tool: click empty canvas to add an atom; click an atom to extend a chain; drag to draw a bond. Dragging snaps bond angles to 30-degree steps. Releasing on an existing atom closes a ring. Click a bond to cycle its order.",
        "Select tool: click an atom, bond, or annotation to select it. Shift-click adds to the selection. Drag on empty canvas to select atoms in a box. Selected atoms can be copied and pasted.",
        "Move tool: drag a molecule fragment or reaction annotation to reposition it.",
        "Erase tool: click an atom to remove it. Click a double or triple bond to remove one bond line; click a single bond to remove it. Right-click deletes the object under the pointer.",
        "Keyboard shortcuts: while the drawing canvas has focus, C/N/O/S/P/F/H change the atom under the pointer or set the element for new atoms. Keys 1, 2, and 3 set bond order. Ctrl+Z/Y undo or redo; Ctrl+C/V copy or paste; Ctrl+A selects all; Delete/Backspace removes the selection; Escape cancels a pending placement.",
    ]),
    ("Rings, groups, and reaction marks", [
        "Place ring: choose a ring template, then click the canvas. A ring attaches to the selected atom, fuses to the selected bond, or is placed at the click location when nothing is selected.",
        "Place group: choose a functional group, then click the canvas. It attaches to a selected atom or is placed at the chosen location.",
        "Use symbol: choose a reaction arrow, equilibrium arrow, plus, equals, or text/condition, then use the canvas as prompted to place it.",
        "Formal charge: enter a charge from -3 to +3 and apply it to selected atoms.",
    ]),
    ("Other buttons", [
        "Check structure: run the validation described below and show messages in the right panel. It does not modify atoms, bonds, coordinates, or charges.",
        "Test chemistry engine: run small reference checks against the installed RDKit backend. This checks the backend, not the drawing currently on the canvas.",
        "Clean up: use RDKit's 2D layout to arrange a valid structure. This changes drawing coordinates; use Undo to revert if needed.",
        "Undo / Redo: move backward or forward through drawing edits.",
        "Clear: remove all atoms, bonds, and reaction annotations after confirmation.",
        "Import SMILES: create a drawing from a SMILES string. Export .mol: save a valid checked molecule as a Molfile.",
        "Paste info / Copy info: place a structure summary annotation on the canvas or copy the available structure information to the clipboard.",
    ]),
    ("How validation works", [
        "Validation runs when you click Check structure. Editing the drawing marks the previous result as unchecked; run the check again after changes.",
        "With RDKit installed, the editor builds a separate chemistry graph and asks RDKit to sanitize it. This checks chemical valence and recognized structure/aromaticity rules. A structure RDKit accepts is marked Valid unless the editor detects an unusual multiple bond to hydrogen or a bond between halogens; those are reported for review.",
        "If RDKit reports an issue, the editor displays a readable diagnostic when it can identify the atom, flags likely atoms on the canvas, and suggests reviewing bond order and formal charge. Suggestions are not applied automatically.",
        "Without RDKit, only basic valence heuristics are available. They flag atoms whose bond-order sum exceeds the known common valences, plus hydrogen atoms that do not have exactly one single bond. A result without these flags is marked Limited, not fully validated.",
        "Separate fragments are allowed for reaction schemes and are reported as a note. Overlapping atom positions are also reported as a drawing note; overlap does not itself make the chemistry invalid.",
        "Validation does not establish that a proposed reaction is chemically feasible, that stereochemistry or conditions are correct, or that every uncommon valence is represented. Review the structure and diagnostics before relying on it. RDKit is required for stronger chemistry checks, canonical SMILES, SMILES import, and Molfile export.",
    ]),
    ("Right-side information panel", [
        "The panel shows formula, estimated or RDKit molecular weight, SMILES, atom/bond/fragment counts, validation status, diagnostics, and calculated properties when available. Properties such as logP and TPSA require RDKit and a valid structure.",
    ]),
]


def _scrollable_content(parent):
    canvas = tk.Canvas(parent, highlightthickness=0)
    scrollbar = ttk.Scrollbar(parent, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    content = ttk.Frame(canvas, padding=20)
    window_id = canvas.create_window((0, 0), window=content, anchor="nw")
    content.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda event: canvas.itemconfigure(window_id, width=event.width))
    return canvas, content


def create_calculator_help_page(parent):
    """Build the Calculator tab's column guide."""
    _canvas, content = _scrollable_content(parent)
    ttk.Label(content, text="Column Guide", font=("Segoe UI", 20, "bold")).pack(
        anchor="w", pady=(0, 6)
    )
    ttk.Label(
        content,
        text="Descriptions follow the calculator's current fields and backend behavior. Units are shown where the application defines them.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))
    _add_help_section(content, "RMC Calculator Columns", TABLE_HEADERS, RMC_DESCRIPTIONS)
    _add_help_section(content, "Stoichiometry Columns", StoichiometryUI.HEADERS, STOICH_DESCRIPTIONS)


def create_draw_help_page(parent):
    """Build the Atom Draw tab's controls and validation guide."""
    _canvas, content = _scrollable_content(parent)
    ttk.Label(content, text="Atom Draw Guide", font=("Segoe UI", 20, "bold")).pack(
        anchor="w", pady=(0, 6)
    )
    ttk.Label(
        content,
        text="Learn the drawing controls and how structure validation works.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))
    for heading, bullets in DRAW_GUIDE_SECTIONS:
        section = ttk.LabelFrame(content, text=heading, padding=12)
        section.pack(fill="x", expand=True, pady=(0, 14))
        for item in bullets:
            ttk.Label(section, text=f"• {item}", wraplength=950, justify="left").pack(
                anchor="w", fill="x", pady=4
            )


def create_safety_help_page(parent):
    """Build the Safety tab's search and data guide."""
    _canvas, content = _scrollable_content(parent)
    ttk.Label(content, text="Chemical Safety Guide", font=("Segoe UI", 20, "bold")).pack(
        anchor="w", pady=(0, 6)
    )
    ttk.Label(
        content,
        text="How to search chemicals and read the reported hazard information.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))

    sections = [
        ("Search", [
            "Enter a chemical name in the search box and choose a suggestion or start the search. The explorer also accepts CAS numbers and chemical names supported by PubChem.",
            "Use Clear to remove the current result. Chemical properties are shown when PubChem provides them.",
        ]),
        ("Hazards and NFPA 704", [
            "GHS pictograms and hazard statements come from PubChem when available. Wikipedia hazard details are shown when a matching safety profile is found.",
            "The NFPA diamond shows health (H), flammability (F), reactivity (R), and special (S) ratings found in the safety profile. A dash means no value was found.",
            "Open Wiki source opens the Wikipedia page used for the profile, when available.",
        ]),
        ("Safety Data Sheets", [
            "SDS PDF links appear in the hazard details when available. Configure SERPER_API_KEY or SERPER_API_KEYS to enable SDS searches.",
            "Confirm handling requirements against the current supplier SDS and your organization's procedures. Public safety data may be incomplete or out of date.",
        ]),
        ("Save and cached data", [
            "Save adds the displayed chemical properties to the selected Excel file. Use Open Log File to create a workbook or load an existing one.",
            "When offline, results may load from the local cache and may be older than current online sources.",
        ]),
    ]
    for heading, bullets in sections:
        section = ttk.LabelFrame(content, text=heading, padding=12)
        section.pack(fill="x", expand=True, pady=(0, 14))
        for item in bullets:
            ttk.Label(section, text=f"• {item}", wraplength=950, justify="left").pack(
                anchor="w", fill="x", pady=4
            )


def _add_help_section(parent, title, headers, descriptions):
    section = ttk.LabelFrame(parent, text=title, padding=12)
    section.pack(fill="x", expand=True, pady=(0, 16))
    section.columnconfigure(1, weight=1)
    for row, (header, description) in enumerate(zip(headers, descriptions)):
        ttk.Label(section, text=header, font=("Segoe UI", 10, "bold")).grid(
            row=row, column=0, sticky="nw", padx=(0, 18), pady=5
        )
        ttk.Label(section, text=description, wraplength=850, justify="left").grid(
            row=row, column=1, sticky="new", pady=5
        )
