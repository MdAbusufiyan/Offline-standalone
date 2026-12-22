"""Help content and page builders for the application tabs."""

from pathlib import Path
import tkinter as tk
from tkinter import ttk
import webbrowser

from PIL import Image, ImageTk

try:
    from .spreadsheet_io import TABLE_HEADERS
    from .stoichiometry_ui import StoichiometryUI
    from .flow_ui import FlowUI
except ImportError:
    from spreadsheet_io import TABLE_HEADERS
    from stoichiometry_ui import StoichiometryUI
    from flow_ui import FlowUI


RMC_DESCRIPTIONS = [
    "Choose REAGENT, SOLVENT, MOLARITY SOLUTION, W/W, STAGE, or FINAL. STAGE and FINAL identify process stages; FINAL also carries the target batch quantity.",
    "Chemical Abstracts Service registry number for identifying the substance.",
    "Material, intermediate, or process-stage name used to identify this row.",
    "Molar mass of the substance, in grams per mole. Used for reagents and process stages where required.",
    "Density in grams per millilitre. Used for solvent and molarity-solution materials.",
    "Active content or solution strength, entered as a percentage. The interpretation depends on the selected material type.",
    "Stoichiometric molar ratio relative to the preceding base material. Required for material types other than W/W.",
    "Expected process-stage yield as a percentage. Required for stage rows.",
    "Percentage of a material quantity expected to be recovered. Used when determining the quantity treated as consumed.",
    "For a FINAL row, enter the target batch mass in kilograms. For other applicable rows, the calculator reports the required quantity in kilograms.",
    "Quantity treated as consumed, in kilograms, after applying the recovery input. Stage rows do not have a consumed quantity.",
    "Purchase cost per kilogram for a material, in rupees. For process stages, the calculator displays the cumulative stage cost per kilogram.",
    "Calculated cost attributed to this material or process stage, in rupees. Stage rows show cumulative cost through that stage.",
    "This row's share of the final process cost, expressed as a percentage.",
]

STOICH_DESCRIPTIONS = [
    "Substance or solution name for identifying this calculation row.",
    "Chemical Abstracts Service registry number, when available.",
    "Choose KSM, Reagent, Solvent, Catalyst, or Additive. Assign exactly one KSM row; all other populated rows need a role.",
    "For Reagent, Catalyst, and Additive rows, choose mass, molarity, or normality. Blank dosing mode uses mass.",
    "For non-solvents, enter component moles per KSM mole. For Solvent, enter solvent mL per g of KSM mass.",
    "Molecular weight in g/mol. Required for the KSM and for mass-dosed components.",
    "Gross KSM amount weighed, in grams. Enter only on the KSM row.",
    "KSM active-content assay as w/w percent. Blank defaults to 100%.",
    "Supplied active-material strength as w/w percent for mass dosing. Blank defaults to 100%.",
    "Supplied material or solution density in g/mL. For mass dosing, enables calculated volume.",
    "Active reagent concentration in mol/L for molarity dosing.",
    "Active reagent concentration in equivalents/L for normality dosing.",
    "Chemical equivalents per mole of reagent. Used with normality; this is distinct from reaction equivalence.",
    "For Solvent rows, choose whether the mL/g factor uses gross weighed KSM mass (default) or assay-corrected active mass.",
    "Calculated required component amount in moles. The KSM amount uses its assay-corrected mass.",
    "Calculated active material mass in grams.",
    "Calculated supplied mass in grams, including strength correction. Produced for mass dosing only.",
    "Calculated volume in mL: from density for mass dosing, molarity/normality for solution dosing, or the solvent factor.",
]

FLOW_COMPONENT_DESCRIPTIONS = [
    "Component or chemical name.",
    "Choose KSM, Reagent, Catalyst, or Additive. Exactly one KSM row is required.",
    "Feed stream identifier. Non-KSM components need a stream ID; the KSM stream is the reference.",
    "Choose mass, molarity, or normality for non-KSM components.",
    "Molar equivalents relative to KSM.",
    "Molecular weight in g/mol. Required for KSM and mass-dosed components.",
    "Gross KSM mass in grams; enter on the KSM row.",
    "KSM assay as a w/w percentage; defaults to 100% when blank.",
    "Active material strength as a w/w percentage for mass dosing; defaults to 100% when blank.",
    "Density in g/mL. Required to estimate volume for mass dosing; also supports supplied-mass estimates for concentration dosing.",
    "Active component molarity in mol/L for molarity dosing.",
    "Active component normality in eq/L for normality dosing.",
    "Equivalents per mole, required for normality dosing.",
    "Choose density to include the component volume estimate, or none when a measured final stream volume will be supplied.",
    "Calculated required component amount in moles.",
    "Calculated active mass in grams.",
    "Calculated supplied mass in grams when it can be determined.",
    "Calculated solution volume in millilitres when it can be determined.",
]

FLOW_SOLVENT_DESCRIPTIONS = [
    "Solvent name.",
    "Stream ID to which this solvent volume is added.",
    "Choose a direct volume or a factor based on KSM mass.",
    "Supplied solvent volume in mL when Mode is volume.",
    "Solvent mL per g KSM when Mode is factor.",
    "For factor mode, choose gross KSM mass or assay-corrected active mass.",
    "Calculated solvent volume in mL.",
]

FLOW_STREAM_DESCRIPTIONS = [
    "Stream identifier matching a component or solvent stream.",
    "Measured final formulation volume in mL. Overrides the additive volume estimate for this stream.",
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
    content = ttk.Frame(canvas, padding=(20, 20, 180, 20))
    window_id = canvas.create_window((0, 0), window=content, anchor="nw")
    content.bind("<Configure>", lambda _event: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda event: canvas.itemconfigure(window_id, width=event.width))
    return canvas, content


def create_calculator_help_page(parent):
    """Build the Calculator tab's column guide."""
    _canvas, content = _scrollable_content(parent)
    _add_help_branding(parent)
    ttk.Label(content, text="Column Guide", font=("Segoe UI", 20, "bold")).pack(
        anchor="w", pady=(0, 6)
    )
    ttk.Label(
        content,
        text="Descriptions follow the calculator's current fields and backend behavior. Units are shown where the application defines them.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))
    _add_help_section(
        content,
        "Stoichiometry Workflow",
        [
            "Project details",
            "Set up the reaction",
            "Enter component amounts",
            "Calculate",
            "Manage the workbook",
        ],
        [
            "Enter Project Name, Customer, Prepared By, and Project Date. All four are required before exporting a template or report.",
            "Assign exactly one row as KSM, then assign each other populated row as Reagent, Solvent, Catalyst, or Additive. Use Add Row + or Delete Selected Row as needed; grey cells do not apply to the selected role or dosing mode.",
            "For KSM, enter molecular weight, gross mass, and assay if it is below 100%. For each non-solvent component, enter its equivalent ratio and dosing-mode inputs. For a solvent, enter its mL/g factor and choose the mass basis if needed.",
            "Select Calculate Stoichiometry. The calculator uses assay-corrected KSM mass to find KSM moles, then calculates each component from its equivalence. Mass mode reports supplied mass (and volume when density is entered); molarity and normality modes report solution volume.",
            "Export Excel Template creates a blank workbook; Export Excel Report saves the current project and table. Import Excel loads a matching workbook and clears prior calculated outputs. New Project can offer to export current work before clearing it.",
        ],
    )
    _add_help_section(content, "RMC Calculator Columns", TABLE_HEADERS, RMC_DESCRIPTIONS)
    _add_help_section(content, "Stoichiometry Columns", StoichiometryUI.HEADERS, STOICH_DESCRIPTIONS)
    _add_help_section(content, "Flow Chemistry Components", FlowUI.COMP_HEADERS,
                      FLOW_COMPONENT_DESCRIPTIONS)
    _add_help_section(content, "Flow Chemistry Solvents", FlowUI.SOLV_HEADERS,
                      FLOW_SOLVENT_DESCRIPTIONS)
    _add_help_section(content, "Measured Stream Volumes", FlowUI.STREAM_HEADERS,
                      FLOW_STREAM_DESCRIPTIONS)
    _add_help_section(content, "Flow Reactor Settings", [
        "Reactor Volume (mL)", "Residence Time (min)", "Preparation Factor",
        "Discard Count (reactor volumes)",
    ], [
        "Reactor working volume in mL.",
        "Target residence time in minutes; total flow is reactor volume divided by residence time.",
        "Multiplier for the base preparation volume.",
        "Number of reactor volumes to discard during priming or displacement. Must be a non-negative integer.",
    ])
    ttk.Label(
        content,
        text="Flow workflow: enter exactly one KSM, assign each feed component to a stream, and enter reactor settings. Add solvent volumes to the relevant streams. Measured final stream volumes are optional and override additive estimates. Calculate Flow reports stream volumes, flow rates, flow ratios, and preparation sufficiency. Import Excel and Export Excel use a workbook with Project, Components, Solvents, and Streams sheets; calculated outputs are cleared when imported.",
        wraplength=900,
        justify="left",
    ).pack(anchor="w", pady=(0, 16))


def create_draw_help_page(parent):
    """Build the Atom Draw tab's controls and validation guide."""
    _canvas, content = _scrollable_content(parent)
    _add_help_branding(parent)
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
    _add_help_branding(parent)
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
            "Enter a chemical name or CAS number. Choose an autocomplete suggestion or press Enter to search.",
            "Use Clear to remove the current result. Chemical properties are shown when PubChem provides them.",
        ]),
        ("Hazards and NFPA 704", [
            "GHS pictograms and hazard statements come from PubChem when available. Wikipedia hazard details are shown when a matching safety profile is found.",
            "The NFPA diamond shows health (H), flammability (F), reactivity (R), and special (S) ratings found in the safety profile. A dash means no value was found.",
            "Open Wiki source opens the Wikipedia page used for the profile, when one is available.",
        ]),
        ("Safety Data Sheets", [
            "SDS PDF links appear in the hazard details when available. Configure SERPER_API_KEY or SERPER_API_KEYS to enable SDS searches.",
            "Confirm handling requirements against the current supplier SDS and your organization's procedures. Public safety data may be incomplete or out of date.",
        ]),
        ("Save and cached data", [
            "Save adds the displayed chemical properties to the selected workbook. Use Open Log File to create or load an Excel file.",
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


def _add_help_branding(parent):
    branding = ttk.Frame(parent)
    branding.place(relx=1, rely=0.5, anchor="e", x=-16)

    icon_path = Path(__file__).resolve().parent / "assets" / "ico.ico"
    with Image.open(icon_path) as icon:
        icon.thumbnail((96, 96), Image.Resampling.LANCZOS)
        photo = ImageTk.PhotoImage(icon.copy())

    icon_label = ttk.Label(branding, image=photo)
    icon_label.image = photo
    icon_label.pack(pady=(0, 6))

    ttk.Label(
        branding,
        text="Explore more tools and resources at",
        font=("Segoe UI", 9),
    ).pack(pady=(0, 3))

    website = ttk.Label(
        branding,
        text="https://labbuddy.org/",
        foreground="#0B5ED7",
        cursor="hand2",
        font=("Segoe UI", 10, "underline"),
    )
    website.pack()
    website.bind(
        "<Button-1>",
        lambda _event: webbrowser.open_new_tab("https://labbuddy.org/"),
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
